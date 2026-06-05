from __future__ import annotations

import importlib
import re
import shutil
import subprocess
import zlib
from pathlib import Path
from typing import Any

from .macos_ocr import ocr_pdf


PRINTABLE = re.compile(rb"[\x09\x0a\x0d\x20-\x7e]{8,}")


def extract_document(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(str(source))
    if source.suffix.lower() == ".pdf":
        return extract_pdf(source)
    text = source.read_text(encoding="utf-8", errors="replace")
    return {
        "path": str(source),
        "kind": source.suffix.lower().lstrip(".") or "text",
        "pages": [{"page": 1, "text": text}],
        "warnings": [],
    }


def extract_pdf(path: Path) -> dict[str, Any]:
    warnings: list[str] = []
    pypdf_result = _extract_with_pypdf(path)
    if _has_meaningful_pages(pypdf_result):
        return {
            "path": str(path),
            "kind": "pdf",
            "pages": pypdf_result,
            "warnings": warnings,
        }
    if pypdf_result is not None:
        warnings.append("pypdf/PyPDF2 returned little usable text; trying other local extractors.")

    pdftotext_result = _extract_with_pdftotext(path)
    if _has_meaningful_pages(pdftotext_result):
        return {
            "path": str(path),
            "kind": "pdf",
            "pages": pdftotext_result,
            "warnings": warnings,
        }
    if pdftotext_result is not None:
        warnings.append("pdftotext returned little usable text; trying Apple Vision OCR.")

    ocr_pages, ocr_warnings = ocr_pdf(path)
    warnings.extend(ocr_warnings)
    if _has_meaningful_pages(ocr_pages):
        return {
            "path": str(path),
            "kind": "pdf",
            "pages": ocr_pages,
            "warnings": warnings,
        }

    warnings.append(
        "No pypdf/PyPDF2/pdftotext parser was available; used a best-effort "
        "fallback that may miss text in scanned or compressed PDFs."
    )
    text = _extract_pdf_text_basic(path)
    return {
        "path": str(path),
        "kind": "pdf",
        "pages": [{"page": 1, "text": text}],
        "warnings": warnings,
    }


def _has_meaningful_pages(pages: list[dict[str, Any]] | None) -> bool:
    if not pages:
        return False
    text = "\n".join(page.get("text", "") for page in pages)
    return _looks_meaningful(text)


def _looks_meaningful(text: str) -> bool:
    normalized = re.sub(r"\s+", " ", text).strip().lower()
    if len(normalized) < 80:
        return False
    alpha = sum(1 for ch in normalized if ch.isalpha())
    if alpha < 60:
        return False
    markers = (
        "modelo",
        "diagrama",
        "usuario",
        "clase",
        "referencia",
        "universidad",
        "actividad",
        "requisitos",
    )
    return any(marker in normalized for marker in markers) or alpha / max(1, len(normalized)) > 0.45


def _extract_with_pypdf(path: Path) -> list[dict[str, Any]] | None:
    for module_name in ("pypdf", "PyPDF2"):
        try:
            module = importlib.import_module(module_name)
        except Exception:
            continue
        try:
            reader = module.PdfReader(str(path))
            pages = []
            for index, page in enumerate(reader.pages, start=1):
                pages.append({"page": index, "text": page.extract_text() or ""})
            return pages
        except Exception:
            return None
    return None


def _extract_with_pdftotext(path: Path) -> list[dict[str, Any]] | None:
    exe = shutil.which("pdftotext")
    if not exe:
        return None
    try:
        proc = subprocess.run(
            [exe, "-layout", str(path), "-"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=60,
        )
    except Exception:
        return None
    pages = proc.stdout.split("\f")
    return [
        {"page": index, "text": page.strip()}
        for index, page in enumerate(pages, start=1)
        if page.strip()
    ]


def _extract_pdf_text_basic(path: Path) -> str:
    data = path.read_bytes()
    chunks: list[str] = []

    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        stream = match.group(1)
        decoded = _try_zlib(stream)
        chunks.extend(_strings_from_pdf_stream(decoded))

    if not chunks:
        chunks.extend(s.decode("latin-1", errors="ignore") for s in PRINTABLE.findall(data))

    text = "\n".join(_clean_text(chunk) for chunk in chunks)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _try_zlib(data: bytes) -> bytes:
    for raw in (data, data.strip()):
        try:
            return zlib.decompress(raw)
        except Exception:
            continue
    return data


def _strings_from_pdf_stream(data: bytes) -> list[str]:
    values: list[str] = []
    for raw in re.findall(rb"\((?:\\.|[^\\)])*\)", data):
        values.append(_unescape_pdf_string(raw[1:-1]))
    if values:
        return values
    return [s.decode("latin-1", errors="ignore") for s in PRINTABLE.findall(data)]


def _unescape_pdf_string(data: bytes) -> str:
    text = data.decode("latin-1", errors="ignore")
    text = text.replace(r"\(", "(").replace(r"\)", ")")
    text = text.replace(r"\n", "\n").replace(r"\r", "\n").replace(r"\t", "\t")
    text = text.replace(r"\\", "\\")
    return text


def _clean_text(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()

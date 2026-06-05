#!/usr/bin/env python3
"""Draft a structured analysis scaffold from a Spanish exam statement."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path


STOPWORDS = {
    "al",
    "alta",
    "baja",
    "cada",
    "con",
    "contra",
    "cuando",
    "de",
    "del",
    "desde",
    "el",
    "en",
    "entre",
    "la",
    "las",
    "los",
    "para",
    "por",
    "que",
    "se",
    "sin",
    "su",
    "sus",
    "un",
    "una",
    "unas",
    "unos",
}

PROCESS_VERBS = re.compile(
    r"\b(registrar|validar|consultar|mostrar|listar|reservar|pagar|generar|"
    r"seleccionar|introducir|eliminar|modificar|confirmar|dar de alta|dar de baja)\b",
    re.IGNORECASE,
)

FIELD_RE = re.compile(
    r"\b(?:id_[A-Za-z_]+|cod_[A-Za-z_]+|num_[A-Za-z_]+|NIF|DNI|email|"
    r"fecha(?:_[A-Za-z_]+)?|importe|precio|clave|user|usuario)\b",
    re.IGNORECASE,
)


def read_text(path: Path | None) -> str:
    if path is None:
        return sys.stdin.read()

    suffix = path.suffix.lower()
    if suffix in {".txt", ".md", ".csv", ".json"}:
        return path.read_text(encoding="utf-8", errors="replace")

    if suffix == ".pdf":
        return extract_pdf_text(path)

    return path.read_text(encoding="utf-8", errors="replace")


def extract_pdf_text(path: Path) -> str:
    try:
        result = subprocess.run(
            ["pdftotext", str(path), "-"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if result.stdout.strip():
            return result.stdout
    except (FileNotFoundError, subprocess.CalledProcessError):
        pass

    try:
        from pypdf import PdfReader  # type: ignore

        return "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    except Exception as exc:  # pragma: no cover - environment-dependent fallback
        raise SystemExit(
            f"Could not extract PDF text from {path}. Install pdftotext or pypdf. Details: {exc}"
        )


def normalize_space(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n\s*[-*]\s+", text)
    return [p.strip() for p in parts if len(p.strip()) > 20]


def candidate_terms(text: str) -> list[dict[str, object]]:
    pattern = re.compile(
        r"\b(?:el|la|los|las|un|una|unos|unas|cada|sus?|del|de la|de los)\s+"
        r"([A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ_]*(?:\s+"
        r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ_]*){0,2})",
        re.IGNORECASE,
    )
    counter: Counter[str] = Counter()
    for match in pattern.finditer(text):
        phrase = match.group(1).strip(" .,;:")
        words = [w for w in phrase.split() if w.lower() not in STOPWORDS]
        if not words:
            continue
        term = " ".join(words[:3]).lower()
        if len(term) >= 3:
            counter[term] += 1

    # Exam statements often list persistent classes as "1 Pista puede..." lines.
    for match in re.finditer(r"(?m)^\s*\d+\s+([A-ZÁÉÍÓÚÜÑ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ_]+)\b", text):
        counter[match.group(1).lower()] += 3

    for match in re.finditer(
        r"(?m)^\s*([A-ZÁÉÍÓÚÜÑ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ_]+)\s+"
        r"(?:obtiene|puede|realiza|tiene|almacena|registra|se)\b",
        text,
    ):
        counter[match.group(1).lower()] += 3

    # Capture capitalized domain nouns in short database-diagram paragraphs.
    for match in re.finditer(r"\b([A-ZÁÉÍÓÚÜÑ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ_]{2,})\b", text):
        word = match.group(1)
        if word.lower() not in STOPWORDS and word not in {"Examen", "Diagrama", "Vista"}:
            counter[word.lower()] += 1

    return [
        {"term": term, "mentions": count}
        for term, count in counter.most_common(40)
        if count > 1 or "_" in term
    ]


def candidate_processes(sentences: list[str]) -> list[dict[str, str]]:
    processes: list[dict[str, str]] = []
    for sentence in sentences:
        if PROCESS_VERBS.search(sentence):
            processes.append(
                {
                    "sentence": sentence[:500],
                    "detected_verbs": ", ".join(
                        sorted({m.group(0).lower() for m in PROCESS_VERBS.finditer(sentence)})
                    ),
                }
            )
    return processes[:25]


def detected_fields(text: str) -> list[str]:
    values = {m.group(0) for m in FIELD_RE.finditer(text)}
    return sorted(values, key=lambda s: s.lower())


def infer_project_name(path: Path | None, text: str) -> str:
    if path is not None:
        stem = re.sub(r"[^A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ]+", " ", path.stem).strip()
        if stem:
            return stem[:80]

    for line in text.splitlines():
        line = line.strip()
        if 5 <= len(line) <= 80 and not line.endswith("."):
            return line
    return "ProyectoWeb"


def build_scaffold(text: str, path: Path | None, process: str | None) -> dict[str, object]:
    text = normalize_space(text)
    sentences = split_sentences(text)
    project_name = infer_project_name(path, text)
    selected_process = process or ""

    return {
        "source": str(path) if path else "stdin",
        "project_name": project_name,
        "analysis": {
            "candidate_persistent_terms": candidate_terms(text),
            "candidate_fields": detected_fields(text),
            "candidate_process_sentences": candidate_processes(sentences),
            "selected_process": selected_process,
            "notes_for_agent": [
                "Review all candidates manually; this script is a scaffold, not a substitute for modeling reasoning.",
                "Create the database_diagram and logical_diagram sections before running generate_vp_xml.py.",
                "Use professor-style FK attributes plus associations in the database diagram.",
                "Use WAE page/form/server/link-parameter classes in the logical diagram.",
            ],
        },
        "database_diagram": {
            "name": f"BD {project_name}",
            "classes": [],
            "associations": [],
            "note": "",
        },
        "logical_diagram": {
            "name": f"vista LOGICO {selected_process or 'Proceso principal'}",
            "classes": [],
            "associations": [],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", "-i", type=Path, help="Statement file. Reads stdin when omitted.")
    parser.add_argument("--output", "-o", type=Path, help="Write JSON scaffold to this path.")
    parser.add_argument("--process", help="Preferred process/workflow for the logical diagram.")
    args = parser.parse_args()

    text = read_text(args.input)
    scaffold = build_scaffold(text, args.input, args.process)
    payload = json.dumps(scaffold, ensure_ascii=False, indent=2)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)


if __name__ == "__main__":
    main()

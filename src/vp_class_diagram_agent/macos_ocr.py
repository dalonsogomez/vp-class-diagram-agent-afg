from __future__ import annotations

from pathlib import Path
from typing import Any

try:  # pragma: no cover - availability depends on macOS/PyObjC.
    import Foundation  # type: ignore
    import Quartz  # type: ignore
    import Vision  # type: ignore
except Exception:  # pragma: no cover
    Foundation = None  # type: ignore
    Quartz = None  # type: ignore
    Vision = None  # type: ignore


DEFAULT_LANGUAGES = ["es-ES", "en-US"]


def is_available() -> bool:
    return Foundation is not None and Quartz is not None and Vision is not None


def ocr_pdf(
    path: str | Path,
    *,
    scale: float = 2.2,
    max_pages: int | None = None,
    languages: list[str] | None = None,
) -> tuple[list[dict[str, Any]], list[str]]:
    source = Path(path).expanduser().resolve()
    warnings: list[str] = []
    if not is_available():
        return [], ["Apple Vision OCR is not available in this Python environment."]

    url = Foundation.NSURL.fileURLWithPath_(str(source))
    document = Quartz.CGPDFDocumentCreateWithURL(url)
    if document is None:
        return [], [f"Could not open PDF for OCR: {source}"]

    page_count = int(Quartz.CGPDFDocumentGetNumberOfPages(document))
    if max_pages is not None:
        page_count = min(page_count, int(max_pages))

    pages: list[dict[str, Any]] = []
    for page_number in range(1, page_count + 1):
        page = Quartz.CGPDFDocumentGetPage(document, page_number)
        if page is None:
            warnings.append(f"OCR skipped page {page_number}: page could not be read.")
            continue
        image = _render_pdf_page(page, scale)
        if image is None:
            warnings.append(f"OCR skipped page {page_number}: page could not be rendered.")
            continue
        text, error = _recognize_cgimage(image, languages or DEFAULT_LANGUAGES)
        if error:
            warnings.append(f"OCR failed on page {page_number}: {error}")
        pages.append({"page": page_number, "text": text})
    return pages, warnings


def _render_pdf_page(page: Any, scale: float) -> Any:
    media_box = Quartz.CGPDFPageGetBoxRect(page, Quartz.kCGPDFMediaBox)
    width = max(1, int(media_box.size.width * scale))
    height = max(1, int(media_box.size.height * scale))
    color_space = Quartz.CGColorSpaceCreateDeviceRGB()
    context = Quartz.CGBitmapContextCreate(
        None,
        width,
        height,
        8,
        0,
        color_space,
        Quartz.kCGImageAlphaPremultipliedLast,
    )
    if context is None:
        return None

    Quartz.CGContextSetRGBFillColor(context, 1.0, 1.0, 1.0, 1.0)
    Quartz.CGContextFillRect(context, Quartz.CGRectMake(0, 0, width, height))
    Quartz.CGContextScaleCTM(context, scale, scale)
    Quartz.CGContextDrawPDFPage(context, page)
    return Quartz.CGBitmapContextCreateImage(context)


def _recognize_cgimage(image: Any, languages: list[str]) -> tuple[str, str]:
    request = Vision.VNRecognizeTextRequest.alloc().init()
    if hasattr(Vision, "VNRequestTextRecognitionLevelAccurate"):
        request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
    request.setUsesLanguageCorrection_(True)
    if languages:
        request.setRecognitionLanguages_(languages)

    handler = Vision.VNImageRequestHandler.alloc().initWithCGImage_options_(image, {})
    ok, error = handler.performRequests_error_([request], None)
    if not ok:
        detail = str(error) if error is not None else "Vision returned no result; macOS sandbox permissions may be blocking OCR."
        return "", detail

    lines: list[str] = []
    for observation in request.results() or []:
        candidates = observation.topCandidates_(1)
        if candidates:
            lines.append(str(candidates[0].string()))
    return "\n".join(lines).strip(), ""

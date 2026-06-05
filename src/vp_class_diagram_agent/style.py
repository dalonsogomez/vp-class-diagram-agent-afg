from __future__ import annotations

import re
from collections import Counter
from typing import Any


VISIBILITY_RE = re.compile(r"(?m)^\s*([+#\-~])\s*\w+")
MULTIPLICITY_RE = re.compile(r"\b(?:0\.\.1|1\.\.\*|0\.\.\*|\*|1|n|m)\b")
OPERATION_RE = re.compile(r"\b\w+\s*\([^)]*\)\s*(?::\s*\w+)?")
ATTRIBUTE_RE = re.compile(r"(?m)^\s*[+#\-~]?\s*[a-zA-Z_]\w*\s*:\s*[a-zA-Z_]\w*")


def extract_teacher_style(documents: list[dict[str, Any]]) -> dict[str, Any]:
    text = "\n".join(page.get("text", "") for doc in documents for page in doc.get("pages", []))
    visibility = Counter(VISIBILITY_RE.findall(text))
    style = {
        "id": "",
        "name": "teacher_style",
        "language": "es",
        "requires_multiplicity": bool(MULTIPLICITY_RE.search(text)),
        "show_attributes": bool(ATTRIBUTE_RE.search(text)) or "-" in visibility,
        "show_operations": bool(OPERATION_RE.search(text)),
        "default_attribute_visibility": _dominant_visibility(visibility, default="-"),
        "default_operation_visibility": "+",
        "relationship_labels": "preserve_when_present",
        "layout": "hierarchical",
        "notes": [],
    }
    if visibility:
        style["notes"].append(f"Detected visibility markers: {dict(visibility)}")
    if style["requires_multiplicity"]:
        style["notes"].append("Solved examples appear to use multiplicities.")
    if not text.strip():
        style["notes"].append("No text was extracted from the reference documents.")
    return style


def _dominant_visibility(counter: Counter[str], default: str) -> str:
    if not counter:
        return default
    return counter.most_common(1)[0][0]


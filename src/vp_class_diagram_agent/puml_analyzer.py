from __future__ import annotations

import re
from pathlib import Path
from typing import Any


CLASS_RE = re.compile(
    r'^\s*\+?class\s+(?:"(?P<quoted>[^"]+)"|(?P<plain>[A-Za-z_][\wÁÉÍÓÚÑáéíóúñ]*))'
    r'(?:\s+as\s+(?P<alias>[A-Za-z_][\w]*))?'
    r'(?:\s+<<(?P<stereotype>[^>]+)>>)?',
    re.M,
)
REL_RE = re.compile(
    r"^\s*(?P<left>[^'\n].*?)\s+(?P<arrow>(?:[.*o]?--[.*o]?|\.\.))\s+"
    r"(?P<right>.*?)(?:\s*:\s*(?P<label>.*))?$",
    re.M,
)


def analyze_puml(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    text = source.read_text(encoding="utf-8", errors="replace")
    classes = _extract_classes(text)
    relationships = _extract_relationships(text)
    notes = re.findall(r'note\s+"(.*?)"\s+as\s+\w+', text, re.S)
    stereotypes = sorted(
        {
            stereotype
            for item in classes + relationships
            for stereotype in item.get("stereotypes", [])
            if stereotype
        }
    )
    return {
        "path": str(source),
        "kind": "puml",
        "diagram_kind": _infer_diagram_kind(source.name, classes, relationships),
        "classes": classes,
        "relationships": relationships,
        "notes": [note.replace(r"\n", "\n") for note in notes],
        "stereotypes": stereotypes,
        "warnings": [],
    }


def _extract_classes(text: str) -> list[dict[str, Any]]:
    classes: list[dict[str, Any]] = []
    for match in CLASS_RE.finditer(text):
        raw_name = match.group("quoted") or match.group("plain") or ""
        explicit_stereotype = match.group("stereotype")
        name, inferred = _split_prefixed_stereotype(raw_name)
        body = _class_body(text, match.end())
        classes.append(
            {
                "name": name,
                "alias": match.group("alias") or "",
                "stereotypes": _unique([explicit_stereotype] + inferred),
                "attributes": _members(body, "-"),
                "operations": _members(body, "+"),
            }
        )
    return classes


def _extract_relationships(text: str) -> list[dict[str, Any]]:
    relationships: list[dict[str, Any]] = []
    for match in REL_RE.finditer(text):
        left = _clean_endpoint(match.group("left"))
        right = _clean_endpoint(match.group("right"))
        if not left or not right or left.startswith("@") or left.startswith("class "):
            continue
        label = (match.group("label") or "").strip()
        relationships.append(
            {
                "from": left,
                "to": right,
                "arrow": match.group("arrow").strip(),
                "label": label,
                "stereotypes": re.findall(r"<<([^>]+)>>", label),
            }
        )
    return relationships


def _class_body(text: str, start: int) -> str:
    open_index = text.find("{", start)
    if open_index < 0:
        return ""
    depth = 0
    for index in range(open_index, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[open_index + 1 : index]
    return ""


def _members(body: str, prefix: str) -> list[str]:
    values: list[str] = []
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped.startswith(prefix):
            continue
        values.append(stripped[1:].strip())
    return values


def _split_prefixed_stereotype(name: str) -> tuple[str, list[str]]:
    match = re.match(r"<<([^>]+)>>\s*(.*)", name.strip())
    if not match:
        return name.strip(), []
    return match.group(2).strip() or name.strip(), [match.group(1).strip()]


def _clean_endpoint(value: str) -> str:
    endpoint = re.sub(r'"([^"]+)"', r"\1", value.strip())
    endpoint = re.sub(r"\s+\*?$", "", endpoint)
    endpoint = re.sub(r"^\([^)]*\)\s*", "", endpoint)
    endpoint = re.sub(r"\s*\([^)]*\)$", "", endpoint)
    return endpoint.strip()


def _infer_diagram_kind(name: str, classes: list[dict[str, Any]], relationships: list[dict[str, Any]]) -> str:
    lowered = name.lower()
    stereotypes = {st.lower() for cls in classes for st in cls.get("stereotypes", [])}
    rel_stereotypes = {st.lower() for rel in relationships for st in rel.get("stereotypes", [])}
    if (
        "logica" in lowered
        or "l_gica" in lowered
        or "l_gico" in lowered
        or any("pagina" in st or "página" in st for st in stereotypes if "servidor" in st)
        or "submit" in rel_stereotypes
    ):
        return "logical_wae"
    if "base" in lowered or "bd_" in lowered or "gest_bdbiblio" in lowered:
        return "database"
    return "analysis"


def _unique(values: list[str | None]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        text = (value or "").strip()
        if text and text not in seen:
            seen.add(text)
            result.append(text)
    return result

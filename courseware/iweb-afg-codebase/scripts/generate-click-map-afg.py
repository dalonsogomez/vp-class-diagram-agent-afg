#!/usr/bin/env python3
"""Generate click-map artifacts for the AFG Visual Paradigm reference diagrams."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
EXPORT_PATH = REPO_ROOT / "visual-paradigm-all-class-diagrams-export.json"
SPEC_PATH = REPO_ROOT / "specs/bdbol-afg-spec.json"
OUTPUT_JSON = REPO_ROOT / "docs/knowledge-base/visual-paradigm-click-map-afg.json"
OUTPUT_DIR = REPO_ROOT / "docs/knowledge-base"


def slug(text: str) -> str:
    value = text.lower()
    value = (
        value.replace("ó", "o")
        .replace("í", "i")
        .replace("á", "a")
        .replace("é", "e")
        .replace("ú", "u")
        .replace("ñ", "n")
    )
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value or "diagram"


def bounds_center(bounds: dict[str, float]) -> dict[str, float]:
    return {
        "x": round(bounds["x"] + bounds["width"] / 2, 2),
        "y": round(bounds["y"] + bounds["height"] / 2, 2),
    }


def rect_boundary_towards(source: dict[str, float], target: dict[str, float]) -> dict[str, float]:
    source_center = bounds_center(source)
    target_center = bounds_center(target)
    dx = target_center["x"] - source_center["x"]
    dy = target_center["y"] - source_center["y"]
    if dx == 0 and dy == 0:
        return source_center

    half_w = source["width"] / 2
    half_h = source["height"] / 2
    candidates = []
    if dx:
        candidates.append(abs(half_w / dx))
    if dy:
        candidates.append(abs(half_h / dy))
    t = min(candidates) * 0.92
    return {"x": round(source_center["x"] + dx * t, 2), "y": round(source_center["y"] + dy * t, 2)}


def rgba(rgb: list[int] | None, fallback: str = "#7acff5") -> str:
    if not rgb:
        return fallback
    return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"


def class_kind(diagram_name: str, klass: dict[str, Any], spec: dict[str, Any]) -> str:
    name = klass["name"]
    if diagram_name == "BD gest BDBiblio":
        for item in spec["bd"]["classes"]:
            if item["name"] == name:
                return item.get("kind", "persistent_class")
        return "persistent_class"
    stereotypes = klass.get("stereotypes") or []
    return stereotypes[0] if stereotypes else "data_row_or_plain_class"


def class_reason(diagram_name: str, klass: dict[str, Any], spec: dict[str, Any]) -> str:
    name = klass["name"]
    if diagram_name == "BD gest BDBiblio":
        for item in spec["bd"]["classes"]:
            if item["name"] == name:
                return item.get("rationale", "")
        return ""
    for section in ("pages_client", "pages_server", "forms", "data_rows", "link_params"):
        for item in spec["vl"].get(section, []):
            if item.get("name") == name:
                return item.get("purpose") or item.get("attached_to") or ""
    return ""


def relation_reason(diagram_name: str, relation: dict[str, Any], spec: dict[str, Any]) -> str:
    from_name = relation["from_end"]["type"]["name"]
    to_name = relation["to_end"]["type"]["name"]
    section = spec["bd"]["associations"] if diagram_name == "BD gest BDBiblio" else spec["vl"]["associations"]
    for item in section:
        if item.get("from") == from_name and item.get("to") == to_name:
            return item.get("rationale", "")
        if item.get("from") == to_name and item.get("to") == from_name:
            return item.get("rationale", "")
    return ""


def diagram_extent(diagram: dict[str, Any]) -> dict[str, float]:
    items = diagram.get("semantic_classes", []) + diagram.get("relationships", []) + diagram.get("association_class_artifacts", [])
    min_x = min(item["bounds"]["x"] for item in items)
    min_y = min(item["bounds"]["y"] for item in items)
    max_x = max(item["bounds"]["x"] + item["bounds"]["width"] for item in items)
    max_y = max(item["bounds"]["y"] + item["bounds"]["height"] for item in items)
    return {"x": min_x, "y": min_y, "width": max_x - min_x, "height": max_y - min_y}


def center_distance(first: dict[str, float], second: dict[str, float]) -> float:
    first_center = bounds_center(first)
    second_center = bounds_center(second)
    return math.dist((first_center["x"], first_center["y"]), (second_center["x"], second_center["y"]))


def nearest_link_parameter_class(artifact: dict[str, Any], classes: list[dict[str, Any]]) -> dict[str, Any] | None:
    candidates = [item for item in classes if item.get("kind") == "link parameter"]
    if not candidates:
        return None
    return min(candidates, key=lambda item: center_distance(artifact["bounds"], item["bounds"]))


def build_diagram_map(diagram: dict[str, Any], spec: dict[str, Any]) -> dict[str, Any]:
    class_by_name = {item["name"]: item for item in diagram.get("semantic_classes", [])}
    diagram_name = diagram["name"]
    click_map: dict[str, Any] = {
        "name": diagram_name,
        "coordinate_space": "Visual Paradigm export canvas coordinates, not raw screenshot pixels",
        "extent": diagram_extent(diagram),
        "classes": [],
        "relationships": [],
        "link_parameters": [],
    }

    for idx, klass in enumerate(sorted(diagram.get("semantic_classes", []), key=lambda item: (item["bounds"]["y"], item["bounds"]["x"])), start=1):
        attrs = klass.get("attributes") or []
        click_map["classes"].append(
            {
                "id": klass["id"],
                "sequence": f"C{idx:02d}",
                "name": klass["name"],
                "kind": class_kind(diagram_name, klass, spec),
                "stereotypes": klass.get("stereotypes", []),
                "bounds": klass["bounds"],
                "click": bounds_center(klass["bounds"]),
                "style": {
                    "fill": rgba(klass.get("background")),
                    "foreground": rgba(klass.get("foreground"), "#000000"),
                },
                "attributes": [
                    {
                        "name": attr["name"],
                        "foreground": rgba(attr.get("foreground"), "#000000"),
                        "background": rgba(attr.get("background"), "#7acff5"),
                        "stereotypes": attr.get("stereotypes", []),
                    }
                    for attr in attrs
                ],
                "reason": class_reason(diagram_name, klass, spec),
            }
        )

    for idx, rel in enumerate(diagram.get("relationships", []), start=1):
        from_name = rel["from_end"]["type"]["name"]
        to_name = rel["to_end"]["type"]["name"]
        from_bounds = class_by_name.get(from_name, {}).get("bounds")
        to_bounds = class_by_name.get(to_name, {}).get("bounds")
        endpoints = {}
        if from_bounds and to_bounds:
            endpoints = {
                "from_edge_click": rect_boundary_towards(from_bounds, to_bounds),
                "to_edge_click": rect_boundary_towards(to_bounds, from_bounds),
            }
        click_map["relationships"].append(
            {
                "id": rel["id"],
                "sequence": f"R{idx:02d}",
                "from": from_name,
                "to": to_name,
                "stereotypes": rel.get("stereotypes", []),
                "bounds": rel["bounds"],
                "center_click": bounds_center(rel["bounds"]),
                **endpoints,
                "from_end": {
                    "multiplicity": rel["from_end"].get("multiplicity"),
                    "navigability": rel["from_end"].get("navigability"),
                    "aggregation": rel["from_end"].get("aggregation_kind"),
                },
                "to_end": {
                    "multiplicity": rel["to_end"].get("multiplicity"),
                    "navigability": rel["to_end"].get("navigability"),
                    "aggregation": rel["to_end"].get("aggregation_kind"),
                },
                "reason": relation_reason(diagram_name, rel, spec),
            }
        )

    for idx, artifact in enumerate(sorted(diagram.get("association_class_artifacts", []), key=lambda item: (item["bounds"]["y"], item["bounds"]["x"])), start=1):
        semantic = nearest_link_parameter_class(artifact, click_map["classes"])
        link_parameter = {
            "id": artifact["id"],
            "sequence": f"LP{idx:02d}",
            "name": artifact.get("name") or artifact.get("model_name") or f"link_parameter_{idx}",
            "bounds": artifact["bounds"],
            "click": bounds_center(artifact["bounds"]),
            "stereotypes": artifact.get("stereotypes", []),
        }
        if semantic:
            link_parameter.update(
                {
                    "semantic_class_sequence": semantic["sequence"],
                    "semantic_class_name": semantic["name"],
                    "attributes": semantic["attributes"],
                    "attached_to": semantic.get("reason", ""),
                }
            )
        click_map["link_parameters"].append(link_parameter)
    return click_map


def svg_text(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def write_svg(diagram_map: dict[str, Any]) -> str:
    pad = 48
    extent = diagram_map["extent"]
    view_x = extent["x"] - pad
    view_y = extent["y"] - pad
    view_w = extent["width"] + pad * 2
    view_h = extent["height"] + pad * 2
    out_name = f"click-map-{slug(diagram_map['name'])}.svg"
    out_path = OUTPUT_DIR / out_name

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_x} {view_y} {view_w} {view_h}" width="{view_w}" height="{view_h}">',
        '<rect x="{0}" y="{1}" width="{2}" height="{3}" fill="#ffffff"/>'.format(view_x, view_y, view_w, view_h),
        '<style>text{font-family:Arial,Helvetica,sans-serif}.label{font-size:18px;font-weight:700}.small{font-size:12px}.rel{fill:none;stroke:#444;stroke-dasharray:8 6}.dot{fill:#ff2d55;stroke:#ffffff;stroke-width:4}.lp{fill:#ffe7a3;stroke:#a36b00;stroke-width:2}</style>',
        f'<text x="{view_x + 16}" y="{view_y + 26}" class="label">{svg_text(diagram_map["name"])}</text>',
    ]

    for rel in diagram_map["relationships"]:
        b = rel["bounds"]
        c = rel["center_click"]
        parts.append(f'<rect class="rel" x="{b["x"]}" y="{b["y"]}" width="{b["width"]}" height="{b["height"]}"/>')
        parts.append(f'<circle class="dot" cx="{c["x"]}" cy="{c["y"]}" r="9"/>')
        parts.append(f'<text x="{c["x"] + 12}" y="{c["y"] - 8}" class="small">{rel["sequence"]}</text>')
        for key in ("from_edge_click", "to_edge_click"):
            if key in rel:
                p = rel[key]
                parts.append(f'<circle cx="{p["x"]}" cy="{p["y"]}" r="5" fill="#6a00ff"/>')

    for klass in diagram_map["classes"]:
        b = klass["bounds"]
        c = klass["click"]
        fill = klass["style"]["fill"]
        parts.append(f'<rect x="{b["x"]}" y="{b["y"]}" width="{b["width"]}" height="{b["height"]}" fill="{fill}" stroke="#111" stroke-width="2"/>')
        parts.append(f'<circle class="dot" cx="{c["x"]}" cy="{c["y"]}" r="10"/>')
        parts.append(f'<text x="{b["x"] + 6}" y="{b["y"] + 18}" class="small">{klass["sequence"]} {svg_text(klass["name"])}</text>')

    for lp in diagram_map["link_parameters"]:
        b = lp["bounds"]
        c = lp["click"]
        label = lp.get("semantic_class_name") or lp["name"]
        parts.append(f'<rect class="lp" x="{b["x"]}" y="{b["y"]}" width="{b["width"]}" height="{b["height"]}"/>')
        parts.append(f'<circle class="dot" cx="{c["x"]}" cy="{c["y"]}" r="9"/>')
        parts.append(f'<text x="{b["x"] + 6}" y="{b["y"] + 18}" class="small">{lp["sequence"]} {svg_text(label)}</text>')

    parts.append("</svg>")
    out_path.write_text("\n".join(parts) + "\n", encoding="utf-8")
    return str(out_path.relative_to(REPO_ROOT))


def main() -> None:
    export = json.loads(EXPORT_PATH.read_text(encoding="utf-8"))
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))

    diagrams = []
    svg_paths = []
    for diagram in export["diagrams"]:
        diagram_map = build_diagram_map(diagram, spec)
        svg_paths.append(write_svg(diagram_map))
        diagrams.append(diagram_map)

    OUTPUT_JSON.write_text(
        json.dumps(
            {
                "source": str(EXPORT_PATH.relative_to(REPO_ROOT)),
                "coordinate_note": "Use these coordinates as Visual Paradigm export canvas coordinates. For screen clicks, map them to the visible canvas or use the SVG click maps.",
                "svg_maps": svg_paths,
                "diagrams": diagrams,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"wrote {OUTPUT_JSON.relative_to(REPO_ROOT)}")
    for path in svg_paths:
        print(f"wrote {path}")


if __name__ == "__main__":
    main()

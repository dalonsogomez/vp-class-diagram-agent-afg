from __future__ import annotations

import html
import json
import sqlite3
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

from .iweb_profile import IWEB_PROFILE_ID, base_iweb_profile
from .storage import new_id, utc_now
from .validator import validate_spec
from . import vpp_analyzer as va


EXPORT_FORMAT = "VisualParadigmDiagramExport"
EXPORT_VERSION = "1.0"
TEACHER_DIAGRAM_NAMES = {"BD gest BDBiblio", "vista LÓGICO Gestión TablaREfMbro"}


def export_visual_paradigm_diagrams(
    vpp_path: str | Path,
    *,
    output_json: str | Path | None = None,
    diagram_names: list[str] | None = None,
    include_raw_definitions: bool = True,
    include_importable_specs: bool = True,
    project_xml: str | Path | None = None,
    xmi_path: str | Path | None = None,
    excel_path: str | Path | None = None,
    data_zip: str | Path | None = None,
) -> dict[str, Any]:
    source = Path(vpp_path).expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(str(source))

    names_filter = {name for name in diagram_names or [] if name}
    export = _deep_export_from_vpp(
        source,
        names_filter=names_filter,
        include_raw_definitions=include_raw_definitions,
        include_importable_specs=include_importable_specs,
    )
    export["references"] = {}
    if project_xml:
        export["references"]["project_xml"] = parse_project_xml(project_xml)
    if xmi_path:
        export["references"]["xmi"] = parse_xmi(xmi_path)
    if excel_path:
        export["references"]["excel"] = parse_excel_workbook(excel_path)
    if data_zip:
        export["references"]["data_zip"] = summarize_data_zip(data_zip)
    export["cross_checks"] = _cross_check(export)

    if output_json:
        out = Path(output_json).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(export, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        export["output_json"] = str(out)
    return export


def build_iweb_profile_from_exports(exports: list[dict[str, Any]]) -> dict[str, Any]:
    profile = base_iweb_profile()
    profile["observed"].setdefault("exports", [])
    stereotypes: set[str] = set(profile["observed"].get("stereotypes", []))
    class_fills: list[list[int]] = []
    pk_backgrounds: list[list[int]] = []
    fk_foregrounds: list[list[int]] = []

    for export in exports:
        profile["observed"]["exports"].append(
            {
                "path": export.get("project", {}).get("path", ""),
                "diagram_count": len(export.get("diagrams", [])),
                "class_diagrams": [
                    {
                        "name": diagram.get("name", ""),
                        "diagram_kind": diagram.get("diagram_kind", ""),
                        "class_count": len(diagram.get("classes", [])),
                        "relationship_count": len(diagram.get("relationships", [])),
                    }
                    for diagram in export.get("diagrams", [])
                ],
            }
        )
        for diagram in export.get("diagrams", []):
            profile["observed"]["class_diagrams"].append(
                {
                    "name": diagram.get("name", ""),
                    "diagram_kind": diagram.get("diagram_kind", ""),
                    "classes": _strip_raw(diagram.get("classes", [])),
                    "relationships": _strip_raw(diagram.get("relationships", [])),
                }
            )
            for cls in diagram.get("classes", []):
                stereotypes.update(cls.get("stereotypes", []))
                fill = _color_list(cls.get("shape", {}).get("fill_color"))
                if fill:
                    class_fills.append(fill)
                for attr in cls.get("attribute_details", []):
                    if attr.get("key_role") in {"primary", "primary_foreign"}:
                        color = _color_list(attr.get("background"))
                        if color:
                            pk_backgrounds.append(color)
                    if attr.get("key_role") in {"foreign", "primary_foreign"}:
                        color = _color_list(attr.get("foreground"))
                        if color:
                            fk_foregrounds.append(color)
            for rel in diagram.get("relationships", []):
                stereotypes.update(rel.get("stereotypes", []))

    profile["observed"]["stereotypes"] = sorted(stereotypes)
    visual = profile["visual_style"]
    visual["class_fill_color"] = _most_common_color(class_fills, visual["class_fill_color"])
    visual["primary_key_background"] = _most_common_color(pk_backgrounds, visual["primary_key_background"])
    visual["foreign_key_foreground"] = _most_common_color(fk_foregrounds, visual["foreign_key_foreground"])
    profile["notes"] = [
        "Perfil recalculado desde VisualParadigmDiagramExport profundo.",
        "Fuente prioritaria: .vpp original de la profesora; XML/XMI/Excel se usan como validacion cruzada.",
        "Modo examen: generar solo BD y Vista Logica WAE.",
    ]
    return profile


def parse_project_xml(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    root = ET.parse(source).getroot()
    diagrams: list[dict[str, Any]] = []
    for diagram in root.iter():
        if _local_name(diagram.tag) != "Diagram":
            continue
        if diagram.attrib.get("diagramType") != "ClassDiagram":
            continue
        elements = [
            {
                "id": item.attrib.get("{http://www.omg.org/XMI}id", item.attrib.get("xmi:id", "")),
                "subject": item.attrib.get("subject", ""),
                "preferred_shape_type": item.attrib.get("preferredShapeType", ""),
                "geometry": item.attrib.get("geometry", ""),
            }
            for item in diagram
            if _local_name(item.tag) == "DiagramElement"
        ]
        diagrams.append(
            {
                "id": diagram.attrib.get("{http://www.omg.org/XMI}id", diagram.attrib.get("xmi:id", "")),
                "name": diagram.attrib.get("name", ""),
                "type": diagram.attrib.get("diagramType", ""),
                "element_count": len(elements),
                "elements": elements,
            }
        )
    return {
        "path": str(source),
        "project_name": root.attrib.get("name", ""),
        "author": root.attrib.get("author", ""),
        "exporter_version": root.attrib.get("exporterVersion", ""),
        "class_diagrams": diagrams,
    }


def parse_xmi(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    root = ET.parse(source).getroot()
    class_names: list[str] = []
    association_count = 0
    stereotypes: list[str] = []
    comments: list[str] = []
    for item in root.iter():
        tag = _local_name(item.tag)
        xmi_type = item.attrib.get("{http://schema.omg.org/spec/XMI/2.1}type", item.attrib.get("xmi:type", ""))
        if tag == "ownedMember" and xmi_type == "uml:Class" and item.attrib.get("name"):
            class_names.append(item.attrib["name"])
        elif tag == "ownedMember" and xmi_type == "uml:Association":
            association_count += 1
        elif tag == "ownedMember" and xmi_type == "uml:Stereotype" and item.attrib.get("name"):
            stereotypes.append(item.attrib["name"])
        elif tag == "ownedComment" and item.attrib.get("body"):
            comments.append(html.unescape(item.attrib["body"]))
    return {
        "path": str(source),
        "class_names": sorted(set(class_names)),
        "class_count": len(set(class_names)),
        "association_count": association_count,
        "stereotypes": sorted(set(stereotypes)),
        "comments": comments,
    }


def parse_excel_workbook(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    with zipfile.ZipFile(source) as archive:
        shared = _read_shared_strings(archive)
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        relmap = {rel.attrib["Id"]: rel.attrib["Target"] for rel in rels}
        sheets: list[dict[str, Any]] = []
        for sheet in workbook.findall(".//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}sheet"):
            name = sheet.attrib.get("name", "")
            rid = sheet.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id", "")
            target = relmap.get(rid, "")
            if not target:
                continue
            rows = _read_sheet_rows(archive, "xl/" + target.lstrip("/"), shared)
            type_counts = Counter(row[0] for row in rows[1:] if row)
            sheets.append(
                {
                    "name": name,
                    "row_count": len(rows),
                    "type_counts": dict(sorted(type_counts.items())),
                    "header": rows[0] if rows else [],
                }
            )
    return {"path": str(source), "sheets": sheets}


def summarize_data_zip(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    with zipfile.ZipFile(source) as archive:
        entries = [
            {"name": item.filename, "size": item.file_size}
            for item in archive.infolist()
            if not item.is_dir()
        ]
    return {"path": str(source), "entries": entries}


def _deep_export_from_vpp(
    source: Path,
    *,
    names_filter: set[str],
    include_raw_definitions: bool,
    include_importable_specs: bool,
) -> dict[str, Any]:
    connection = sqlite3.connect(str(source))
    try:
        connection.row_factory = sqlite3.Row
        diagrams = va._read_diagrams(connection)
        models = va._read_models(connection)
        diagram_elements = va._read_diagram_elements(connection)
    finally:
        connection.close()

    stereotypes_by_id = {
        model_id: item["name"]
        for model_id, item in models.items()
        if item["model_type"] == "Stereotype" and item.get("name")
    }
    for item in models.values():
        item["stereotypes"] = va._extract_stereotypes(item["definition"], stereotypes_by_id)
        if item["model_type"] == "Class":
            item["attributes"] = va._extract_child_names(item["definition"], "Attribute")
            item["operations"] = va._extract_child_names(item["definition"], "Operation")

    association_class_links = va._extract_association_class_links(models)
    exported_diagrams = []
    for diagram in diagrams.values():
        if diagram["type"] != "ClassDiagram":
            continue
        if names_filter and diagram["name"] not in names_filter:
            continue
        elements = diagram_elements.get(diagram["id"], [])
        normalized = va._summarize_class_diagram(
            diagram,
            elements,
            models,
            stereotypes_by_id,
            association_class_links,
        )
        if include_raw_definitions:
            _attach_raw_definitions(normalized, diagram, elements, models)
        if include_importable_specs:
            normalized["importable_spec"] = _to_importable_spec(normalized)
        exported_diagrams.append(normalized)

    return {
        "format": EXPORT_FORMAT,
        "version": EXPORT_VERSION,
        "created_at": utc_now(),
        "project": {
            "path": str(source),
            "name": source.stem,
            "source": "vpp_sqlite",
            "diagram_count": len(diagrams),
            "model_counts": dict(sorted(Counter(item["model_type"] for item in models.values()).items())),
        },
        "diagrams": exported_diagrams,
        "style_summary": _style_summary(exported_diagrams),
        "warnings": [],
    }


def _attach_raw_definitions(
    diagram_export: dict[str, Any],
    diagram: dict[str, Any],
    elements: list[dict[str, Any]],
    models: dict[str, dict[str, Any]],
) -> None:
    elements_by_model = {item["model_element_id"]: item for item in elements if item.get("model_element_id")}
    diagram_export["raw"] = {"diagram_definition": diagram.get("definition", "")}
    for cls in diagram_export.get("classes", []):
        model = models.get(cls["id"], {})
        element = elements_by_model.get(cls["id"], {})
        cls["raw"] = {
            "model_definition": model.get("definition", ""),
            "diagram_element_definition": element.get("definition", ""),
        }
    for rel in diagram_export.get("relationships", []):
        model = models.get(rel["id"], {})
        element = elements_by_model.get(rel["id"], {})
        rel["raw"] = {
            "model_definition": model.get("definition", ""),
            "diagram_element_definition": element.get("definition", ""),
        }


def _to_importable_spec(diagram: dict[str, Any]) -> dict[str, Any]:
    classes = []
    for cls in diagram.get("classes", []):
        classes.append(
            {
                "id": cls["id"],
                "name": cls["name"],
                "type": "class",
                "stereotypes": cls.get("stereotypes", []),
                "fill_color": _color_list(cls.get("shape", {}).get("fill_color")),
                "show_operations": bool(cls.get("shape", {}).get("show_operations")),
                "attributes": [
                    {
                        "name": attr["name"],
                        "visibility": "-",
                        "key_role": attr.get("key_role", "none"),
                        **({"background": _color_list(attr.get("background"))} if attr.get("background") else {}),
                        **({"foreground": _color_list(attr.get("foreground"))} if attr.get("foreground") else {}),
                    }
                    for attr in cls.get("attribute_details", [])
                ],
                "operations": [{"name": op, "visibility": "+"} for op in cls.get("operations", [])],
                "position": cls.get("shape", {}).get("bounds", {}),
            }
        )
    relationships = []
    for rel in diagram.get("relationships", []):
        item = {
            "id": rel["id"],
            "type": rel.get("type", "association"),
            "from": rel.get("from_id", ""),
            "to": rel.get("to_id", ""),
            "name": rel.get("name", ""),
            "stereotypes": rel.get("stereotypes", []),
        }
        for key in ("from_multiplicity", "to_multiplicity", "from_navigability", "to_navigability"):
            if rel.get(key):
                item[key] = rel[key]
        if rel.get("from_aggregation_kind"):
            item["aggregation_kind"] = rel["from_aggregation_kind"]
            item["aggregation_end"] = "from"
        elif rel.get("to_aggregation_kind"):
            item["aggregation_kind"] = rel["to_aggregation_kind"]
            item["aggregation_end"] = "to"
        if rel.get("association_class_id"):
            item["association_class"] = rel["association_class_id"]
        relationships.append(item)

    spec = {
        "id": new_id("export_spec"),
        "created_at": utc_now(),
        "diagram": {
            "name": diagram.get("name", "Exported Class Diagram"),
            "diagram_kind": diagram.get("diagram_kind", "analysis"),
            "language": "es",
            "style_profile_id": IWEB_PROFILE_ID,
            "layout": "manual",
            "documentation": "\n\n".join(diagram.get("notes", [])),
            "exam_mode": diagram.get("name") in TEACHER_DIAGRAM_NAMES,
        },
        "classes": classes,
        "relationships": relationships,
        "traceability": [],
        "validation": {"errors": [], "warnings": [], "inferred_decisions": []},
    }
    spec["validation"] = validate_spec(spec, base_iweb_profile())
    return spec


def _style_summary(diagrams: list[dict[str, Any]]) -> dict[str, Any]:
    class_fills = []
    pk_backgrounds = []
    fk_foregrounds = []
    stereotypes = Counter()
    show_operation_types = Counter()
    bounds = []
    for diagram in diagrams:
        for cls in diagram.get("classes", []):
            fill = _color_list(cls.get("shape", {}).get("fill_color"))
            if fill:
                class_fills.append(tuple(fill))
            show_operation_types[str(cls.get("shape", {}).get("show_operation_type", ""))] += 1
            if cls.get("shape", {}).get("bounds"):
                bounds.append(cls["shape"]["bounds"])
            for st in cls.get("stereotypes", []):
                stereotypes[st] += 1
            for attr in cls.get("attribute_details", []):
                if attr.get("key_role") in {"primary", "primary_foreign"} and attr.get("background"):
                    pk_backgrounds.append(tuple(_color_list(attr.get("background"))))
                if attr.get("key_role") in {"foreign", "primary_foreign"} and attr.get("foreground"):
                    fk_foregrounds.append(tuple(_color_list(attr.get("foreground"))))
        for rel in diagram.get("relationships", []):
            for st in rel.get("stereotypes", []):
                stereotypes[st] += 1
    return {
        "class_fill_color": _tuple_to_list(_most_common_tuple(class_fills)),
        "primary_key_background": _tuple_to_list(_most_common_tuple(pk_backgrounds)),
        "foreign_key_foreground": _tuple_to_list(_most_common_tuple(fk_foregrounds)),
        "show_operation_type_counts": dict(show_operation_types),
        "stereotype_counts": dict(stereotypes),
        "bounds": {
            "min_width": min((item.get("width", 0) for item in bounds), default=0),
            "max_width": max((item.get("width", 0) for item in bounds), default=0),
            "min_height": min((item.get("height", 0) for item in bounds), default=0),
            "max_height": max((item.get("height", 0) for item in bounds), default=0),
        },
    }


def _cross_check(export: dict[str, Any]) -> dict[str, Any]:
    warnings: list[str] = []
    diagram_names = {diagram.get("name", "") for diagram in export.get("diagrams", [])}
    refs = export.get("references", {})
    project_xml = refs.get("project_xml")
    if project_xml:
        xml_names = {diagram.get("name", "") for diagram in project_xml.get("class_diagrams", [])}
        missing = sorted(diagram_names - xml_names)
        if missing:
            warnings.append("project.xml no contiene diagramas exportados desde .vpp: " + ", ".join(missing))
    xmi = refs.get("xmi")
    if xmi:
        xmi_classes = set(xmi.get("class_names", []))
        vpp_classes = {cls["name"] for diagram in export.get("diagrams", []) for cls in diagram.get("classes", [])}
        missing = sorted(vpp_classes - xmi_classes)
        if missing:
            warnings.append("XMI no contiene todas las clases del .vpp: " + ", ".join(missing[:12]))
    excel = refs.get("excel")
    if excel:
        sheet_names = {sheet.get("name", "") for sheet in excel.get("sheets", [])}
        if "BD gest BDBiblio" not in sheet_names:
            warnings.append("Excel no contiene hoja BD gest BDBiblio.")
        if not any(name.startswith("vista LÓGICO Gestión TablaREfMb") for name in sheet_names):
            warnings.append("Excel no contiene hoja de vista logica esperada.")
    return {"warnings": warnings}


def _read_shared_strings(archive: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in archive.namelist():
        return []
    root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    values = []
    for item in root.findall("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si"):
        values.append(
            "".join(
                node.text or ""
                for node in item.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")
            )
        )
    return values


def _read_sheet_rows(archive: zipfile.ZipFile, path: str, shared: list[str]) -> list[list[str]]:
    root = ET.fromstring(archive.read(path))
    rows = []
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    for row in root.findall(f".//{ns}sheetData/{ns}row"):
        values = []
        for cell in row.findall(f"{ns}c"):
            value = cell.find(f"{ns}v")
            text = value.text if value is not None and value.text is not None else ""
            if cell.attrib.get("t") == "s" and text.isdigit() and int(text) < len(shared):
                text = shared[int(text)]
            values.append(text)
        rows.append(values)
    return rows


def _strip_raw(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    stripped = []
    for item in items:
        clean = {key: value for key, value in item.items() if key != "raw"}
        stripped.append(clean)
    return stripped


def _most_common_color(values: list[list[int]], default: list[int]) -> list[int]:
    if not values:
        return default
    return list(Counter(tuple(value) for value in values).most_common(1)[0][0])


def _most_common_tuple(values: list[tuple[int, ...]]) -> tuple[int, ...] | None:
    if not values:
        return None
    return Counter(values).most_common(1)[0][0]


def _tuple_to_list(value: tuple[int, ...] | None) -> list[int]:
    return list(value) if value else []


def _color_list(value: Any) -> list[int]:
    if value is None:
        return []
    return [int(part) for part in value]


def _local_name(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag

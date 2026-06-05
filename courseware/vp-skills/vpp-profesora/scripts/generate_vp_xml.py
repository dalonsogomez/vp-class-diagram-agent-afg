#!/usr/bin/env python3
"""Generate a Visual Paradigm XML project package from a completed VPP spec."""

from __future__ import annotations

import argparse
import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


NS = "http://www.visual-paradigm.com/product/vpuml/modelexporter"
ET.register_namespace("", NS)

BLUE = "Cr:122,207,245,255"
WHITE = "Cr:255,255,255,255"
BLACK = "Cr:0,0,0,255"

STEREOTYPE_ALIASES = {
    "pagina cte": "página cte",
    "pagina cliente": "página cte",
    "pagina servidor": "página servidor",
    "pagina estatica": "página estática",
    "pagina dinamica": "página dinámica",
    "formulario html": "formulario HTML",
    "link parameter": "link parameter",
    "link": "link",
    "submit": "submit",
    "build": "build",
}


def tag(name: str) -> str:
    return f"{{{NS}}}{name}"


def elem(parent: ET.Element, tag_name: str, **attrs: str) -> ET.Element:
    child = ET.SubElement(parent, tag(tag_name), {k: str(v) for k, v in attrs.items() if v is not None})
    return child


class IdFactory:
    def __init__(self) -> None:
        self.counter = 0

    def new(self, prefix: str) -> str:
        self.counter += 1
        return f"{prefix}{self.counter:012d}"[:16]


def clean_name(value: Any, fallback: str) -> str:
    text = str(value or "").strip()
    return text or fallback


def normalize_stereotype(value: str | None) -> str | None:
    if not value:
        return None
    stripped = value.strip()
    stripped = stripped.strip("<>").strip()
    key = stripped.lower()
    return STEREOTYPE_ALIASES.get(key, stripped)


def normalize_attrs(attrs: Any) -> list[dict[str, str]]:
    normalized: list[dict[str, str]] = []
    for raw in attrs or []:
        if isinstance(raw, str):
            normalized.append({"name": raw})
        elif isinstance(raw, dict):
            item = {str(k): str(v) for k, v in raw.items() if v is not None}
            if item.get("name"):
                normalized.append(item)
    return normalized


def normalize_classes(raw_classes: Any, diagram_kind: str) -> list[dict[str, Any]]:
    classes: list[dict[str, Any]] = []
    for index, raw in enumerate(raw_classes or []):
        if isinstance(raw, str):
            item: dict[str, Any] = {"name": raw}
        elif isinstance(raw, dict):
            item = dict(raw)
        else:
            continue

        item["name"] = clean_name(item.get("name"), f"Class{index + 1}")
        item["attributes"] = normalize_attrs(item.get("attributes"))
        stereotype = normalize_stereotype(item.get("stereotype") or item.get("stereotypes"))
        if stereotype:
            item["stereotype"] = stereotype

        if "x" not in item or "y" not in item:
            cols = 4 if diagram_kind == "database" else 5
            cell_w = 260 if diagram_kind == "database" else 275
            cell_h = 220 if diagram_kind == "database" else 165
            item["x"] = 80 + (index % cols) * cell_w
            item["y"] = 80 + (index // cols) * cell_h

        attr_count = max(1, len(item["attributes"]))
        item.setdefault("width", 175 if diagram_kind == "database" else 155)
        item.setdefault("height", 52 + attr_count * 21)
        classes.append(item)
    return classes


def normalize_associations(raw_associations: Any) -> list[dict[str, str]]:
    associations: list[dict[str, str]] = []
    for raw in raw_associations or []:
        if not isinstance(raw, dict):
            continue
        source = clean_name(raw.get("from") or raw.get("source"), "")
        target = clean_name(raw.get("to") or raw.get("target"), "")
        if not source or not target:
            continue
        stereotype = normalize_stereotype(raw.get("stereotype"))
        kind = str(raw.get("kind") or "association").lower()
        associations.append(
            {
                "from": source,
                "to": target,
                "name": str(raw.get("name") or raw.get("label") or ""),
                "stereotype": stereotype or "",
                "kind": kind,
                "from_multiplicity": str(raw.get("from_multiplicity") or raw.get("source_multiplicity") or ""),
                "to_multiplicity": str(raw.get("to_multiplicity") or raw.get("target_multiplicity") or ""),
            }
        )
    return associations


def relational_note(classes: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for cls in classes:
        parts: list[str] = []
        for attr in cls.get("attributes", []):
            name = attr["name"]
            key = attr.get("key", "").lower()
            if key in {"pk", "primary", "primary-key"}:
                parts.append(f"@{name}")
            else:
                parts.append(name)
        lines.append(f"{cls['name']}=" + "+".join(parts))
    return "\n".join(lines)


def normalize_spec(spec: dict[str, Any]) -> dict[str, Any]:
    project_name = clean_name(spec.get("project_name"), "ProyectoWeb")
    database = dict(spec.get("database_diagram") or {})
    logical = dict(spec.get("logical_diagram") or {})

    database["name"] = clean_name(database.get("name"), f"BD {project_name}")
    logical["name"] = clean_name(logical.get("name"), "vista LOGICO Proceso principal")

    database["classes"] = normalize_classes(database.get("classes"), "database")
    logical["classes"] = normalize_classes(logical.get("classes"), "logical")
    database["associations"] = normalize_associations(database.get("associations"))
    logical["associations"] = normalize_associations(logical.get("associations"))
    database["note"] = str(database.get("note") or relational_note(database["classes"]))

    return {
        "project_name": project_name,
        "database_diagram": database,
        "logical_diagram": logical,
    }


def add_basic_model_props(parent: ET.Element, model_type: str, name: str, stereotype_ids: list[str] | None = None) -> None:
    props = elem(parent, "ModelProperties")
    elem(props, "StringProperty", displayName="Name", name="name", value=name)
    elem(props, "StringProperty", displayName="Model Type", name="modelType", value=model_type)
    elem(props, "ModelsProperty", displayName="Comments", name="comments")
    elem(props, "HTMLProperty", displayName="Description", name="documentation", plainTextValue="")
    elem(props, "StringProperty", displayName="Visibility", name="visibility", value="public" if model_type == "Class" else "Unspecified")
    stereotypes = elem(props, "ModelRefsProperty", displayName="Stereotypes", name="stereotypes")
    for stereotype_id in stereotype_ids or []:
        elem(stereotypes, "ModelRef", id=stereotype_id)
    elem(props, "ModelProperty", displayName="Tagged Values", name="taggedValues")


def add_stereotype(models: ET.Element, ids: IdFactory, name: str) -> str:
    stereotype_id = ids.new("ST")
    model = elem(
        models,
        "Model",
        composite="false",
        considerDefaultProperties="false",
        displayModelType="Stereotype",
        id=stereotype_id,
        modelType="Stereotype",
        name=name,
    )
    add_basic_model_props(model, "Stereotype", name)
    return stereotype_id


def collect_stereotypes(spec: dict[str, Any]) -> dict[str, str]:
    names: set[str] = set()
    for diagram_name in ("database_diagram", "logical_diagram"):
        diagram = spec[diagram_name]
        for cls in diagram.get("classes", []):
            if cls.get("stereotype"):
                names.add(cls["stereotype"])
        for assoc in diagram.get("associations", []):
            if assoc.get("stereotype"):
                names.add(assoc["stereotype"])
    return {name: "" for name in sorted(names)}


def add_class_model(
    package: ET.Element,
    ids: IdFactory,
    cls: dict[str, Any],
    shape_id: str,
    stereotype_ids: dict[str, str],
) -> str:
    class_id = ids.new("CL")
    stereotypes = [stereotype_ids[cls["stereotype"]]] if cls.get("stereotype") else []
    model = elem(
        package,
        "Model",
        composite="false",
        considerDefaultProperties="false",
        displayModelType="Class",
        id=class_id,
        modelType="Class",
        name=cls["name"],
    )
    add_basic_model_props(model, "Class", cls["name"], stereotypes)
    child_models = elem(model, "ChildModels")
    for attr in cls.get("attributes", []):
        attr_id = ids.new("AT")
        attr_model = elem(
            child_models,
            "Model",
            composite="true",
            considerDefaultProperties="false",
            displayModelType="Attribute",
            id=attr_id,
            modelType="Attribute",
            name=attr["name"],
        )
        props = elem(attr_model, "ModelProperties")
        elem(props, "StringProperty", displayName="Name", name="name", value=attr["name"])
        elem(props, "StringProperty", displayName="Model Type", name="modelType", value="Attribute")
        elem(props, "StringProperty", displayName="Visibility", name="visibility", value="private")
        elem(props, "StringProperty", displayName="Type", name="type")
        elem(props, "StringProperty", displayName="Professor Key", name="professorKey", value=attr.get("key", ""))
        elem(props, "StringProperty", displayName="Professor Color", name="professorColor", value=attr.get("color", ""))
    return class_id


def add_association_model(
    package: ET.Element,
    ids: IdFactory,
    assoc: dict[str, str],
    class_ids: dict[str, str],
    stereotype_ids: dict[str, str],
) -> str:
    assoc_id = ids.new("AS")
    stereotypes = [stereotype_ids[assoc["stereotype"]]] if assoc.get("stereotype") else []
    model = elem(
        package,
        "Model",
        composite="false",
        considerDefaultProperties="false",
        displayModelType="Association",
        id=assoc_id,
        modelType="Association",
        name=assoc.get("name", ""),
    )
    add_basic_model_props(model, "Association", assoc.get("name", ""), stereotypes)

    for end_name, class_name, multiplicity in (
        ("FromEnd", assoc["from"], assoc.get("from_multiplicity", "")),
        ("ToEnd", assoc["to"], assoc.get("to_multiplicity", "")),
    ):
        end = elem(model, end_name)
        end_model = elem(
            end,
            "Model",
            composite="true",
            considerDefaultProperties="false",
            displayModelType="Association End",
            id=ids.new("AE"),
            modelType="AssociationEnd",
        )
        props = elem(end_model, "ModelProperties")
        elem(props, "StringProperty", displayName="Name", name="name")
        elem(props, "StringProperty", displayName="Model Type", name="modelType", value="AssociationEnd")
        ref = elem(props, "ModelRefProperty", displayName="End Model Element", name="EndModelElement")
        elem(ref, "ModelRef", id=class_ids[class_name])
        elem(props, "StringProperty", displayName="Multiplicity", name="multiplicity", value=multiplicity or "Unspecified")
        aggregation = "None"
        if end_name == "FromEnd" and assoc.get("kind") == "aggregation":
            aggregation = "Shared"
        if end_name == "FromEnd" and assoc.get("kind") in {"composition", "composite"}:
            aggregation = "Composite"
        elem(props, "StringProperty", displayName="Aggregation Kind", name="aggregationKind", value=aggregation)
        elem(props, "StringProperty", displayName="Navigable", name="navigable", value="Unspecified")
    return assoc_id


def add_diagram_shape(shapes: ET.Element, cls: dict[str, Any], model_id: str, shape_id: str, z: int) -> None:
    shape = elem(
        shapes,
        "Shape",
        height=str(cls["height"]),
        id=shape_id,
        model=model_id,
        name=cls["name"],
        shapeType="Class",
        width=str(cls["width"]),
        x=str(cls["x"]),
        y=str(cls["y"]),
        zorder=str(z),
    )
    props = elem(shape, "DiagramElementProperties")
    elem(props, "IntegerProperty", displayName="ZOrder", name="zOrder", value=str(z))
    elem(props, "IntegerProperty", displayName="X", name="x", value=str(cls["x"]))
    elem(props, "IntegerProperty", displayName="Y", name="y", value=str(cls["y"]))
    elem(props, "IntegerProperty", displayName="Width", name="width", value=str(cls["width"]))
    elem(props, "IntegerProperty", displayName="Height", name="height", value=str(cls["height"]))
    elem(props, "ColorProperty", displayName="Background", name="background", value=BLUE)
    elem(props, "ColorProperty", displayName="Foreground", name="foreground", value=BLACK)
    elem(props, "StringProperty", displayName="Creator Diagram Type", name="creatorDiagramType", value="ClassDiagram")


def add_note_shape(shapes: ET.Element, ids: IdFactory, note: str, y: int) -> None:
    note_id = ids.new("NO")
    shape = elem(
        shapes,
        "Shape",
        height="160",
        id=note_id,
        model=note_id,
        name="",
        shapeType="NOTE",
        width="930",
        x="40",
        y=str(y),
        zorder="1",
    )
    props = elem(shape, "DiagramElementProperties")
    elem(props, "IntegerProperty", displayName="ZOrder", name="zOrder", value="1")
    elem(props, "IntegerProperty", displayName="X", name="x", value="40")
    elem(props, "IntegerProperty", displayName="Y", name="y", value=str(y))
    elem(props, "IntegerProperty", displayName="Width", name="width", value="930")
    elem(props, "IntegerProperty", displayName="Height", name="height", value="160")
    elem(props, "ColorProperty", displayName="Background", name="background", value=BLUE)
    elem(props, "ColorProperty", displayName="Foreground", name="foreground", value=BLACK)
    elem(props, "StringProperty", displayName="Custom Text", name="customText", value=note)


def connector_bounds(source: dict[str, Any], target: dict[str, Any]) -> dict[str, int]:
    sx = int(source["x"]) + int(source["width"]) // 2
    sy = int(source["y"]) + int(source["height"]) // 2
    tx = int(target["x"]) + int(target["width"]) // 2
    ty = int(target["y"]) + int(target["height"]) // 2
    return {
        "x": min(sx, tx),
        "y": min(sy, ty),
        "width": max(80, abs(tx - sx)),
        "height": max(80, abs(ty - sy)),
    }


def add_diagram_connector(
    connectors: ET.Element,
    ids: IdFactory,
    assoc: dict[str, str],
    assoc_id: str,
    shapes_by_class: dict[str, str],
    classes_by_name: dict[str, dict[str, Any]],
    z: int,
) -> None:
    source = classes_by_name[assoc["from"]]
    target = classes_by_name[assoc["to"]]
    bounds = connector_bounds(source, target)
    conn = elem(
        connectors,
        "Connector",
        connectorStyle="Follow Diagram",
        **{
            "from": shapes_by_class[assoc["from"]],
            "to": shapes_by_class[assoc["to"]],
        },
        height=str(bounds["height"]),
        id=ids.new("CO"),
        model=assoc_id,
        name=assoc.get("name", ""),
        shapeType="Association",
        width=str(bounds["width"]),
        x=str(bounds["x"]),
        y=str(bounds["y"]),
        zorder=str(z),
    )
    props = elem(conn, "DiagramElementProperties")
    elem(props, "IntegerProperty", displayName="ZOrder", name="zOrder", value=str(z))
    elem(props, "StringProperty", displayName="Stereotype Label", name="professorStereotypeLabel", value=assoc.get("stereotype", ""))
    elem(props, "StringProperty", displayName="From Multiplicity", name="professorFromMultiplicity", value=assoc.get("from_multiplicity", ""))
    elem(props, "StringProperty", displayName="To Multiplicity", name="professorToMultiplicity", value=assoc.get("to_multiplicity", ""))


def build_project_xml(spec: dict[str, Any]) -> ET.ElementTree:
    ids = IdFactory()
    now_ms = str(int(time.time() * 1000))
    root = ET.Element(
        tag("Project"),
        {
            "author": "vpp-profesora",
            "documentationType": "html",
            "exportedFromDifferentName": "false",
            "exporterVersion": "16.1",
            "name": spec["project_name"],
            "umlVersion": "2.x",
        },
    )

    info = elem(root, "ProjectInfo")
    elem(info, "LogicalView")
    options = elem(info, "ProjectOptions")
    diagram_options = elem(options, "DiagramOptions")
    elem(diagram_options, "ColorProperty", displayName="Default Diagram Background", name="defaultDiagramBackground", value=WHITE)
    elem(diagram_options, "BooleanProperty", displayName="Show Attribute Getter Setter", name="showAttributeGetterSetter", value="false")
    elem(diagram_options, "BooleanProperty", displayName="Show Class Empty Compartments", name="showClassEmptyCompartments", value="false")
    elem(diagram_options, "BooleanProperty", displayName="Default Association Show From Multiplicity", name="defaultAssociationShowFromMultiplicity", value="true")
    elem(diagram_options, "BooleanProperty", displayName="Default Association Show To Multiplicity", name="defaultAssociationShowToMultiplicity", value="true")

    models = elem(root, "Models")
    stereotype_ids = collect_stereotypes(spec)
    for stereo in list(stereotype_ids):
        stereotype_ids[stereo] = add_stereotype(models, ids, stereo)

    diagram_state: list[dict[str, Any]] = []
    for diagram_key in ("database_diagram", "logical_diagram"):
        diagram = spec[diagram_key]
        package_id = ids.new("PK")
        package = elem(
            models,
            "Model",
            composite="false",
            considerDefaultProperties="false",
            displayModelType="Package",
            id=package_id,
            modelType="Package",
            name=diagram["name"],
        )
        add_basic_model_props(package, "Package", diagram["name"])
        child_models = elem(package, "ChildModels")

        class_ids: dict[str, str] = {}
        shape_ids: dict[str, str] = {}
        for cls in diagram["classes"]:
            shape_id = ids.new("SH")
            shape_ids[cls["name"]] = shape_id
            class_ids[cls["name"]] = add_class_model(child_models, ids, cls, shape_id, stereotype_ids)

        assoc_ids: list[tuple[dict[str, str], str]] = []
        for assoc in diagram["associations"]:
            if assoc["from"] not in class_ids or assoc["to"] not in class_ids:
                raise SystemExit(
                    f"Association references unknown class: {assoc['from']} -> {assoc['to']} in {diagram['name']}"
                )
            assoc_ids.append((assoc, add_association_model(child_models, ids, assoc, class_ids, stereotype_ids)))

        diagram_state.append(
            {
                "key": diagram_key,
                "diagram": diagram,
                "class_ids": class_ids,
                "shape_ids": shape_ids,
                "assoc_ids": assoc_ids,
            }
        )

    diagrams = elem(root, "Diagrams")
    for state in diagram_state:
        diagram = state["diagram"]
        diagram_id = ids.new("DG")
        d = elem(
            diagrams,
            "Diagram",
            connectorStyle="Oblique",
            diagramType="ClassDiagram",
            displayDiagramType="Class Diagram",
            documentation="",
            id=diagram_id,
            imageHeight="0",
            imageScale="1.0",
            imageWidth="0",
            name=diagram["name"],
            rtfDocumentation="",
            trimmedHeight="0",
            trimmedWidth="0",
        )
        props = elem(d, "DiagramProperties")
        elem(props, "StringProperty", displayName="Pm Author", name="pmAuthor", value="vpp-profesora")
        elem(props, "StringProperty", displayName="Pm Create Date Time", name="pmCreateDateTime", value=now_ms)

        shapes = elem(d, "Shapes")
        connectors = elem(d, "Connectors")
        classes_by_name = {cls["name"]: cls for cls in diagram["classes"]}
        z = 2
        for cls in diagram["classes"]:
            add_diagram_shape(shapes, cls, state["class_ids"][cls["name"]], state["shape_ids"][cls["name"]], z)
            z += 2
        if state["key"] == "database_diagram" and diagram.get("note"):
            max_y = max((int(cls["y"]) + int(cls["height"]) for cls in diagram["classes"]), default=700)
            add_note_shape(shapes, ids, diagram["note"], max_y + 80)

        for assoc, assoc_id in state["assoc_ids"]:
            add_diagram_connector(connectors, ids, assoc, assoc_id, state["shape_ids"], classes_by_name, z)
            z += 2

    return ET.ElementTree(root)


def generate_project(spec_path: Path, out_dir: Path) -> dict[str, Path]:
    raw = json.loads(spec_path.read_text(encoding="utf-8"))
    spec = normalize_spec(raw)
    out_dir.mkdir(parents=True, exist_ok=True)

    normalized_path = out_dir.parent / "spec.normalized.json"
    normalized_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    tree = build_project_xml(spec)
    xml_path = out_dir / "project.xml"
    ET.indent(tree, space="\t")
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)
    return {"xml": xml_path, "normalized_spec": normalized_path}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path, help="Completed JSON spec.")
    parser.add_argument("--out", required=True, type=Path, help="Output directory for project.xml.")
    args = parser.parse_args()

    result = generate_project(args.spec, args.out)
    print(json.dumps({k: str(v) for k, v in result.items()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

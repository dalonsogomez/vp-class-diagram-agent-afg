from __future__ import annotations

import re
import sqlite3
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any


RELATIONSHIP_MODEL_TYPES = {"Association", "Dependency", "Generalization", "Realization"}
PRIMARY_KEY_BACKGROUND = (255, 255, 255, 255)
FOREIGN_KEY_FOREGROUND = (255, 0, 0, 255)


def analyze_vpp(path: str | Path) -> dict[str, Any]:
    source = Path(path).expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(str(source))

    warnings: list[str] = []
    connection = sqlite3.connect(str(source))
    try:
        connection.row_factory = sqlite3.Row
        diagrams = _read_diagrams(connection)
        models = _read_models(connection)
        diagram_elements = _read_diagram_elements(connection)
    finally:
        connection.close()

    stereotypes_by_id = {
        model_id: item["name"]
        for model_id, item in models.items()
        if item["model_type"] == "Stereotype" and item.get("name")
    }
    association_class_links = _extract_association_class_links(models)
    for item in models.values():
        item["stereotypes"] = _extract_stereotypes(item["definition"], stereotypes_by_id)
        if item["model_type"] == "Class":
            item["attributes"] = _extract_child_names(item["definition"], "Attribute")
            item["operations"] = _extract_child_names(item["definition"], "Operation")

    model_counts = Counter(item["model_type"] for item in models.values())
    diagram_summaries = []
    class_diagrams = []
    for diagram in diagrams.values():
        elements = diagram_elements.get(diagram["id"], [])
        summary = {
            "id": diagram["id"],
            "type": diagram["type"],
            "name": diagram["name"],
            "element_count": len(elements),
        }
        diagram_summaries.append(summary)
        if diagram["type"] == "ClassDiagram":
            class_diagrams.append(
                _summarize_class_diagram(
                    diagram,
                    elements,
                    models,
                    stereotypes_by_id,
                    association_class_links,
                )
            )

    observed_stereotypes = sorted(
        {
            stereotype
            for item in models.values()
            for stereotype in item.get("stereotypes", [])
            if stereotype
        }
    )
    observed_classes = sorted(
        {
            item["name"]
            for item in models.values()
            if item["model_type"] == "Class" and item.get("name")
        }
    )
    if not class_diagrams:
        warnings.append("No class diagrams were found in the Visual Paradigm project.")

    return {
        "path": str(source),
        "kind": "vpp",
        "diagrams": diagram_summaries,
        "class_diagrams": class_diagrams,
        "model_counts": dict(sorted(model_counts.items())),
        "stereotypes": observed_stereotypes,
        "observed_classes": observed_classes,
        "warnings": warnings,
    }


def _read_diagrams(connection: sqlite3.Connection) -> dict[str, dict[str, Any]]:
    rows = connection.execute("select ID, DIAGRAM_TYPE, PARENT_MODEL_ID, NAME, DEFINITION from DIAGRAM").fetchall()
    return {
        row["ID"]: {
            "id": row["ID"],
            "type": row["DIAGRAM_TYPE"],
            "parent_model_id": row["PARENT_MODEL_ID"] or "",
            "name": row["NAME"] or "",
            "definition": _decode_blob(row["DEFINITION"]),
        }
        for row in rows
    }


def _read_models(connection: sqlite3.Connection) -> dict[str, dict[str, Any]]:
    rows = connection.execute("select ID, MODEL_TYPE, NAME, DEFINITION from MODEL_ELEMENT").fetchall()
    models: dict[str, dict[str, Any]] = {}
    for row in rows:
        models[row["ID"]] = {
            "id": row["ID"],
            "model_type": row["MODEL_TYPE"],
            "name": row["NAME"] or "",
            "definition": _decode_blob(row["DEFINITION"]),
        }
    return models


def _read_diagram_elements(connection: sqlite3.Connection) -> dict[str, list[dict[str, Any]]]:
    rows = connection.execute(
        """
        select ID, SHAPE_TYPE, DIAGRAM_ID, MODEL_ELEMENT_ID, COMPOSITE_MODEL_ELEMENT_ADDRESS,
               REF_MODEL_ELEMENT_ADDRESS, DEFINITION
        from DIAGRAM_ELEMENT
        """
    ).fetchall()
    by_diagram: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_diagram.setdefault(row["DIAGRAM_ID"], []).append(
            {
                "id": row["ID"],
                "shape_type": row["SHAPE_TYPE"],
                "diagram_id": row["DIAGRAM_ID"],
                "model_element_id": row["MODEL_ELEMENT_ID"] or "",
                "composite_model_element_address": row["COMPOSITE_MODEL_ELEMENT_ADDRESS"] or "",
                "ref_model_element_address": row["REF_MODEL_ELEMENT_ADDRESS"] or "",
                "definition": _decode_blob(row["DEFINITION"]),
            }
        )
    return by_diagram


def _summarize_class_diagram(
    diagram: dict[str, Any],
    elements: list[dict[str, Any]],
    models: dict[str, dict[str, Any]],
    stereotypes_by_id: dict[str, str],
    association_class_links: dict[str, dict[str, str]] | None = None,
) -> dict[str, Any]:
    classes: list[dict[str, Any]] = []
    relationships: list[dict[str, Any]] = []
    notes: list[str] = []
    seen_classes: set[str] = set()
    seen_relationships: set[str] = set()

    for element in elements:
        model = models.get(element["model_element_id"])
        if not model:
            continue
        model_type = model["model_type"]
        if model_type == "Class" and model["id"] not in seen_classes:
            inline_stereotypes, clean_name = _extract_inline_stereotypes(model["name"])
            model_stereotypes = _unique([*model.get("stereotypes", []), *inline_stereotypes])
            shape = _extract_shape_metadata(element.get("definition", ""), model["definition"])
            classes.append(
                {
                    "id": model["id"],
                    "diagram_element_id": element["id"],
                    "shape_type": element.get("shape_type", ""),
                    "name": clean_name or model["name"],
                    "raw_name": model["name"],
                    "stereotypes": model_stereotypes,
                    "inline_stereotypes": inline_stereotypes,
                    "attributes": model.get("attributes", []),
                    "attribute_details": _enrich_attribute_details(model["definition"], shape.get("attribute_styles", {})),
                    "operations": model.get("operations", []),
                    "shape": shape,
                }
            )
            seen_classes.add(model["id"])
        elif model_type in RELATIONSHIP_MODEL_TYPES and model["id"] not in seen_relationships:
            relationship = _summarize_relationship(model, models, stereotypes_by_id, element.get("definition", ""))
            relationship["diagram_element_id"] = element["id"]
            relationship["shape_type"] = element.get("shape_type", "")
            link = (association_class_links or {}).get(model["id"])
            if link:
                relationship["association_class_id"] = link.get("class_id", "")
                relationship["association_class"] = models.get(link.get("class_id", ""), {}).get("name", "")
                relationship["association_class_link_id"] = link.get("association_class_id", "")
            relationships.append(relationship)
            seen_relationships.add(model["id"])
        elif model_type == "NOTE":
            text = _extract_note_text(model["definition"])
            if text:
                notes.append(text)

    return {
        "id": diagram["id"],
        "name": diagram["name"],
        "diagram_kind": infer_diagram_kind(diagram["name"]),
        "type": diagram.get("type", "ClassDiagram"),
        "parent_model_id": diagram.get("parent_model_id", ""),
        "classes": classes,
        "relationships": relationships,
        "notes": notes,
        "stereotypes": sorted(
            {
                stereotype
                for item in classes + relationships
                for stereotype in item.get("stereotypes", [])
                if stereotype
            }
        ),
    }


def _extract_association_class_links(models: dict[str, dict[str, Any]]) -> dict[str, dict[str, str]]:
    links: dict[str, dict[str, str]] = {}
    for item in models.values():
        if item.get("model_type") != "AssociationClass":
            continue
        definition = item.get("definition", "")
        class_match = re.search(r"fromModel=<([^>]+)>;", definition)
        association_match = re.search(r"toModel=<([^>]+)>;", definition)
        if not class_match or not association_match:
            continue
        class_id = _normalize_model_ref(class_match.group(1))
        association_id = _normalize_model_ref(association_match.group(1))
        links[association_id] = {
            "association_class_id": item["id"],
            "class_id": class_id,
            "association_id": association_id,
        }
    return links


def _summarize_relationship(
    model: dict[str, Any],
    models: dict[str, dict[str, Any]],
    stereotypes_by_id: dict[str, str],
    diagram_definition: str = "",
) -> dict[str, Any]:
    endpoints = _extract_endpoints(model["definition"])
    from_endpoint = endpoints[0] if len(endpoints) > 0 else {}
    to_endpoint = endpoints[1] if len(endpoints) > 1 else {}
    from_id = _normalize_model_ref(from_endpoint.get("model_id", ""))
    to_id = _normalize_model_ref(to_endpoint.get("model_id", ""))
    inline_stereotypes, clean_name = _extract_inline_stereotypes(model["name"] or "")
    stereotypes = _unique([*_extract_stereotypes(model["definition"], stereotypes_by_id), *inline_stereotypes])
    shape = _extract_connector_metadata(diagram_definition)
    return {
        "id": model["id"],
        "type": _relationship_type(model["model_type"]),
        "name": clean_name,
        "raw_name": model["name"] or "",
        "from_id": from_id,
        "from": models.get(from_id, {}).get("name", ""),
        "to_id": to_id,
        "to": models.get(to_id, {}).get("name", ""),
        "from_multiplicity": from_endpoint.get("multiplicity", ""),
        "to_multiplicity": to_endpoint.get("multiplicity", ""),
        "from_navigability": from_endpoint.get("navigability", ""),
        "to_navigability": to_endpoint.get("navigability", ""),
        "from_aggregation_kind": from_endpoint.get("aggregation_kind", ""),
        "to_aggregation_kind": to_endpoint.get("aggregation_kind", ""),
        "stereotypes": stereotypes,
        "shape": shape,
    }


def infer_diagram_kind(name: str) -> str:
    normalized = _normalize_text(name)
    if "mapa" in normalized and "naveg" in normalized:
        return "navigation"
    if "componente" in normalized or "component" in normalized:
        return "component_wae"
    if "logic" in normalized:
        return "logical_wae"
    if normalized.startswith("bd ") or " bd " in f" {normalized} " or "base de datos" in normalized:
        return "database"
    return "analysis"


def _extract_child_names(definition: str, child_type: str) -> list[str]:
    pattern = re.compile(r'\{[^{}]*:"([^"]+)":' + re.escape(child_type) + r"\s*\{")
    return _unique(match.group(1) for match in pattern.finditer(definition))


def _extract_child_details(definition: str, child_type: str) -> list[dict[str, str]]:
    pattern = re.compile(r'([^\s{}:=;,]+):"([^"]+)":' + re.escape(child_type) + r"\s*\{")
    return [
        {"id": match.group(1), "name": match.group(2)}
        for match in pattern.finditer(definition)
    ]


def _extract_stereotypes(definition: str, stereotypes_by_id: dict[str, str]) -> list[str]:
    match = re.search(r"stereotypes=\((.*?)\);", definition, re.S)
    if not match:
        return []
    names: list[str] = []
    for raw in re.findall(r"<([^>]+)>", match.group(1)):
        stereotype_id = _normalize_model_ref(raw)
        if stereotype_id in stereotypes_by_id:
            names.append(stereotypes_by_id[stereotype_id])
    return _unique(names)


def _extract_endpoints(definition: str) -> list[dict[str, str]]:
    endpoints: list[dict[str, str]] = []
    for match in re.finditer(r"EndModelElement=<([^>]+)>;", definition):
        start = definition.rfind("AssociationEnd {", 0, match.start())
        if start < 0:
            start = match.start()
        end = definition.find("Direction=", match.end())
        if end < 0:
            end = min(len(definition), match.end() + 180)
        segment = definition[start:end]
        multiplicity = ""
        multiplicity_match = re.search(r'multiplicity="([^"]+)"', segment)
        if multiplicity_match:
            multiplicity = multiplicity_match.group(1)
        navigability = _extract_assignment(segment, "navigable")
        aggregation_kind = _extract_assignment(segment, "aggregationKind")
        endpoints.append(
            {
                "model_id": _normalize_model_ref(match.group(1)),
                "multiplicity": multiplicity,
                "navigability": _normalize_navigability(navigability),
                "aggregation_kind": _normalize_aggregation_kind(aggregation_kind),
            }
        )
    return endpoints[:2]


def _relationship_type(model_type: str) -> str:
    if model_type == "Generalization":
        return "generalization"
    if model_type == "Realization":
        return "realization"
    if model_type == "Dependency":
        return "dependency"
    return "association"


def _extract_note_text(definition: str) -> str:
    for pattern in (r'documentation="([^"]+)"', r'name="([^"]+)"', r'text="([^"]+)"'):
        match = re.search(pattern, definition, re.S)
        if match:
            return _unescape_value(match.group(1))
    return ""


def _decode_blob(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return str(value)


def _extract_shape_metadata(diagram_definition: str, model_definition: str) -> dict[str, Any]:
    attribute_styles = _extract_compartment_color_models(diagram_definition)
    return {
        "bounds": _extract_bounds(diagram_definition),
        "fill_color": _extract_color(diagram_definition, "_fillColor", "color1"),
        "background": _extract_color(diagram_definition, "background"),
        "foreground": _extract_color(diagram_definition, "foreground"),
        "show_operation_type": _extract_int_assignment(diagram_definition, "showOperationType"),
        "show_attribute_type": _extract_int_assignment(diagram_definition, "showAttributeType"),
        "show_operations": _extract_int_assignment(diagram_definition, "showOperationType") not in (0, None),
        "attribute_styles": attribute_styles,
        "key_roles": {
            detail["name"]: _key_role(attribute_styles.get(detail["id"], {}))
            for detail in _extract_child_details(model_definition, "Attribute")
        },
    }


def _extract_connector_metadata(diagram_definition: str) -> dict[str, Any]:
    return {
        "show_stereotypes": _extract_bool_assignment(diagram_definition, "showStereotypes"),
        "show_from_multiplicity": _extract_bool_assignment(diagram_definition, "showFromMultiplicity"),
        "show_to_multiplicity": _extract_bool_assignment(diagram_definition, "showToMultiplicity"),
        "show_navigation_arrows": _extract_int_assignment(diagram_definition, "showNavigationArrows"),
        "points": _extract_quoted_assignment(diagram_definition, "_points"),
    }


def _enrich_attribute_details(model_definition: str, attribute_styles: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    details: list[dict[str, Any]] = []
    for item in _extract_child_details(model_definition, "Attribute"):
        style = attribute_styles.get(item["id"], {})
        details.append(
            {
                "id": item["id"],
                "name": item["name"],
                "key_role": _key_role(style),
                "background": style.get("background"),
                "foreground": style.get("foreground"),
            }
        )
    return details


def _extract_compartment_color_models(definition: str) -> dict[str, dict[str, Any]]:
    styles: dict[str, dict[str, Any]] = {}
    for block_match in re.finditer(r"@CompartmentColorModel=\((.*?)\);", definition, re.S):
        block = block_match.group(1)
        proxy = re.search(r'@proxy="([^"]+)"', block)
        if not proxy:
            continue
        style: dict[str, Any] = {}
        foreground = _extract_color(block, "foreground")
        background = _extract_color(block, "background")
        if foreground:
            style["foreground"] = foreground
        if background:
            style["background"] = background
        styles[proxy.group(1)] = style
    return styles


def _extract_bounds(definition: str) -> dict[str, int]:
    return {
        key: value
        for key, value in {
            "x": _extract_int_assignment(definition, "x"),
            "y": _extract_int_assignment(definition, "y"),
            "width": _extract_int_assignment(definition, "width"),
            "height": _extract_int_assignment(definition, "height"),
        }.items()
        if value is not None
    }


def _extract_color(definition: str, field: str, nested_field: str | None = None) -> tuple[int, int, int, int] | None:
    if nested_field:
        pattern = (
            re.escape(field)
            + r"=\((.*?)@"
            + re.escape(nested_field)
            + r"=\(\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)"
        )
    else:
        pattern = re.escape(field) + r"=\(\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)"
    match = re.search(pattern, definition, re.S)
    if not match:
        return None
    groups = match.groups()[-4:]
    return tuple(int(value) for value in groups)  # type: ignore[return-value]


def _extract_int_assignment(definition: str, field: str) -> int | None:
    match = re.search(re.escape(field) + r"=(-?\d+);", definition)
    return int(match.group(1)) if match else None


def _extract_bool_assignment(definition: str, field: str) -> bool | None:
    match = re.search(re.escape(field) + r"=([TF]);", definition)
    if not match:
        return None
    return match.group(1) == "T"


def _extract_quoted_assignment(definition: str, field: str) -> str:
    match = re.search(re.escape(field) + r'="([^"]*)"', definition)
    return match.group(1) if match else ""


def _extract_assignment(definition: str, field: str) -> str:
    match = re.search(re.escape(field) + r'=([^;\s]+);', definition)
    if not match:
        match = re.search(re.escape(field) + r'="([^"]*)"', definition)
    return match.group(1).strip('"') if match else ""


def _key_role(style: dict[str, Any]) -> str:
    has_primary = tuple(style.get("background") or ()) == PRIMARY_KEY_BACKGROUND
    has_foreign = tuple(style.get("foreground") or ()) == FOREIGN_KEY_FOREGROUND
    if has_primary and has_foreign:
        return "primary_foreign"
    if has_primary:
        return "primary"
    if has_foreign:
        return "foreign"
    return "none"


def _extract_inline_stereotypes(name: str) -> tuple[list[str], str]:
    stereotypes = [_normalize_stereotype(match) for match in re.findall(r"<<([^>]+)>>", name)]
    clean_name = re.sub(r"<<[^>]+>>", "", name).strip()
    return _unique(stereotypes), clean_name


def _normalize_stereotype(value: str) -> str:
    text = re.sub(r"\s+", " ", value).strip()
    normalized = _normalize_text(text)
    mapping = {
        "pagina pte": "página pte",
        "pagina cliente": "página cliente",
        "pagina servidor": "página servidor",
        "formulario html": "formulario HTML",
        "link parameter": "link parameter",
        "link": "link",
        "submit": "submit",
        "build": "build",
        "forward": "forward",
        "include": "include",
        "pantalla": "pantalla",
        "formulario": "formulario",
        "hoja estilo": "hoja estilo",
    }
    return mapping.get(normalized, text)


def _normalize_navigability(value: str) -> str:
    normalized = value.lower()
    if normalized == "1":
        return "navigable"
    if normalized == "2":
        return "non_navigable"
    if normalized == "0":
        return "unspecified"
    if "non" in normalized:
        return "non_navigable"
    if "navigable" in normalized:
        return "navigable"
    if "unspecified" in normalized:
        return "unspecified"
    return ""


def _normalize_aggregation_kind(value: str) -> str:
    normalized = value.lower()
    if normalized == "67":
        return "composite"
    if normalized == "66":
        return "shared"
    if "composite" in normalized or "composited" in normalized:
        return "composite"
    if "shared" in normalized or "aggregation" in normalized:
        return "shared"
    if "none" in normalized:
        return "none"
    return ""


def _normalize_model_ref(value: str) -> str:
    raw = value.strip()
    if ":" in raw:
        return raw.split(":")[-1]
    if "$" in raw:
        return raw.split("$")[0]
    return raw


def _normalize_text(value: str) -> str:
    text = unicodedata.normalize("NFKD", value.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", text).strip()


def _unescape_value(value: str) -> str:
    return value.replace(r"\n", "\n").replace(r"\"", '"').strip()


def _unique(values: Any) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        text = str(value).strip()
        if text and text not in seen:
            seen.add(text)
            result.append(text)
    return result

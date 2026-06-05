from __future__ import annotations

from typing import Any


RELATIONSHIP_TYPES = {
    "association",
    "aggregation",
    "composition",
    "generalization",
    "realization",
    "dependency",
}

DIAGRAM_KINDS = {
    "database",
    "navigation",
    "logical_wae",
    "component_wae",
    "analysis",
}

CONTENT_OPTIONAL_STEREOTYPES = {
    "pantalla",
    "formulario",
    "página cliente",
    "página cte",
    "formulario HTML",
    "página servidor",
    "hoja estilo",
    "link parameter",
    "página estática",
    "página dinámica",
    "boundary",
    "control",
    "entity",
}


def validate_spec(spec: dict[str, Any], style: dict[str, Any] | None = None) -> dict[str, list[str]]:
    style = style or {}
    errors: list[str] = []
    warnings: list[str] = []
    inferred: list[str] = []

    classes = spec.get("classes", [])
    relationships = spec.get("relationships", [])
    diagram = spec.get("diagram", {})
    if not diagram.get("name"):
        errors.append("diagram.name is required.")
    diagram_kind = diagram.get("diagram_kind")
    if diagram_kind and diagram_kind not in DIAGRAM_KINDS:
        warnings.append(f"diagram.diagram_kind {diagram_kind!r} is not a known IWEB diagram kind.")
    if not classes:
        errors.append("At least one class is required.")

    ids: set[str] = set()
    for item in classes:
        class_id = item.get("id")
        if not class_id:
            errors.append(f"Class without id: {item}")
            continue
        if class_id in ids:
            errors.append(f"Duplicate class id: {class_id}")
        ids.add(class_id)
        if not item.get("name"):
            errors.append(f"Class {class_id} has no name.")
        if item.get("type") not in (None, "class", "abstract", "interface", "enum"):
            warnings.append(f"Class {class_id} has unknown type {item.get('type')!r}; plugin will use class.")
        stereotypes = item.get("stereotypes", [])
        if stereotypes is not None and not isinstance(stereotypes, list):
            errors.append(f"Class {class_id} stereotypes must be an array.")
        stereotype_list = stereotypes if isinstance(stereotypes, list) else []
        has_content_optional_stereotype = any(st in CONTENT_OPTIONAL_STEREOTYPES for st in stereotype_list)
        if not item.get("attributes") and not item.get("operations") and not has_content_optional_stereotype:
            warnings.append(f"Class {item.get('name', class_id)} has no attributes or operations.")

    for rel in relationships:
        rel_id = rel.get("id", "<missing id>")
        rel_type = rel.get("type", "association")
        if rel_type not in RELATIONSHIP_TYPES:
            errors.append(f"Relationship {rel_id} has unsupported type: {rel_type}")
        stereotypes = rel.get("stereotypes", [])
        if stereotypes is not None and not isinstance(stereotypes, list):
            errors.append(f"Relationship {rel_id} stereotypes must be an array.")
        if rel.get("from") not in ids:
            errors.append(f"Relationship {rel_id} has unknown from class: {rel.get('from')}")
        if rel.get("to") not in ids:
            errors.append(f"Relationship {rel_id} has unknown to class: {rel.get('to')}")
        if rel.get("from") == rel.get("to"):
            warnings.append(f"Relationship {rel_id} is self-referential.")
        if diagram_kind == "database" and rel.get("name"):
            errors.append(
                f"Relationship {rel_id} in database diagram must not have a visible name; "
                "teacher style keeps BD associations as line plus multiplicity only."
            )
        if style.get("requires_multiplicity") and rel_type in {"association", "aggregation", "composition"}:
            if not rel.get("from_multiplicity") or not rel.get("to_multiplicity"):
                warnings.append(f"Relationship {rel_id} is missing multiplicity required by style profile.")

    if spec.get("traceability") is None:
        warnings.append("traceability is missing; teacher review will be harder.")
    elif not spec.get("traceability"):
        warnings.append("traceability is empty; include PDF page evidence for important elements.")

    _validate_iweb_profile(spec, style, warnings)

    if not errors:
        inferred.append("Spec is structurally valid for the Visual Paradigm importer.")
    return {"errors": errors, "warnings": warnings, "inferred_decisions": inferred}


def _validate_iweb_profile(spec: dict[str, Any], style: dict[str, Any], warnings: list[str]) -> None:
    if style.get("id") not in {"iweb_conallen_profesora", "iweb_conallen_profesora_v2"}:
        return
    diagram = spec.get("diagram", {})
    diagram_kind = diagram.get("diagram_kind")
    kind_rules = style.get("diagram_kinds", {}).get(diagram_kind, {})
    expected_class_stereotypes = set(kind_rules.get("class_stereotypes", []))
    expected_relationship_stereotypes = set(kind_rules.get("relationship_stereotypes", []))
    if expected_class_stereotypes:
        actual = {
            stereotype
            for cls in spec.get("classes", [])
            for stereotype in cls.get("stereotypes", [])
        }
        if not actual.intersection(expected_class_stereotypes):
            warnings.append(
                f"IWEB profile expected at least one class stereotype from "
                f"{sorted(expected_class_stereotypes)} for {diagram_kind}."
            )
    if expected_relationship_stereotypes and spec.get("relationships"):
        actual_rel = {
            stereotype
            for rel in spec.get("relationships", [])
            for stereotype in rel.get("stereotypes", [])
        }
        if not actual_rel.intersection(expected_relationship_stereotypes):
            warnings.append(
                f"IWEB profile expected relationship stereotypes from "
                f"{sorted(expected_relationship_stereotypes)} for {diagram_kind}."
            )

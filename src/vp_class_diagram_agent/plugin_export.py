from __future__ import annotations

import json
import shutil
from collections import Counter
from pathlib import Path
from typing import Any

from .iweb_profile import IWEB_PROFILE_ID, base_iweb_profile
from .storage import utc_now


PLUGIN_EXPORT_FORMAT = "VisualParadigmPluginExport"
NORMALIZED_PLUGIN_EXPORT_FORMAT = "VisualParadigmPluginExportNormalized"
CANON_CLASS_FILL = [122, 207, 245, 255]
PK_BACKGROUND = [255, 255, 255, 255]
FK_FOREGROUND = [255, 0, 0, 255]


def ingest_plugin_export(
    export_json: str | Path,
    *,
    controlled_copy: str | Path | None = None,
    normalized_json: str | Path | None = None,
    dossier_markdown: str | Path | None = None,
    profile_id: str = IWEB_PROFILE_ID,
) -> dict[str, Any]:
    source = Path(export_json).expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(str(source))

    copy_path = None
    if controlled_copy:
        copy_path = Path(controlled_copy).expanduser().resolve()
        copy_path.parent.mkdir(parents=True, exist_ok=True)
        if source != copy_path:
            shutil.copy2(source, copy_path)

    raw = _read_json(copy_path or source)
    normalized = normalize_plugin_export(raw, source_path=str(copy_path or source))
    profile = build_iweb_profile_from_plugin_export(normalized, profile_id=profile_id)
    dossier = render_plugin_export_dossier(normalized)

    normalized_path = None
    if normalized_json:
        normalized_path = Path(normalized_json).expanduser().resolve()
        normalized_path.parent.mkdir(parents=True, exist_ok=True)
        normalized_path.write_text(json.dumps(normalized, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    dossier_path = None
    if dossier_markdown:
        dossier_path = Path(dossier_markdown).expanduser().resolve()
        dossier_path.parent.mkdir(parents=True, exist_ok=True)
        dossier_path.write_text(dossier, encoding="utf-8")

    return {
        "source_path": str(source),
        "controlled_copy": str(copy_path) if copy_path else "",
        "normalized_path": str(normalized_path) if normalized_path else "",
        "dossier_path": str(dossier_path) if dossier_path else "",
        "normalized": normalized,
        "profile": profile,
        "dossier": dossier,
    }


def normalize_plugin_export(raw: dict[str, Any], *, source_path: str = "") -> dict[str, Any]:
    if raw.get("format") != PLUGIN_EXPORT_FORMAT:
        raise ValueError(f"Unsupported plugin export format: {raw.get('format')!r}")

    diagrams = [_normalize_diagram(diagram) for diagram in raw.get("diagrams", [])]
    return {
        "format": NORMALIZED_PLUGIN_EXPORT_FORMAT,
        "version": "1.0",
        "created_at": utc_now(),
        "source_path": source_path,
        "plugin_export": {
            "format": raw.get("format", ""),
            "version": raw.get("version", ""),
            "source": raw.get("source", ""),
            "project": raw.get("project", {}),
        },
        "diagrams": diagrams,
        "style_summary": _style_summary(diagrams),
        "teacher_rules": _teacher_rules(),
        "warnings": _warnings(diagrams),
    }


def build_iweb_profile_from_plugin_export(normalized: dict[str, Any], *, profile_id: str = IWEB_PROFILE_ID) -> dict[str, Any]:
    profile = base_iweb_profile()
    profile["id"] = profile_id
    observed = profile["observed"]
    observed.setdefault("plugin_exports", [])
    observed["plugin_exports"].append(
        {
            "source_path": normalized.get("source_path", ""),
            "format": normalized.get("plugin_export", {}).get("format", ""),
            "project": normalized.get("plugin_export", {}).get("project", {}),
            "diagram_count": len(normalized.get("diagrams", [])),
        }
    )
    observed["class_diagrams"] = [
        {
            "name": diagram["name"],
            "diagram_kind": diagram["diagram_kind"],
            "class_count": diagram["semantic_class_count"],
            "association_class_artifact_count": diagram["association_class_artifact_count"],
            "relationship_count": diagram["relationship_count"],
            "classes": diagram["semantic_classes"],
            "relationships": diagram["relationships"],
        }
        for diagram in normalized.get("diagrams", [])
    ]
    observed["stereotypes"] = sorted(
        {
            stereotype
            for diagram in normalized.get("diagrams", [])
            for stereotype in [
                *diagram.get("class_stereotypes", []),
                *diagram.get("relationship_stereotypes", []),
            ]
        }
    )

    style = normalized.get("style_summary", {})
    visual = profile["visual_style"]
    visual["class_fill_color"] = style.get("class_fill_color") or visual["class_fill_color"]
    visual["primary_key_background"] = style.get("primary_key_background") or visual["primary_key_background"]
    visual["foreign_key_foreground"] = style.get("foreign_key_foreground") or visual["foreign_key_foreground"]
    visual["database_show_operations"] = False
    visual["logical_show_operations"] = False

    profile["diagram_kinds"]["logical_wae"]["class_stereotypes"] = [
        "página cte",
        "formulario HTML",
        "página servidor",
        "link parameter",
    ]
    profile["diagram_kinds"]["logical_wae"]["relationship_stereotypes"] = ["link", "submit", "build"]
    profile["notes"] = [
        "Perfil recalculado desde VisualParadigmPluginExport generado por el plugin Open API.",
        "Fuente prioritaria para estilo observable: JSON exportado desde Visual Paradigm Desktop.",
        "Modo examen: generar solo BD y Vista Logica WAE.",
        "Los AssociationClass sin nombre del export se consideran artefactos Visual Paradigm, no clases del enunciado.",
    ]
    return profile


def render_plugin_export_dossier(normalized: dict[str, Any]) -> str:
    lines: list[str] = []
    project = normalized.get("plugin_export", {}).get("project", {})
    style = normalized.get("style_summary", {})
    lines.extend(
        [
            "# Perfil IWEB/Conallen desde Export JSON del Plugin",
            "",
            "## 1. Inventario del archivo",
            "",
            f"- Archivo fuente: `{normalized.get('source_path', '')}`",
            f"- Formato: `{normalized.get('plugin_export', {}).get('format', '')}`",
            f"- Versión: `{normalized.get('plugin_export', {}).get('version', '')}`",
            f"- Proyecto Visual Paradigm: `{project.get('name', '')}`",
            f"- Ruta original del proyecto: `{project.get('path', '')}`",
            f"- Diagramas exportados: `{len(normalized.get('diagrams', []))}`",
            "",
            "## 2. Reglas visuales inferidas",
            "",
            f"- Color de clase canónico: `RGB{tuple((style.get('class_fill_color') or [])[:3])}`.",
            f"- PK: background `RGB{tuple((style.get('primary_key_background') or [])[:3])}`.",
            f"- FK: foreground `RGB{tuple((style.get('foreign_key_foreground') or [])[:3])}`.",
            "- Fondo de diagrama: blanco.",
            "- Operaciones de BD: pueden existir en el modelo, pero deben quedar ocultas o no priorizarse en examen.",
            "",
            "## 3. Diagramas detectados",
            "",
        ]
    )
    for diagram in normalized.get("diagrams", []):
        lines.extend(
            [
                f"### {diagram['name']}",
                "",
                f"- Tipo normalizado: `{diagram['diagram_kind']}`.",
                f"- Clases semánticas: `{diagram['semantic_class_count']}`.",
                f"- Artefactos `AssociationClass` sin nombre: `{diagram['association_class_artifact_count']}`.",
                f"- Relaciones: `{diagram['relationship_count']}`.",
                f"- Notas: `{diagram['note_count']}`.",
                f"- Estereotipos de clase: `{', '.join(diagram['class_stereotypes']) or 'ninguno'}`.",
                f"- Estereotipos de relación: `{', '.join(diagram['relationship_stereotypes']) or 'ninguno'}`.",
                "",
            ]
        )
        if diagram["diagram_kind"] == "database":
            lines.append("Clases BD:")
            for cls in diagram["semantic_classes"]:
                attrs = ", ".join(
                    _format_attr_for_dossier(attr)
                    for attr in cls.get("attributes", [])
                )
                lines.append(f"- `{cls['name']}`: {attrs}")
            lines.append("")
            lines.append("Asociaciones BD:")
            for rel in diagram["relationships"]:
                lines.append(
                    "- "
                    f"`{rel['from']['class_name']}` "
                    f"({rel['from']['multiplicity']}) -> "
                    f"`{rel['to']['class_name']}` "
                    f"({rel['to']['multiplicity']}), "
                    f"agregación `{rel['from']['aggregation_kind']}/{rel['to']['aggregation_kind']}`, "
                    f"navegabilidad `{rel['from']['navigability']}/{rel['to']['navigability']}`"
                )
            lines.append("")
            if diagram.get("notes"):
                lines.append("Notas del diagrama:")
                for note in diagram["notes"]:
                    text = note.get("text") or note.get("documentation") or note.get("name") or "<nota sin texto exportado>"
                    lines.append(f"- `{text}`")
                lines.append("")
        if diagram["diagram_kind"] == "logical_wae":
            lines.append("Clases Vista Lógica por estereotipo:")
            by_stereotype: dict[str, list[str]] = {}
            for cls in diagram["semantic_classes"]:
                key = ", ".join(cls.get("stereotypes", [])) or "sin estereotipo"
                by_stereotype.setdefault(key, []).append(cls["name"])
            for stereotype, names in sorted(by_stereotype.items()):
                lines.append(f"- `{stereotype}`: {', '.join(names)}")
            lines.append("")
            lines.append("Relaciones Vista Lógica:")
            for rel in diagram["relationships"]:
                stereotypes = ", ".join(rel.get("stereotypes", [])) or "sin estereotipo"
                rel_name = f" `{rel['name']}`" if rel.get("name") else ""
                lines.append(
                    "- "
                    f"`{rel['from']['class_name']}` -> `{rel['to']['class_name']}`"
                    f"{rel_name}; st=`{stereotypes}`; "
                    f"agg=`{rel['from']['aggregation_kind']}/{rel['to']['aggregation_kind']}`; "
                    f"nav=`{rel['from']['navigability']}/{rel['to']['navigability']}`"
                )
            lines.append("")

    lines.extend(
        [
            "## 4. Reglas de nombres",
            "",
            "- BD usa nombres de tabla en singular o compuestos con guion bajo: `BD_Biblio`, `Miembro_Uni`, `EntradaTabla_ref`, `Linea_factura`.",
            "- Claves primarias suelen llamarse `id_*`, `NIF_*` o `num_*` según el dominio.",
            "- Claves foráneas repiten el nombre de la clave referenciada: `id_uni`, `id_bd`, `id_contrato`.",
            "- Vista Lógica usa nombres funcionales en minúscula/frase: `validar mbro`, `registrar mbro`, `mostrar listado...`.",
            "- Las clases `datos...` o `dato...` sin estereotipo representan filas/fragmentos compuestos dentro de listados.",
            "- Los `link parameter` reciben el nombre del dato transportado: `bd uni mbro`, `ref_baja`, `ref_alta Tabla`.",
            "",
            "## 5. Reglas para generar BD",
            "",
            "- Crear solo entidades persistentes reales, entidades asociativas necesarias y registros/históricos exigidos.",
            "- No crear clases para pantallas, acciones, consultas puntuales ni valores derivados.",
            "- Usar clases sin estereotipo, color azul canónico y atributos privados.",
            "- Marcar PK con fondo blanco y FK con texto rojo.",
            "- Usar asociaciones simples sin agregación.",
            "- Mantener el extremo origen con multiplicidad `Unspecified`; poner `0..*`, `1..*` o `1` en el extremo destino solo si se justifica.",
            "- No mostrar getters/setters si reducen legibilidad; las asociaciones y multiplicidades son prioritarias.",
            "",
            "## 6. Reglas para generar Vista Lógica",
            "",
            "- Usar `<<página cte>>` para páginas visibles al usuario.",
            "- Usar `<<formulario HTML>>` para datos introducidos o confirmados por el usuario.",
            "- Usar `<<página servidor>>` para validaciones, consultas, altas, bajas y registros.",
            "- Usar `<<link parameter>>` cuando una selección transporta identificadores.",
            "- Usar `<<link>>` para navegación o selección, `<<submit>>` para formularios y `<<build>>` para páginas cliente construidas por servidor.",
            "- No usar `<<forward>>` por defecto; solo si el enunciado indica delegación servidor-servidor.",
            "- Agregar formularios a su página cliente con `shared`.",
            "- Componer listados con clases `datos...` sin estereotipo usando `composite`.",
            "- Mantener relación direccional en flujos WAE cuando el export marca navegabilidad.",
            "",
            "## 7. Antipatrones",
            "",
            "- No usar PlantUML, XMI, Code Engineering o IDE round-trip como salida final.",
            "- No mezclar clases de BD con páginas WAE.",
            "- No inventar clases o relaciones sin trazabilidad al enunciado.",
            "- No persistir datos derivados salvo requisito explícito.",
            "- No contar artefactos `AssociationClass` sin nombre como clases del dominio.",
            "- No generar Mapa de Navegación ni Vista de Componentes salvo petición explícita.",
            "",
            "## 8. Prompt reutilizable para Claude/Codex",
            "",
            "Actúa como agente experto en UML IWEB/Conallen para Visual Paradigm. Dado un enunciado, analiza cada párrafo, identifica entidades persistentes reales y el proceso web solicitado. Genera exactamente dos `ClassDiagramSpec`: `BD <sistema>` y `Vista Lógica <proceso>`. En BD usa clases sin estereotipo, color `RGB(122,207,245)`, PK con fondo blanco, FK con texto rojo, asociaciones simples y multiplicidades justificadas. En Vista Lógica usa `página cte`, `formulario HTML`, `página servidor`, `link parameter`, relaciones `link`, `submit`, `build`, agregación `shared` página-formulario y composición `composite` listado-datos. Justifica clases, atributos, relaciones y multiplicidades con trazabilidad textual. No entregues PlantUML; aplica el JSON con el plugin para producir `.vpp` nativo editable.",
            "",
            "## 9. Checklist de corrección",
            "",
            "- BD contiene todas y solo las entidades persistentes necesarias.",
            "- Cada PK/FK está coloreada según el canon.",
            "- Cada FK tiene relación coherente o entidad asociativa justificada.",
            "- Multiplicidades no contradicen el enunciado.",
            "- Vista Lógica cubre el proceso pedido de inicio a fin.",
            "- Formularios, páginas servidor, páginas cliente y link parameters tienen estereotipos correctos.",
            "- No hay diagramas extra en modo examen.",
            "- El resultado final es `.vpp` editable en Visual Paradigm.",
            "",
        ]
    )
    return "\n".join(lines)


def _format_attr_for_dossier(attr: dict[str, Any]) -> str:
    role = attr.get("key_role", "none")
    if role == "none":
        return attr["name"]
    return f"{attr['name']} [{role}]"


def _normalize_diagram(diagram: dict[str, Any]) -> dict[str, Any]:
    semantic_classes = []
    association_class_artifacts = []
    for cls in diagram.get("classes", []):
        normalized = _normalize_class(cls)
        if _is_association_class_artifact(cls):
            association_class_artifacts.append(normalized)
        else:
            semantic_classes.append(normalized)
    relationships = [_normalize_relationship(rel) for rel in diagram.get("relationships", [])]
    class_stereotypes = sorted({st for cls in semantic_classes for st in cls.get("stereotypes", [])})
    relationship_stereotypes = sorted({st for rel in relationships for st in rel.get("stereotypes", [])})
    return {
        "id": diagram.get("id", ""),
        "name": diagram.get("name", ""),
        "type": diagram.get("type", ""),
        "diagram_kind": _infer_diagram_kind(diagram.get("name", "")),
        "background": _color(diagram.get("background")),
        "bounds": diagram.get("bounds", {}),
        "semantic_class_count": len(semantic_classes),
        "association_class_artifact_count": len(association_class_artifacts),
        "raw_class_entry_count": len(diagram.get("classes", [])),
        "relationship_count": len(relationships),
        "note_count": len(diagram.get("notes", [])),
        "class_stereotypes": class_stereotypes,
        "relationship_stereotypes": relationship_stereotypes,
        "semantic_classes": semantic_classes,
        "association_class_artifacts": association_class_artifacts,
        "relationships": relationships,
        "notes": diagram.get("notes", []),
    }


def _normalize_class(cls: dict[str, Any]) -> dict[str, Any]:
    attributes = [_normalize_attribute(attr) for attr in cls.get("attributes", [])]
    shape = cls.get("shape") or {}
    return {
        "id": cls.get("id", ""),
        "model_id": cls.get("model_id", ""),
        "name": cls.get("name") or cls.get("model_name", ""),
        "model_type": cls.get("model_type", ""),
        "shape_type": cls.get("shape_type", ""),
        "stereotypes": cls.get("stereotypes", []),
        "bounds": cls.get("bounds", {}),
        "fill_color": _color(shape.get("fill_color") or cls.get("background")),
        "foreground": _color(cls.get("foreground")),
        "show_operation_type": shape.get("show_operation_type", ""),
        "show_operation_signature": shape.get("show_operation_signature", ""),
        "attributes": attributes,
        "operations": [
            {
                "id": op.get("id", ""),
                "name": op.get("name", ""),
                "visibility": op.get("visibility", ""),
                "type": op.get("type", ""),
            }
            for op in cls.get("operations", [])
        ],
    }


def _normalize_attribute(attr: dict[str, Any]) -> dict[str, Any]:
    background = _color(attr.get("background"))
    foreground = _color(attr.get("foreground"))
    is_pk = background[:3] == PK_BACKGROUND[:3]
    is_fk = foreground[:3] == FK_FOREGROUND[:3]
    if is_pk and is_fk:
        key_role = "primary_foreign"
    elif is_pk:
        key_role = "primary"
    elif is_fk:
        key_role = "foreign"
    else:
        key_role = "none"
    return {
        "id": attr.get("id", ""),
        "name": attr.get("name", ""),
        "visibility": attr.get("visibility", ""),
        "type": attr.get("type", ""),
        "background": background,
        "foreground": foreground,
        "key_role": key_role,
    }


def _normalize_relationship(rel: dict[str, Any]) -> dict[str, Any]:
    from_end = rel.get("from_end", {})
    to_end = rel.get("to_end", {})
    return {
        "id": rel.get("id", ""),
        "name": rel.get("name", ""),
        "type": rel.get("type", ""),
        "stereotypes": rel.get("stereotypes", []),
        "from": _endpoint(from_end),
        "to": _endpoint(to_end),
        "shape": rel.get("shape", {}),
    }


def _endpoint(end: dict[str, Any]) -> dict[str, Any]:
    model = end.get("type", {})
    return {
        "id": end.get("id", ""),
        "class_id": model.get("id", ""),
        "class_name": model.get("name", ""),
        "multiplicity": _normalize_multiplicity(end.get("multiplicity", "")),
        "navigability": _normalize_navigability(end.get("navigability", "")),
        "aggregation_kind": _normalize_aggregation(end.get("aggregation_kind", "")),
    }


def _style_summary(diagrams: list[dict[str, Any]]) -> dict[str, Any]:
    fills = []
    pk_backgrounds = []
    fk_foregrounds = []
    class_stereotypes = Counter()
    relationship_stereotypes = Counter()
    aggregations = Counter()
    navigabilities = Counter()
    for diagram in diagrams:
        for cls in diagram["semantic_classes"]:
            if cls.get("fill_color"):
                fills.append(tuple(cls["fill_color"]))
            for stereotype in cls.get("stereotypes", []):
                class_stereotypes[stereotype] += 1
            for attr in cls.get("attributes", []):
                if attr["key_role"] in {"primary", "primary_foreign"} and attr["background"]:
                    pk_backgrounds.append(tuple(attr["background"]))
                if attr["key_role"] in {"foreign", "primary_foreign"} and attr["foreground"]:
                    fk_foregrounds.append(tuple(attr["foreground"]))
        for rel in diagram["relationships"]:
            for stereotype in rel.get("stereotypes", []):
                relationship_stereotypes[stereotype] += 1
            aggregations[rel["from"]["aggregation_kind"]] += 1
            aggregations[rel["to"]["aggregation_kind"]] += 1
            navigabilities[rel["from"]["navigability"]] += 1
            navigabilities[rel["to"]["navigability"]] += 1
    return {
        "class_fill_color": _most_common(fills) or CANON_CLASS_FILL,
        "primary_key_background": _most_common(pk_backgrounds) or PK_BACKGROUND,
        "foreign_key_foreground": _most_common(fk_foregrounds) or FK_FOREGROUND,
        "class_stereotype_counts": dict(class_stereotypes),
        "relationship_stereotype_counts": dict(relationship_stereotypes),
        "aggregation_counts": dict(aggregations),
        "navigability_counts": dict(navigabilities),
    }


def _teacher_rules() -> dict[str, Any]:
    return {
        "default_exam_diagrams": ["database", "logical_wae"],
        "database": {
            "class_stereotypes": [],
            "relationship_stereotypes": [],
            "relationship_aggregation": "none",
            "source_multiplicity": "Unspecified",
            "target_multiplicities": ["0..*", "1..*", "1"],
            "show_operations": False,
        },
        "logical_wae": {
            "class_stereotypes": ["página cte", "formulario HTML", "página servidor", "link parameter"],
            "relationship_stereotypes": ["link", "submit", "build"],
            "form_aggregation": "shared",
            "listing_data_aggregation": "composite",
            "default_forward": False,
        },
    }


def _warnings(diagrams: list[dict[str, Any]]) -> list[str]:
    warnings = []
    for diagram in diagrams:
        if diagram["association_class_artifact_count"]:
            warnings.append(
                f"{diagram['name']}: {diagram['association_class_artifact_count']} AssociationClass sin nombre se tratan como artefactos Visual Paradigm."
            )
    return warnings


def _is_association_class_artifact(cls: dict[str, Any]) -> bool:
    return cls.get("model_type") == "AssociationClass" or cls.get("shape_type") == "AssociationClass" or not (cls.get("name") or cls.get("model_name"))


def _infer_diagram_kind(name: str) -> str:
    normalized = name.lower()
    if "lógico" in normalized or "logico" in normalized:
        return "logical_wae"
    if normalized.startswith("bd ") or " bd " in f" {normalized} ":
        return "database"
    return "analysis"


def _normalize_multiplicity(value: Any) -> str:
    text = str(value or "")
    return text or "Unspecified"


def _normalize_navigability(value: Any) -> str:
    text = str(value or "").lower()
    if text in {"1", "navigable"} or "navigable" in text and "non" not in text:
        return "navigable"
    if text in {"2", "non_navigable", "non-navigable"} or "non" in text:
        return "non_navigable"
    return "unspecified"


def _normalize_aggregation(value: Any) -> str:
    text = str(value or "").lower()
    if text in {"shared", "aggregation", "66"} or "shared" in text:
        return "shared"
    if text in {"composite", "composited", "67"} or "composite" in text or "composited" in text:
        return "composite"
    return "none"


def _color(value: Any) -> list[int]:
    if not isinstance(value, list):
        return []
    return [int(part) for part in value]


def _most_common(values: list[tuple[int, ...]]) -> list[int]:
    if not values:
        return []
    return list(Counter(values).most_common(1)[0][0])


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))

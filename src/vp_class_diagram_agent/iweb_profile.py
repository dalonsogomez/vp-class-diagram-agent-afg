from __future__ import annotations

from pathlib import Path
from typing import Any

from .pdf import extract_document
from .puml_analyzer import analyze_puml
from .vpp_analyzer import analyze_vpp


LEGACY_IWEB_PROFILE_ID = "iweb_conallen_profesora"
IWEB_PROFILE_ID = "iweb_conallen_profesora_v2"


def base_iweb_profile() -> dict[str, Any]:
    return {
        "id": IWEB_PROFILE_ID,
        "name": "IWEB/Conallen - estilo profesora",
        "language": "es",
        "layout": "manual",
        "requires_multiplicity": False,
        "default_attribute_visibility": "-",
        "default_operation_visibility": "+",
        "scope": "Class Diagrams de IWEB con extensiones WAE/Conallen.",
        "visual_style": {
            "class_fill_color": [122, 207, 245, 255],
            "primary_key_background": [255, 255, 255, 255],
            "foreign_key_foreground": [255, 0, 0, 255],
            "database_show_operations": False,
            "logical_show_operations": False,
        },
        "diagram_kinds": {
            "database": {
                "purpose": "Modelo persistente/tablas.",
                "class_style": "Clases tipo tabla, atributos sin tipos cuando el ejemplo no los explicita, color azul canon, PK con fondo blanco y FK con texto rojo.",
                "documentation": "Documentar claves primarias/externas con @ y colorear atributos PK/FK en el diagrama.",
                "relationship_style": "Asociaciones entre tablas con multiplicidades cuando se pueda justificar.",
            },
            "navigation": {
                "purpose": "Mapa de navegacion de pantallas y formularios.",
                "class_stereotypes": ["pantalla", "formulario"],
                "relationship_style": "Asociaciones dirigidas por guardas del flujo: [usuario existe], [uni incorrecta], [añadir RefTablaMbro].",
            },
            "logical_wae": {
                "purpose": "Vista logica Web Application Extension.",
                # PATCH #5 (2026-04-29): el canonico AFG (project.xml de
                # Gestion_BDBIblio (2).vpp) NO usa "página cliente" ni
                # "forward"; los unicos estereotipos observados son:
                #   clases: página cte / formulario HTML / página servidor / link parameter
                #   relaciones: link / submit / build
                # Quitamos "página cliente" y "forward" del vocabulario para
                # que el generador no pueda emitirlos. (`include` lo dejamos:
                # el canonico no lo usa pero sigue siendo legitimo en otras
                # vistas componentes de la profesora.)
                "class_stereotypes": [
                    "página cte",
                    "formulario HTML",
                    "página servidor",
                    "hoja estilo",
                    "link parameter",
                ],
                "relationship_stereotypes": ["build", "submit", "include", "link"],
            },
            "component_wae": {
                "purpose": "Vista de componentes/archivos que implementan la vista logica.",
                "class_stereotypes": ["página estática", "página dinámica", "hoja estilo"],
                "relationship_stereotypes": ["build", "submit", "include", "link"],
            },
            "analysis": {
                "purpose": "Vista de analisis si el enunciado requiere boundary/control/entity.",
                "class_stereotypes": ["boundary", "control", "entity"],
            },
        },
        "rules": {
            "database": [
                "Usar nombres de tablas en singular o compuestos con guion bajo, siguiendo el ejemplo: BD_Biblio, Miembro_Uni, EntradaTabla_ref.",
                "Incluir atributos de clave y datos visibles en el enunciado.",
                "No crear entidades persistentes para pantallas, acciones o datos derivados.",
                "Añadir getters/setters al modelo solo si pueden quedar ocultos visualmente; si no, priorizar clases, atributos, relaciones y multiplicidades.",
                "Marcar key_role=primary/foreign/primary_foreign para que el plugin aplique fondo blanco y texto rojo segun corresponda.",
                "En BD/ER de examen, las asociaciones deben mostrarse limpias: sin nombres, roles, estereotipos, navegabilidad ni agregacion; solo linea y multiplicidades.",
            ],
            "navigation": [
                "Representar pantallas y formularios como clases estereotipadas.",
                "Los formularios llevan solo atributos dinamicos introducidos o mostrados al usuario.",
                "Mantener guardas textuales en las relaciones cuando hay decisiones del flujo.",
            ],
            "logical_wae": [
                # PATCH #5 (2026-04-29): "pagina cliente" → "pagina cte"
                # (el canonico AFG no menciona "cliente").
                "Separar pagina cte, formulario HTML y pagina servidor.",
                "Usar submit desde formulario hacia pagina servidor.",
                "Usar build desde pagina servidor hacia pagina cte generada.",
                "No crear link parameter por defecto; usarlo solo si un link real necesita transportar un identificador imprescindible.",
                "No conectar link parameter ni links de navegacion directamente a formulario HTML; construir primero una pagina cte y agregar el formulario.",
                "Usar navegabilidad y aggregation kind cuando el patron del .vpp resuelto lo justifica.",
            ],
            "component_wae": [
                "Duplicar la equivalencia logica con archivos .html/.php/.css.",
                "Marcar .html/.css como paginas estaticas u hoja estilo y .php como pagina dinamica.",
            ],
        },
        "do_not_rules": [
            "No usar PlantUML/XMI como ruta final; solo como evidencia de estilo o vista previa.",
            "No usar Code Engineering/round-trip como via principal cuando el punto de partida es un enunciado.",
            "No inventar entidades, operaciones ni multiplicidades sin trazabilidad al enunciado o a ejemplos resueltos.",
            "No persistir datos derivados salvo que el enunciado lo pida expresamente.",
            "No generar vistas no pedidas por el enunciado salvo que el usuario lo solicite.",
            "No tocar proyectos .vpp originales; importar sobre copias o proyectos destino indicados.",
            "No mezclar clases de BD con pantallas WAE en el mismo diagrama.",
            "No anadir relaciones por simetria si no hay FK, contencion o flujo web claro.",
        ],
        "visual_paradigm_recommendation": {
            "primary_method": "MCP local + plugin Java Visual Paradigm Open API",
            "secondary_evidence": "PlantUML/PDF/VPP solo como corpus de estilo y validacion.",
            "rejected_primary_methods": [
                "Code Engineering",
                "Round-trip Java/C++/C#",
                "IDE integration",
                "PlantUML/XMI como salida final",
            ],
            "rationale": "Los enunciados requieren derivar modelos desde requisitos y estilo docente, no sincronizar codigo fuente existente.",
        },
        "observed": {
            "stereotypes": [],
            "class_diagrams": [],
            "source_projects": [],
            "source_documents": [],
            "source_pumls": [],
        },
    }


def build_iweb_profile(
    reference_vpps: list[str] | None = None,
    reference_pdfs: list[str] | None = None,
    reference_pumls: list[str] | None = None,
) -> dict[str, Any]:
    profile = base_iweb_profile()
    stereotypes: set[str] = set()

    for raw_path in reference_vpps or []:
        analysis = analyze_vpp(raw_path)
        profile["observed"]["source_projects"].append(_compact_vpp_analysis(analysis))
        stereotypes.update(analysis.get("stereotypes", []))
        for diagram in analysis.get("class_diagrams", []):
            profile["observed"]["class_diagrams"].append(
                {
                    "name": diagram["name"],
                    "diagram_kind": diagram["diagram_kind"],
                    "classes": [
                        {
                            "name": cls["name"],
                            "raw_name": cls.get("raw_name", cls["name"]),
                            "stereotypes": cls.get("stereotypes", []),
                            "attributes": cls.get("attributes", []),
                            "attribute_details": cls.get("attribute_details", []),
                            "operations": cls.get("operations", []),
                            "shape": cls.get("shape", {}),
                        }
                        for cls in diagram.get("classes", [])
                    ],
                    "relationships": [
                        {
                            "type": rel["type"],
                            "name": rel.get("name", ""),
                            "from": rel.get("from", ""),
                            "to": rel.get("to", ""),
                            "stereotypes": rel.get("stereotypes", []),
                            "from_multiplicity": rel.get("from_multiplicity", ""),
                            "to_multiplicity": rel.get("to_multiplicity", ""),
                            "from_navigability": rel.get("from_navigability", ""),
                            "to_navigability": rel.get("to_navigability", ""),
                            "from_aggregation_kind": rel.get("from_aggregation_kind", ""),
                            "to_aggregation_kind": rel.get("to_aggregation_kind", ""),
                        }
                        for rel in diagram.get("relationships", [])
                    ],
                }
            )

    for raw_path in reference_pdfs or []:
        profile["observed"]["source_documents"].append(_summarize_pdf_reference(raw_path))

    for raw_path in reference_pumls or []:
        analysis = analyze_puml(raw_path)
        profile["observed"]["source_pumls"].append(
            {
                "path": analysis["path"],
                "diagram_kind": analysis["diagram_kind"],
                "class_count": len(analysis.get("classes", [])),
                "relationship_count": len(analysis.get("relationships", [])),
                "stereotypes": analysis.get("stereotypes", []),
                "classes": [
                    {
                        "name": cls["name"],
                        "stereotypes": cls.get("stereotypes", []),
                        "attributes": cls.get("attributes", []),
                        "operations": cls.get("operations", []),
                    }
                    for cls in analysis.get("classes", [])
                ],
            }
        )
        stereotypes.update(analysis.get("stereotypes", []))

    profile["observed"]["stereotypes"] = sorted(stereotypes)
    profile["notes"] = _profile_notes(profile)
    return profile


def _compact_vpp_analysis(analysis: dict[str, Any]) -> dict[str, Any]:
    return {
        "path": analysis["path"],
        "diagram_count": len(analysis.get("diagrams", [])),
        "class_diagram_count": len(analysis.get("class_diagrams", [])),
        "class_diagrams": [
            {
                "name": diagram["name"],
                "diagram_kind": diagram["diagram_kind"],
                "class_count": len(diagram.get("classes", [])),
                "relationship_count": len(diagram.get("relationships", [])),
                "stereotypes": diagram.get("stereotypes", []),
            }
            for diagram in analysis.get("class_diagrams", [])
        ],
        "stereotypes": analysis.get("stereotypes", []),
        "warnings": analysis.get("warnings", []),
    }


def _known_terms(text: str) -> list[str]:
    lowered = text.lower()
    terms = [
        "conallen",
        "web application extension",
        "modelo de interfaz",
        "mapa de navegación",
        "página servidor",
        "formulario html",
        "base de datos",
        "diagrama de clases",
    ]
    return [term for term in terms if term in lowered]


def _summarize_pdf_reference(raw_path: str) -> dict[str, Any]:
    path = Path(raw_path).expanduser().resolve()
    if path.stat().st_size > 20_000_000:
        return {
            "path": str(path),
            "kind": "pdf",
            "pages": 0,
            "warnings": ["Large PDF kept as local reference metadata; full OCR/text extraction skipped by default."],
            "terms": _known_terms(path.name.replace("_", " ")),
        }
    document = extract_document(path)
    text = "\n".join(page.get("text", "") for page in document.get("pages", []))
    return {
        "path": document["path"],
        "kind": document["kind"],
        "pages": len(document.get("pages", [])),
        "warnings": document.get("warnings", []),
        "terms": _known_terms(text + " " + path.name.replace("_", " ")),
    }


def _profile_notes(profile: dict[str, Any]) -> list[str]:
    notes = [
        "Perfil especifico para IWEB/Conallen; no pretende ser un generador UML universal.",
        "Los estereotipos se toman literalmente de los .vpp resueltos cuando existen.",
    ]
    source_projects = profile["observed"].get("source_projects", [])
    if source_projects:
        names = [
            Path(item["path"]).name
            for item in source_projects
        ]
        notes.append("Proyectos de referencia analizados: " + ", ".join(names) + ".")
        notes.append("Perfil v2: prioriza BD y Vista Logica de examen, con PK/FK coloreadas y operaciones ocultas.")
    source_pumls = profile["observed"].get("source_pumls", [])
    if source_pumls:
        names = [Path(item["path"]).name for item in source_pumls]
        notes.append("PlantUML usado solo como evidencia de estilo: " + ", ".join(names) + ".")
    return notes

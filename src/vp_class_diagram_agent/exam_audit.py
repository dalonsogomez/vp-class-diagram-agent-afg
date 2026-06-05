from __future__ import annotations

from typing import Any


BIKE_EXPECTED_RELATIONSHIPS: list[dict[str, Any]] = [
    {"from": "Estacion", "to": "Bicicleta", "role": "", "justification": "Bicicleta situada en una estacion cuando no esta en prestamo.", "fk_fields": ["Bicicleta.cod_estacion"]},
    {"from": "Usuario", "to": "Prestamo", "role": "", "justification": "Cada prestamo pertenece a un usuario responsable.", "fk_fields": ["Prestamo.id_usuario"]},
    {"from": "Bicicleta", "to": "Prestamo", "role": "", "justification": "Cada prestamo registra la bicicleta utilizada.", "fk_fields": ["Prestamo.cod_bicicleta"]},
    {"from": "Estacion", "to": "Prestamo", "role": "retirada", "justification": "Cada prestamo registra la estacion de retirada.", "fk_fields": ["Prestamo.cod_estacion_retirada"]},
    {"from": "Estacion", "to": "Prestamo", "role": "entrega", "justification": "Cada prestamo registra la estacion de entrega.", "fk_fields": ["Prestamo.cod_estacion_entrega"]},
    {"from": "Prestamo", "to": "Pago", "role": "", "justification": "El pago se tramita al finalizar un prestamo.", "fk_fields": ["Pago.id_prestamo"]},
    {"from": "Tarifa", "to": "Pago", "role": "", "justification": "El pago conserva la tarifa aplicada para historico.", "fk_fields": ["Pago.id_tarifa"]},
    {"from": "Operario", "to": "Mantenimiento", "role": "", "justification": "Cada mantenimiento indica el operario que revisa la bicicleta.", "fk_fields": ["Mantenimiento.NIF_operario"]},
    {"from": "Bicicleta", "to": "Mantenimiento", "role": "", "justification": "Cada mantenimiento indica la bicicleta revisada.", "fk_fields": ["Mantenimiento.cod_bicicleta"]},
    {"from": "Usuario", "to": "Incidencia", "role": "reporta", "justification": "Una incidencia puede ser reportada por un usuario.", "fk_fields": ["Incidencia.id_usuario_reporta"]},
    {"from": "Operario", "to": "Incidencia", "role": "reporta", "justification": "Una incidencia puede ser reportada por un operario.", "fk_fields": ["Incidencia.NIF_operario_reporta"]},
    {"from": "Operario", "to": "Incidencia", "role": "asignada", "justification": "El administrador asigna un operario responsable.", "fk_fields": ["Incidencia.NIF_operario_asignado"]},
    {"from": "Bicicleta", "to": "Incidencia", "role": "afectada", "justification": "La incidencia puede afectar a una bicicleta.", "fk_fields": ["Incidencia.cod_bicicleta"]},
    {"from": "Estacion", "to": "Incidencia", "role": "afectada", "justification": "La incidencia puede afectar a una estacion.", "fk_fields": ["Incidencia.cod_estacion"]},
]

BIKE_FORBIDDEN_RELATIONSHIPS: set[frozenset[str]] = {
    frozenset(("Usuario", "Pago")),
    frozenset(("Operario", "Bicicleta")),
    frozenset(("Mantenimiento", "Incidencia")),
    frozenset(("Tarifa", "Prestamo")),
}


def audit_exam_associations(spec: dict[str, Any]) -> dict[str, Any]:
    diagram = spec.get("diagram", {})
    if diagram.get("diagram_kind") != "database":
        return {"status": "not_applicable", "warnings": [], "approved_relationships": [], "redundant_relationships": []}

    class_names = {cls.get("id"): cls.get("name", cls.get("id", "")) for cls in spec.get("classes", [])}
    relationships = spec.get("relationships", [])
    approved: list[dict[str, Any]] = []
    redundant: list[dict[str, Any]] = []
    warnings: list[str] = []
    notes: list[str] = []

    if diagram.get("name") == "BD WEB BICICLETAS":
        matched_expected: set[int] = set()
        for rel in relationships:
            from_name = class_names.get(rel.get("from"), rel.get("from", ""))
            to_name = class_names.get(rel.get("to"), rel.get("to", ""))
            rel_name = rel.get("name", "")
            unordered = frozenset((from_name, to_name))
            expected_index = next(
                (
                    index
                    for index, expected in enumerate(BIKE_EXPECTED_RELATIONSHIPS)
                    if index not in matched_expected
                    and expected["from"] == from_name
                    and expected["to"] == to_name
                ),
                None,
            )
            if expected_index is not None:
                matched_expected.add(expected_index)
                expected = BIKE_EXPECTED_RELATIONSHIPS[expected_index]
                approved.append(
                    {
                        "relationship_id": rel.get("id", ""),
                        "from": from_name,
                        "to": to_name,
                        "name": rel_name,
                        "conceptual_role": expected.get("role", ""),
                        "to_multiplicity": rel.get("to_multiplicity", ""),
                        "fk_fields": expected.get("fk_fields", []),
                        "justification": expected.get("justification", ""),
                        "redundancy_risk": "low",
                    }
                )
            elif unordered in BIKE_FORBIDDEN_RELATIONSHIPS:
                redundant.append({"from": from_name, "to": to_name, "name": rel_name, "reason": "Relacion directa redundante para el criterio de examen."})
                warnings.append(f"Relacion potencialmente redundante en BD WEB BICICLETAS: {from_name} -> {to_name}.")
            else:
                warnings.append(f"Relacion no reconocida por el auditor de examen: {from_name} -> {to_name} ({rel_name}).")

        missing = [
            f"{expected['from']}->{expected['to']} {expected.get('role', '')}".strip()
            for index, expected in enumerate(BIKE_EXPECTED_RELATIONSHIPS)
            if index not in matched_expected
        ]
        if missing:
            warnings.append("Faltan relaciones esperadas: " + ", ".join(missing))
        notes.append("Incidencia concentra varias FK, pero estan justificadas por reportante, operario asignado y elemento afectado.")
        notes.append("No se recomienda anadir Usuario-Pago, Operario-Bicicleta, Mantenimiento-Incidencia ni Tarifa-Prestamo.")

    return {
        "status": "ok" if not warnings and not redundant else "review",
        "warnings": warnings,
        "approved_relationships": approved,
        "redundant_relationships": redundant,
        "notes": notes,
    }

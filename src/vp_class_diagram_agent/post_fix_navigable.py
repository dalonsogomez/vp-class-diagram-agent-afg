"""
Post-fix para limitación CLI de Visual Paradigm: setNavigable() no persiste.

Bug raíz (verificado en VP 17.2, julio 2025):
   En modo `com.vp.cmd.Plugin` (CLI headless), el ChangeSupport interno de VP
   no enlaza con el DirtyStore del IProject, así que `setNavigable()` actualiza
   el campo en memoria pero NO marca el modelo como dirty. El serializer SQLite
   ve "nada que escribir" en `navigable=` y genera un .vpp donde las flechas
   WAE no aparecen al abrir en VP Desktop.

Workaround: este módulo edita directamente el SQLite del .vpp resultante para
   añadir `navigable=N;` (donde N corresponde a NAVIGABLE_NAVIGABLE=0 etc.)
   en el `from` end de cada Association que pertenezca a un diagrama
   logical_wae con `showNavigationArrows=1` (forzado por el plugin).

Verificado contra el `.vpp` canon de la profesora (`ref_profesora-ej_resuelto.vpp`):
el formato `navigable=1;` justo antes de `Direction=0;` en el `from` end es
idéntico al que produce VP Desktop cuando el usuario marca Role A=Navigable
manualmente.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


# Constantes IAssociationEnd (verificadas con javap sobre openapi.jar v17.2):
#   NAVIGABLE_NAVIGABLE = NAVIGABLE_NAV_NAVIGABLE = 0
#   NAVIGABLE_UNSPECIFIED = NAVIGABLE_NAV_UNSPECIFIED = 1
#   NAVIGABLE_NON_NAVIGABLE = NAVIGABLE_NAV_NON_NAVIGABLE = 2
NAVIGABLE_NAVIGABLE = 1  # canónico AFG: navigable=1 en el from end


def fix_navigable_in_vpp(vpp_path: Path) -> dict[str, Any]:
    """
    Inserta `navigable=1;` en el from end de cada Association que pertenezca
    a un diagrama logical_wae con `showNavigationArrows=1`.

    Devuelve un dict con métricas: {'modified', 'total_targets', 'reason'}.
    """
    if not vpp_path.exists():
        return {"modified": 0, "reason": "vpp_not_found"}

    con = sqlite3.connect(str(vpp_path))
    try:
        cur = con.cursor()

        # 1) Localizar diagramas que sean Vista Lógica (logical_wae)
        cur.execute(
            """
            SELECT id FROM DIAGRAM
            WHERE cast(definition as TEXT) LIKE '%logical_wae%'
               OR name LIKE '%Vista L%'
               OR name LIKE '%vista L%'
            """
        )
        wae_diagram_ids = [row[0] for row in cur.fetchall()]
        if not wae_diagram_ids:
            return {"modified": 0, "total_targets": 0, "reason": "no_wae_diagrams"}

        # 2) Obtener IDs de modelo de las asociaciones VL con showNavigationArrows=1
        placeholders = ",".join("?" * len(wae_diagram_ids))
        cur.execute(
            f"""
            SELECT model_element_id, cast(definition as TEXT)
            FROM DIAGRAM_ELEMENT
            WHERE shape_type='Association' AND diagram_id IN ({placeholders})
            """,
            wae_diagram_ids,
        )
        target_model_ids: set[str] = set()
        for model_id, definition in cur.fetchall():
            if "showNavigationArrows=1" in definition:
                target_model_ids.add(model_id)

        # 3) Insertar navigable=1; en el from end de cada modelo target
        n_modified = 0
        for model_id in target_model_ids:
            cur.execute(
                "SELECT cast(definition as TEXT) FROM MODEL_ELEMENT WHERE id=?",
                (model_id,),
            )
            row = cur.fetchone()
            if row is None:
                continue
            definition = row[0]

            # Encontrar el primer "Direction=0;" después del bloque "from={"
            idx = definition.find("Direction=0;")
            if idx == -1:
                continue
            from_idx = definition.rfind("from={", 0, idx)
            if from_idx == -1:
                continue

            # Saltar si ya tiene navigable= en el from end
            if "navigable=" in definition[from_idx:idx]:
                continue

            new_definition = definition[:idx] + f"navigable={NAVIGABLE_NAVIGABLE};\n\t\t" + definition[idx:]
            cur.execute(
                "UPDATE MODEL_ELEMENT SET definition=? WHERE id=?",
                (new_definition.encode("utf-8"), model_id),
            )
            n_modified += 1

        con.commit()
        return {
            "modified": n_modified,
            "total_targets": len(target_model_ids),
            "reason": "ok",
        }
    finally:
        con.close()

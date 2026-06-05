#!/usr/bin/env python3
"""Inspect a Visual Paradigm .vpp SQLite project without modifying it."""

from __future__ import annotations

import argparse
import json
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Any


def table_exists(con: sqlite3.Connection, table: str) -> bool:
    row = con.execute(
        "select 1 from sqlite_master where type='table' and name=?",
        (table,),
    ).fetchone()
    return row is not None


def fetch_counts(con: sqlite3.Connection) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for table in ("DIAGRAM", "MODEL_ELEMENT", "DIAGRAM_ELEMENT"):
        if table_exists(con, table):
            result[f"{table.lower()}_count"] = con.execute(f"select count(*) from {table}").fetchone()[0]

    if table_exists(con, "DIAGRAM"):
        result["diagrams"] = [
            {"id": row[0], "type": row[1], "name": row[2]}
            for row in con.execute("select ID, DIAGRAM_TYPE, NAME from DIAGRAM order by NAME")
        ]
        result["diagram_type_counts"] = dict(
            Counter(row[0] for row in con.execute("select DIAGRAM_TYPE from DIAGRAM"))
        )

    if table_exists(con, "MODEL_ELEMENT"):
        result["model_type_counts"] = dict(
            Counter(row[0] for row in con.execute("select MODEL_TYPE from MODEL_ELEMENT"))
        )
        result["classes"] = [
            row[0]
            for row in con.execute(
                "select NAME from MODEL_ELEMENT where MODEL_TYPE='Class' and NAME is not null order by NAME"
            )
        ]

    if table_exists(con, "DIAGRAM_ELEMENT"):
        result["shape_type_counts"] = dict(
            Counter(row[0] for row in con.execute("select SHAPE_TYPE from DIAGRAM_ELEMENT"))
        )
    return result


def expected_from_spec(path: Path) -> dict[str, Any]:
    spec = json.loads(path.read_text(encoding="utf-8"))
    db = spec.get("database_diagram", {})
    logical = spec.get("logical_diagram", {})
    class_names = [c["name"] for c in db.get("classes", []) + logical.get("classes", []) if isinstance(c, dict)]
    return {
        "diagram_names": [db.get("name"), logical.get("name")],
        "class_names": sorted(class_names),
        "class_count": len(class_names),
        "association_count": len(db.get("associations", [])) + len(logical.get("associations", [])),
    }


def compare(summary: dict[str, Any], expected: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    diagrams = summary.get("diagrams", [])
    class_names = set(summary.get("classes", []))

    class_diagram_count = sum(1 for d in diagrams if d.get("type") == "ClassDiagram")
    if class_diagram_count != 2:
        issues.append(f"Expected exactly 2 ClassDiagram entries, found {class_diagram_count}.")

    for name in expected.get("diagram_names", []):
        if name and not any(d.get("name") == name for d in diagrams):
            issues.append(f"Missing diagram: {name}")

    missing_classes = [name for name in expected.get("class_names", []) if name not in class_names]
    if missing_classes:
        issues.append("Missing classes: " + ", ".join(missing_classes[:30]))

    model_counts = summary.get("model_type_counts", {})
    if model_counts.get("Class", 0) < expected.get("class_count", 0):
        issues.append(
            f"Expected at least {expected['class_count']} Class model elements, found {model_counts.get('Class', 0)}."
        )
    if model_counts.get("Association", 0) < expected.get("association_count", 0):
        issues.append(
            "Expected at least "
            f"{expected['association_count']} Association model elements, found {model_counts.get('Association', 0)}."
        )
    return issues


def inspect(vpp_path: Path, expect_spec: Path | None = None) -> dict[str, Any]:
    if not vpp_path.exists():
        raise SystemExit(f"VPP file not found: {vpp_path}")

    con = sqlite3.connect(str(vpp_path))
    try:
        summary = fetch_counts(con)
    finally:
        con.close()

    result = {"vpp": str(vpp_path), "summary": summary}
    if expect_spec:
        expected = expected_from_spec(expect_spec)
        issues = compare(summary, expected)
        result["expected"] = expected
        result["issues"] = issues
        result["status"] = "ok" if not issues else "failed"
    else:
        result["status"] = "ok"
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vpp", type=Path)
    parser.add_argument("--expect-spec", type=Path, help="Normalized spec JSON for comparison.")
    parser.add_argument("--output", "-o", type=Path, help="Optional JSON output path.")
    args = parser.parse_args()

    result = inspect(args.vpp, args.expect_spec)
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    if result.get("status") == "failed":
        raise SystemExit(2)


if __name__ == "__main__":
    main()

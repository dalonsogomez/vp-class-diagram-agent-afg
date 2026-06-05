from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4


STATE_DIR = Path(".vp-class-diagram-agent")


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def ensure_state_dir() -> Path:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    (STATE_DIR / "documents").mkdir(exist_ok=True)
    (STATE_DIR / "styles").mkdir(exist_ok=True)
    (STATE_DIR / "specs").mkdir(exist_ok=True)
    (STATE_DIR / "reviews").mkdir(exist_ok=True)
    (STATE_DIR / "vpp_analyses").mkdir(exist_ok=True)
    return STATE_DIR


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


def read_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(value, fh, ensure_ascii=True, indent=2)
        fh.write("\n")


def load_index() -> dict[str, Any]:
    ensure_state_dir()
    return read_json(
        STATE_DIR / "index.json",
        {"documents": {}, "styles": {}, "specs": {}, "vpp_analyses": {}, "created_at": utc_now()},
    )


def save_index(index: dict[str, Any]) -> None:
    index["updated_at"] = utc_now()
    write_json(STATE_DIR / "index.json", index)


def resolve_artifact(kind: str, artifact_id_or_path: str) -> Path:
    candidate = Path(artifact_id_or_path)
    if candidate.exists():
        return candidate
    index = load_index()
    table = index.get(kind, {})
    item = table.get(artifact_id_or_path)
    if not item:
        raise FileNotFoundError(f"Unknown {kind} id or path: {artifact_id_or_path}")
    path = Path(item["path"])
    if not path.exists():
        raise FileNotFoundError(f"Stored {kind} path no longer exists: {path}")
    return path

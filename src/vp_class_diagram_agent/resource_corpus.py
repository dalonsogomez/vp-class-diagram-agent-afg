from __future__ import annotations

from pathlib import Path
from typing import Any

from .puml_analyzer import analyze_puml
from .vpp_analyzer import analyze_vpp


DEFAULT_RESOURCE_ROOT = Path("resources/vp-uml")


def summarize_resource_corpus(root: str | Path = DEFAULT_RESOURCE_ROOT) -> dict[str, Any]:
    base = Path(root).expanduser().resolve()
    if not base.exists():
        raise FileNotFoundError(str(base))
    files = sorted(
        path
        for path in base.rglob("*")
        if path.is_file()
        and path.name != ".DS_Store"
        and ".bak_" not in path.name
        and path.suffix.lower() in {".pdf", ".puml", ".vpp"}
    )
    puml = [analyze_puml(path) for path in files if path.suffix.lower() == ".puml"]
    vpps = [analyze_vpp(path) for path in files if path.suffix.lower() == ".vpp"]
    pdfs = [path for path in files if path.suffix.lower() == ".pdf"]
    return {
        "root": str(base),
        "file_count": len(files),
        "pdfs": [{"path": str(path), "name": path.name, "size": path.stat().st_size} for path in pdfs],
        "pumls": puml,
        "vpps": vpps,
        "detected_examples": _detected_examples(files),
        "warnings": [],
    }


def _detected_examples(files: list[Path]) -> list[str]:
    names = {path.name.lower() for path in files}
    examples: list[str] = []
    if "bd_gest_bdbiblio.puml".lower() in names or "gestion_bdbiblio (2).vpp".lower() in names:
        examples.append("biblio")
    if "altausuarios.vpp" in names:
        examples.append("altausuarios")
    if "basededatos.puml" in names and "vistal_gicareservarcita.puml" in names:
        examples.append("healthtrack")
    if "modeladowebhealthtrackfinal.vpp" in names:
        examples.append("healthtrack_final")
    if "vp_users_guide.pdf" in names:
        examples.append("vp_users_guide")
    return examples

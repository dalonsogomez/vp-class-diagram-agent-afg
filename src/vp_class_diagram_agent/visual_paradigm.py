from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path
from typing import Any


PLUGIN_ID = "ai.uml.classdiagram.importer"
DEFAULT_VP_APP = Path("/Applications/Visual Paradigm.app")
DEFAULT_TEMPLATE_VPP = Path("resources/vp-uml/templates/empty_project.vpp")


def locate_visual_paradigm(vp_app: str | None = None) -> dict[str, str]:
    app = Path(vp_app).expanduser() if vp_app else DEFAULT_VP_APP
    app = app.resolve()
    scripts = app / "Contents/Resources/app/scripts"
    plugin_sh = scripts / "Plugin.sh"
    app_bin = app / "Contents/Resources/app/bin"
    java = app / "Contents/Resources/jre.bundle/Contents/Home/bin/java"
    openapi = app / "Contents/Resources/app/lib/openapi.jar"
    return {
        "app": str(app),
        "scripts": str(scripts),
        "plugin_sh": str(plugin_sh),
        "app_bin": str(app_bin),
        "java": str(java),
        "openapi": str(openapi),
        "exists": str(java.exists()).lower(),
    }


def apply_spec(
    spec_path: str | Path,
    vpp_path: str | Path,
    mode: str = "dry_run",
    vp_app: str | None = None,
) -> dict[str, Any]:
    spec = Path(spec_path).expanduser().resolve()
    project = Path(vpp_path).expanduser().resolve()
    vp = locate_visual_paradigm(vp_app)
    command = [
        vp["java"],
        "-Xms256m",
        "-Xmx768m",
        "-Djava.awt.headless=false",
        "-cp",
        ".:../lib/*:../ormlib/*",
        "com.vp.cmd.Plugin",
        "-project",
        str(project),
        "-pluginid",
        PLUGIN_ID,
        "-pluginargs",
        str(spec),
    ]
    result: dict[str, Any] = {"command": command, "mode": mode, "visual_paradigm": vp}
    if mode != "execute":
        result["status"] = "dry_run"
        return result
    if not Path(vp["java"]).exists():
        raise FileNotFoundError(f"Bundled Java not found: {vp['java']}")
    if not spec.exists():
        raise FileNotFoundError(f"Spec not found: {spec}")
    if not project.exists():
        raise FileNotFoundError(f"Project not found: {project}")
    proc = subprocess.run(
        command,
        cwd=vp["app_bin"],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=180,
    )
    result.update(
        {
            "status": "ok" if proc.returncode == 0 else "failed",
            "returncode": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
        }
    )
    return result


def create_solution_project(
    spec_paths: list[str | Path],
    output_vpp: str | Path,
    *,
    template_vpp: str | Path = DEFAULT_TEMPLATE_VPP,
    mode: str = "dry_run",
    vp_app: str | None = None,
    overwrite: bool = False,
    import_delay_seconds: float = 8.0,
) -> dict[str, Any]:
    specs = [Path(path).expanduser().resolve() for path in spec_paths]
    if not specs:
        raise ValueError("At least one spec path is required.")
    template = Path(template_vpp).expanduser().resolve()
    output = Path(output_vpp).expanduser().resolve()
    if not template.exists():
        raise FileNotFoundError(f"Template .vpp not found: {template}")
    missing_specs = [str(path) for path in specs if not path.exists()]
    if missing_specs:
        raise FileNotFoundError("Spec files not found: " + ", ".join(missing_specs))

    result: dict[str, Any] = {
        "mode": mode,
        "template_vpp": str(template),
        "output_vpp": str(output),
        "specs": [str(path) for path in specs],
    }
    if mode != "execute":
        result["status"] = "dry_run"
        result["commands"] = [
            apply_spec(spec, output, mode="dry_run", vp_app=vp_app)["command"]
            for spec in specs
        ]
        return result

    if output.exists() and not overwrite:
        raise FileExistsError(f"Output .vpp already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(template, output)

    applications = []
    for index, spec in enumerate(specs):
        applications.append(apply_spec(spec, output, mode="execute", vp_app=vp_app))
        if index < len(specs) - 1 and import_delay_seconds > 0:
            time.sleep(import_delay_seconds)
    result["applications"] = applications
    result["status"] = "ok" if all(item.get("status") == "ok" for item in applications) else "failed"

    # Post-fix VP CLI bug: setNavigable() no persiste en headless.
    # Editamos directamente el SQLite del .vpp para añadir navigable=1 en el
    # from end de cada Association VL con showNavigationArrows=1.
    # Verificado contra ref_profesora-ej_resuelto.vpp como ground truth.
    if result["status"] == "ok":
        try:
            from .post_fix_navigable import fix_navigable_in_vpp
            result["post_fix_navigable"] = fix_navigable_in_vpp(output)
        except Exception as exc:
            result["post_fix_navigable"] = {"modified": 0, "reason": f"error: {exc}"}

    return result

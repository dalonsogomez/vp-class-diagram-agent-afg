#!/usr/bin/env python3
"""Build a Visual Paradigm .vpp from a completed professor-style spec."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from generate_vp_xml import generate_project  # noqa: E402


DEFAULT_VP_APP = Path("/Applications/Visual Paradigm.app")


def candidate_apps(vp_app: Path) -> list[Path]:
    apps = [vp_app]
    if not vp_app.exists() and vp_app == DEFAULT_VP_APP:
        apps.extend(sorted(Path("/Applications").glob("Visual Paradigm*.app")))
    return apps


def locate_vp_scripts(vp_app: Path) -> Path:
    checked: list[str] = []
    for app in candidate_apps(vp_app):
        candidates = [
            app / "Contents/Resources/app/scripts",
            app / "Contents/Resources/app/bin",
        ]
        for candidate in candidates:
            checked.append(str(candidate))
            if (candidate / "ImportXML.sh").exists() and (candidate / "ExportDiagramImage.sh").exists():
                return candidate
    raise SystemExit("Could not find Visual Paradigm CLI scripts. Checked:\n" + "\n".join(checked))


def run_vp_script(script_dir: Path, script_name: str, args: list[str], log_path: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env.setdefault("HEADLESS", "true")
    command = ["sh", script_name, *args]
    result = subprocess.run(
        command,
        cwd=str(script_dir),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write("$ " + " ".join(command) + "\n")
        handle.write(result.stdout)
        handle.write("\n")
    return result


def write_setup_failure(log: str) -> str:
    lower = log.lower()
    if "unable to locate a java runtime" in lower or "java runtime" in lower:
        return (
            "Visual Paradigm CLI could not find Java. Install/configure Java or Visual Paradigm's "
            "bundled runtime, then rerun build_vpp.py. XML and normalized spec were generated."
        )
    if "license" in lower:
        return "Visual Paradigm reported a license/startup problem. Open VP once manually, then rerun the build."
    return "Visual Paradigm CLI failed. See vp-cli.log for the exact output."


def build(args: argparse.Namespace) -> dict[str, object]:
    out_dir: Path = args.out_dir
    xml_dir = out_dir / "xml"
    images_dir = out_dir / "images"
    out_dir.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)

    generated = generate_project(args.spec, xml_dir)
    project_name = args.project_name or json.loads(generated["normalized_spec"].read_text(encoding="utf-8"))["project_name"]
    vpp_path = out_dir / f"{project_name}.vpp"
    log_path = out_dir / "vp-cli.log"
    if log_path.exists():
        log_path.unlink()

    if args.skip_import:
        return {
            "status": "xml-only",
            "reason": "skip_import was requested",
            "xml": str(generated["xml"]),
            "normalized_spec": str(generated["normalized_spec"]),
        }

    script_dir = locate_vp_scripts(args.vp_app)

    import_result = run_vp_script(
        script_dir,
        "ImportXML.sh",
        ["-project", str(vpp_path), "-file", str(generated["xml"])],
        log_path,
    )
    if import_result.returncode != 0:
        reason = write_setup_failure(import_result.stdout)
        (out_dir / "build_error.txt").write_text(reason + "\n", encoding="utf-8")
        return {
            "status": "failed",
            "stage": "ImportXML",
            "reason": reason,
            "xml": str(generated["xml"]),
            "normalized_spec": str(generated["normalized_spec"]),
            "log": str(log_path),
        }

    export_result = run_vp_script(
        script_dir,
        "ExportDiagramImage.sh",
        ["-project", str(vpp_path), "-out", str(images_dir), "-diagram", "*", "-type", "png"],
        log_path,
    )
    if export_result.returncode != 0:
        reason = write_setup_failure(export_result.stdout)
        (out_dir / "build_error.txt").write_text(reason + "\n", encoding="utf-8")
        return {
            "status": "failed",
            "stage": "ExportDiagramImage",
            "reason": reason,
            "vpp": str(vpp_path),
            "log": str(log_path),
        }

    validation = {
        "status": "ok",
        "vpp": str(vpp_path),
        "xml": str(generated["xml"]),
        "normalized_spec": str(generated["normalized_spec"]),
        "images_dir": str(images_dir),
        "log": str(log_path),
    }
    (out_dir / "validation.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return validation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path, help="Completed JSON spec.")
    parser.add_argument("--out-dir", required=True, type=Path, help="Build output directory.")
    parser.add_argument("--project-name", help="Override .vpp file basename.")
    parser.add_argument("--vp-app", type=Path, default=DEFAULT_VP_APP, help="Visual Paradigm.app path.")
    parser.add_argument("--skip-import", action="store_true", help="Only generate XML/spec, do not call VP CLI.")
    args = parser.parse_args()

    result = build(args)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result.get("status") == "failed":
        raise SystemExit(2)


if __name__ == "__main__":
    main()

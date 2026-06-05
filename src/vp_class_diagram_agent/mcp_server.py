from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Callable

from .claude_prompt import export_claude_iweb_prompt
from .exam_audit import audit_exam_associations
from .generator import generate_from_statement
from .iweb_generator import generate_iweb_class_diagrams as generate_iweb_specs
from .iweb_profile import IWEB_PROFILE_ID, build_iweb_profile
from .pdf import extract_document
from .plugin_export import ingest_plugin_export
from .storage import (
    STATE_DIR,
    ensure_state_dir,
    load_index,
    new_id,
    resolve_artifact,
    save_index,
    utc_now,
    write_json,
)
from .style import extract_teacher_style
from .validator import validate_spec
from .visual_paradigm import DEFAULT_TEMPLATE_VPP, apply_spec, create_solution_project
from .vp_exporter import (
    build_iweb_profile_from_exports as build_profile_from_exports,
    export_visual_paradigm_diagrams as export_vp_diagrams,
)
from .vpp_analyzer import analyze_vpp


SERVER_NAME = "vp-class-diagram-agent"
SERVER_VERSION = "0.1.0"


def main() -> None:
    ensure_state_dir()
    server = McpServer()
    server.run()


class McpServer:
    def __init__(self) -> None:
        self.tools: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
            "ingest_reference_corpus": self.ingest_reference_corpus,
            "extract_teacher_style": self.extract_teacher_style_tool,
            "generate_class_diagram": self.generate_class_diagram,
            "analyze_visual_paradigm_project": self.analyze_visual_paradigm_project,
            "export_visual_paradigm_diagrams": self.export_visual_paradigm_diagrams,
            "ingest_visual_paradigm_plugin_export": self.ingest_visual_paradigm_plugin_export,
            "build_iweb_teacher_profile": self.build_iweb_teacher_profile,
            "build_iweb_profile_from_exports": self.build_iweb_profile_from_exports,
            "generate_iweb_class_diagrams": self.generate_iweb_class_diagrams,
            "generate_iweb_exam_solution_vpp": self.generate_iweb_exam_solution_vpp,
            "export_claude_iweb_prompt": self.export_claude_iweb_prompt_tool,
            "validate_class_diagram": self.validate_class_diagram,
            "apply_to_visual_paradigm": self.apply_to_visual_paradigm,
            "create_visual_paradigm_solution_vpp": self.create_visual_paradigm_solution_vpp,
            "export_review_bundle": self.export_review_bundle,
        }

    def run(self) -> None:
        for line in sys.stdin:
            if not line.strip():
                continue
            try:
                request = json.loads(line)
                response = self.handle(request)
            except Exception as exc:
                response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32603, "message": str(exc)},
                }
            if response is not None:
                sys.stdout.write(json.dumps(response, ensure_ascii=True) + "\n")
                sys.stdout.flush()

    def handle(self, request: dict[str, Any]) -> dict[str, Any] | None:
        method = request.get("method")
        request_id = request.get("id")
        if method == "initialize":
            return self.result(
                request_id,
                {
                    "protocolVersion": request.get("params", {}).get("protocolVersion", "2025-06-18"),
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                },
            )
        if method == "notifications/initialized":
            return None
        if method == "tools/list":
            return self.result(request_id, {"tools": tool_definitions()})
        if method == "tools/call":
            params = request.get("params", {})
            name = params.get("name")
            args = params.get("arguments", {})
            if name not in self.tools:
                return self.error(request_id, -32602, f"Unknown tool: {name}")
            try:
                payload = self.tools[name](args or {})
                return self.result(request_id, _tool_result(payload))
            except Exception as exc:
                return self.error(request_id, -32603, str(exc))
        return self.error(request_id, -32601, f"Unsupported method: {method}")

    @staticmethod
    def result(request_id: Any, result: dict[str, Any]) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": request_id, "result": result}

    @staticmethod
    def error(request_id: Any, code: int, message: str) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}

    def ingest_reference_corpus(self, args: dict[str, Any]) -> dict[str, Any]:
        paths = args.get("paths") or []
        if not isinstance(paths, list) or not paths:
            raise ValueError("paths must be a non-empty array.")
        ensure_state_dir()
        index = load_index()
        ingested = []
        for raw in paths:
            for path in _expand_path(raw):
                doc = extract_document(path)
                doc_id = new_id("doc")
                doc["id"] = doc_id
                doc["created_at"] = utc_now()
                out = STATE_DIR / "documents" / f"{doc_id}.json"
                write_json(out, doc)
                index["documents"][doc_id] = {
                    "path": str(out),
                    "source_path": doc["path"],
                    "kind": doc["kind"],
                    "warnings": doc.get("warnings", []),
                }
                ingested.append(index["documents"][doc_id] | {"id": doc_id})
        save_index(index)
        return {"ingested": ingested}

    def extract_teacher_style_tool(self, args: dict[str, Any]) -> dict[str, Any]:
        reference_ids = args.get("reference_ids") or []
        if not reference_ids:
            raise ValueError("reference_ids must be provided.")
        docs = []
        for ref in reference_ids:
            docs.append(_read_json(resolve_artifact("documents", ref)))
        style = extract_teacher_style(docs)
        style_id = new_id("style")
        style["id"] = style_id
        style["created_at"] = utc_now()
        out = STATE_DIR / "styles" / f"{style_id}.json"
        write_json(out, style)
        index = load_index()
        index["styles"][style_id] = {"path": str(out), "name": style["name"]}
        save_index(index)
        return {"style_profile_id": style_id, "style": style}

    def analyze_visual_paradigm_project(self, args: dict[str, Any]) -> dict[str, Any]:
        vpp_path = args.get("vpp_path")
        if not vpp_path:
            raise ValueError("vpp_path is required.")
        analysis = analyze_vpp(vpp_path)
        analysis_id = new_id("vpp")
        out = STATE_DIR / "vpp_analyses" / f"{analysis_id}.json"
        write_json(out, analysis)
        index = load_index()
        index.setdefault("vpp_analyses", {})[analysis_id] = {
            "path": str(out),
            "source_path": analysis["path"],
            "class_diagram_count": len(analysis.get("class_diagrams", [])),
        }
        save_index(index)
        return {"analysis_id": analysis_id, "path": str(out), "analysis": analysis}

    def export_visual_paradigm_diagrams(self, args: dict[str, Any]) -> dict[str, Any]:
        vpp_path = args.get("vpp_path")
        if not vpp_path:
            raise ValueError("vpp_path is required.")
        export_id = new_id("vp_export")
        output_json = args.get("output_json")
        if not output_json:
            output_json = str(STATE_DIR / "exports" / f"{export_id}.json")
        export = export_vp_diagrams(
            vpp_path,
            output_json=output_json,
            diagram_names=args.get("diagram_names") or None,
            include_raw_definitions=bool(args.get("include_raw_definitions", True)),
            include_importable_specs=bool(args.get("include_importable_specs", True)),
            project_xml=args.get("project_xml"),
            xmi_path=args.get("xmi_path"),
            excel_path=args.get("excel_path"),
            data_zip=args.get("data_zip"),
        )
        index = load_index()
        index.setdefault("exports", {})[export_id] = {
            "path": export.get("output_json", str(output_json)),
            "source_path": export["project"]["path"],
            "diagram_count": len(export.get("diagrams", [])),
        }
        save_index(index)
        return {"export_id": export_id, "path": export.get("output_json", str(output_json)), "export": export}

    def ingest_visual_paradigm_plugin_export(self, args: dict[str, Any]) -> dict[str, Any]:
        export_json = args.get("export_json")
        if not export_json:
            raise ValueError("export_json is required.")
        profile_id = args.get("profile_id") or IWEB_PROFILE_ID
        copy_path = args.get("controlled_copy") or str(STATE_DIR / "plugin_exports" / "visual-paradigm-plugin-export.json")
        normalized_path = args.get("normalized_json") or str(STATE_DIR / "plugin_exports" / "visual-paradigm-plugin-export.normalized.json")
        dossier_path = args.get("dossier_markdown") or "docs/iweb_conallen_profesora_style_from_plugin_export.md"
        result = ingest_plugin_export(
            export_json,
            controlled_copy=copy_path,
            normalized_json=normalized_path,
            dossier_markdown=dossier_path,
            profile_id=profile_id,
        )
        style_path = STATE_DIR / "styles" / f"{profile_id}.json"
        write_json(style_path, result["profile"])
        index = load_index()
        index.setdefault("plugin_exports", {})[new_id("plugin_export")] = {
            "source_path": result["source_path"],
            "controlled_copy": result["controlled_copy"],
            "normalized_path": result["normalized_path"],
            "dossier_path": result["dossier_path"],
        }
        index["styles"][profile_id] = {"path": str(style_path), "name": result["profile"]["name"]}
        save_index(index)
        return {
            "style_profile_id": profile_id,
            "style_path": str(style_path),
            "controlled_copy": result["controlled_copy"],
            "normalized_path": result["normalized_path"],
            "dossier_path": result["dossier_path"],
            "normalized": result["normalized"],
            "profile": result["profile"],
        }

    def build_iweb_teacher_profile(self, args: dict[str, Any]) -> dict[str, Any]:
        reference_vpps = args.get("reference_vpps") or []
        reference_pdfs = args.get("reference_pdfs") or []
        reference_pumls = args.get("reference_pumls") or []
        if not reference_vpps and not reference_pdfs and not reference_pumls:
            raise ValueError("reference_vpps, reference_pdfs or reference_pumls must be provided.")
        style = build_iweb_profile(
            reference_vpps=reference_vpps,
            reference_pdfs=reference_pdfs,
            reference_pumls=reference_pumls,
        )
        out = STATE_DIR / "styles" / f"{IWEB_PROFILE_ID}.json"
        write_json(out, style)
        index = load_index()
        index["styles"][IWEB_PROFILE_ID] = {"path": str(out), "name": style["name"]}
        save_index(index)
        return {"style_profile_id": IWEB_PROFILE_ID, "path": str(out), "style": style}

    def build_iweb_profile_from_exports(self, args: dict[str, Any]) -> dict[str, Any]:
        export_refs = args.get("export_ids") or args.get("export_paths") or []
        if not export_refs:
            raise ValueError("export_ids or export_paths must be provided.")
        exports = [_read_json(resolve_artifact("exports", ref)) for ref in export_refs]
        style = build_profile_from_exports(exports)
        out = STATE_DIR / "styles" / f"{IWEB_PROFILE_ID}.json"
        write_json(out, style)
        index = load_index()
        index["styles"][IWEB_PROFILE_ID] = {"path": str(out), "name": style["name"]}
        save_index(index)
        return {"style_profile_id": IWEB_PROFILE_ID, "path": str(out), "style": style}

    def generate_class_diagram(self, args: dict[str, Any]) -> dict[str, Any]:
        statement_pdf = args.get("statement_pdf")
        if not statement_pdf:
            raise ValueError("statement_pdf is required.")
        style = {}
        if args.get("style_profile_id"):
            style = _read_json(resolve_artifact("styles", args["style_profile_id"]))
        spec = generate_from_statement(statement_pdf, style)
        out = STATE_DIR / "specs" / f"{spec['id']}.json"
        write_json(out, spec)
        index = load_index()
        index["specs"][spec["id"]] = {"path": str(out), "name": spec["diagram"]["name"]}
        save_index(index)
        return {"spec_id": spec["id"], "path": str(out), "spec": spec}

    def generate_iweb_class_diagrams(self, args: dict[str, Any]) -> dict[str, Any]:
        statement_pdf = args.get("statement_pdf")
        statement_text = args.get("statement_text")
        if not statement_pdf and not statement_text:
            raise ValueError("statement_pdf or statement_text is required.")
        style = {}
        style_profile_id = args.get("style_profile_id") or IWEB_PROFILE_ID
        try:
            style = _read_json(resolve_artifact("styles", style_profile_id))
        except FileNotFoundError:
            if args.get("style_profile_id"):
                raise
        specs = generate_iweb_specs(
            statement_pdf,
            style or None,
            statement_text=statement_text,
            exam_mode=bool(args.get("exam_mode", True)),
        )
        index = load_index()
        written = []
        for spec in specs:
            out = STATE_DIR / "specs" / f"{spec['id']}.json"
            write_json(out, spec)
            index["specs"][spec["id"]] = {
                "path": str(out),
                "name": spec["diagram"]["name"],
                "diagram_kind": spec["diagram"].get("diagram_kind", ""),
            }
            written.append({"spec_id": spec["id"], "path": str(out), "name": spec["diagram"]["name"]})
        save_index(index)
        return {"specs": written, "generated_count": len(written), "style_profile_id": style_profile_id}

    def generate_iweb_exam_solution_vpp(self, args: dict[str, Any]) -> dict[str, Any]:
        statement_pdf = args.get("statement_pdf")
        statement_text = args.get("statement_text")
        output_vpp = args.get("output_vpp")
        if not statement_pdf and not statement_text:
            raise ValueError("statement_pdf or statement_text is required.")
        if not output_vpp:
            raise ValueError("output_vpp is required.")
        style_profile_id = args.get("style_profile_id") or IWEB_PROFILE_ID
        try:
            style = _read_json(resolve_artifact("styles", style_profile_id))
        except FileNotFoundError:
            style = {}
        specs = generate_iweb_specs(statement_pdf, style or None, statement_text=statement_text, exam_mode=True)
        index = load_index()
        written = []
        review_paths = []
        for spec in specs:
            out = STATE_DIR / "specs" / f"{spec['id']}.json"
            write_json(out, spec)
            index["specs"][spec["id"]] = {
                "path": str(out),
                "name": spec["diagram"]["name"],
                "diagram_kind": spec["diagram"].get("diagram_kind", ""),
            }
            written.append({"spec_id": spec["id"], "path": str(out), "name": spec["diagram"]["name"]})
        save_index(index)
        for item in written:
            review_paths.append(self.export_review_bundle({"spec_path": item["path"]})["path"])
        solution = create_solution_project(
            [item["path"] for item in written],
            output_vpp,
            template_vpp=args.get("template_vpp", str(DEFAULT_TEMPLATE_VPP)),
            mode=args.get("mode", "dry_run"),
            vp_app=args.get("vp_app"),
            overwrite=bool(args.get("overwrite", False)),
            import_delay_seconds=float(args.get("import_delay_seconds", 8.0)),
        )
        analysis = None
        if solution.get("status") == "ok":
            analysis = analyze_vpp(output_vpp)
        return {
            "specs": written,
            "review_paths": review_paths,
            "solution": solution,
            "analysis": analysis,
            "style_profile_id": style_profile_id,
        }

    def export_claude_iweb_prompt_tool(self, args: dict[str, Any]) -> dict[str, Any]:
        return export_claude_iweb_prompt(
            statement_text=args.get("statement_text", ""),
            process_name=args.get("process_name", "proceso indicado en el enunciado"),
        )

    def validate_class_diagram(self, args: dict[str, Any]) -> dict[str, Any]:
        spec_id = args.get("spec_id") or args.get("spec_path")
        if not spec_id:
            raise ValueError("spec_id or spec_path is required.")
        spec_path = resolve_artifact("specs", spec_id)
        spec = _read_json(spec_path)
        style = {}
        profile_id = spec.get("diagram", {}).get("style_profile_id")
        if profile_id:
            try:
                style = _read_json(resolve_artifact("styles", profile_id))
            except FileNotFoundError:
                style = {}
        validation = validate_spec(spec, style)
        spec["validation"] = validation
        if _is_state_file(spec_path):
            write_json(spec_path, spec)
        return {"validation": validation}

    def apply_to_visual_paradigm(self, args: dict[str, Any]) -> dict[str, Any]:
        spec_id = args.get("spec_id") or args.get("spec_path")
        vpp_path = args.get("vpp_path")
        if not spec_id or not vpp_path:
            raise ValueError("spec_id/spec_path and vpp_path are required.")
        spec_path = resolve_artifact("specs", spec_id)
        mode = args.get("mode", "dry_run")
        return apply_spec(spec_path, vpp_path, mode=mode, vp_app=args.get("vp_app"))

    def create_visual_paradigm_solution_vpp(self, args: dict[str, Any]) -> dict[str, Any]:
        spec_refs = args.get("spec_ids") or args.get("spec_paths") or []
        if not spec_refs:
            raise ValueError("spec_ids or spec_paths must be provided.")
        output_vpp = args.get("output_vpp")
        if not output_vpp:
            raise ValueError("output_vpp is required.")
        spec_paths = [resolve_artifact("specs", ref) for ref in spec_refs]
        return create_solution_project(
            spec_paths,
            output_vpp,
            template_vpp=args.get("template_vpp", str(DEFAULT_TEMPLATE_VPP)),
            mode=args.get("mode", "dry_run"),
            vp_app=args.get("vp_app"),
            overwrite=bool(args.get("overwrite", False)),
            import_delay_seconds=float(args.get("import_delay_seconds", 8.0)),
        )

    def export_review_bundle(self, args: dict[str, Any]) -> dict[str, Any]:
        spec_id = args.get("spec_id") or args.get("spec_path")
        if not spec_id:
            raise ValueError("spec_id or spec_path is required.")
        spec_path = resolve_artifact("specs", spec_id)
        spec = _read_json(spec_path)
        validation = spec.get("validation") or validate_spec(spec)
        audit = spec.get("exam_association_audit") or audit_exam_associations(spec)
        class_names = {cls.get("id"): cls.get("name", cls.get("id", "")) for cls in spec.get("classes", [])}
        lines = [
            f"# Review Bundle: {spec.get('diagram', {}).get('name', spec_path.stem)}",
            "",
            "## Validation",
            "",
            *[f"- ERROR: {item}" for item in validation.get("errors", [])],
            *[f"- WARNING: {item}" for item in validation.get("warnings", [])],
            "",
            "## Asociaciones potencialmente de mas",
            "",
        ]
        if audit.get("status") == "not_applicable":
            lines.append("- No aplica para este tipo de diagrama.")
        elif audit.get("redundant_relationships"):
            for item in audit.get("redundant_relationships", []):
                lines.append(f"- Revisar {item.get('from')} -> {item.get('to')}: {item.get('reason')}")
        else:
            lines.append("- No se detectan asociaciones redundantes segun el criterio de examen.")
        for note in audit.get("notes", []):
            lines.append(f"- {note}")
        if audit.get("approved_relationships"):
            lines.extend(["", "| Relacion | FK/rol que la justifica | Multiplicidad | Riesgo |", "| --- | --- | --- | --- |"])
            for item in audit.get("approved_relationships", []):
                rel_name = f" ({item.get('name')})" if item.get("name") else ""
                conceptual_role = f" [{item.get('conceptual_role')}]" if item.get("conceptual_role") else ""
                fields = ", ".join(item.get("fk_fields", []))
                multiplicity = item.get("to_multiplicity", "")
                lines.append(
                    f"| {item.get('from')} -> {item.get('to')}{rel_name}{conceptual_role} | "
                    f"{fields}: {item.get('justification')} | {multiplicity} | {item.get('redundancy_risk')} |"
                )
        lines.extend(
            [
                "",
                "## Orden logico del diagrama",
                "",
                f"- Estrategia: {spec.get('diagram', {}).get('layout_strategy', spec.get('diagram', {}).get('layout', 'manual'))}",
                f"- Clases con posicion manual: {sum(1 for cls in spec.get('classes', []) if cls.get('position'))}/{len(spec.get('classes', []))}",
                f"- Relaciones con waypoints: {sum(1 for rel in spec.get('relationships', []) if rel.get('waypoints'))}/{len(spec.get('relationships', []))}",
                "",
            ]
        )
        lines.extend([
            "## Classes",
            "",
        ])
        for cls in spec.get("classes", []):
            lines.append(f"- {cls.get('name')} ({cls.get('id')})")
        lines.extend(["", "## Relationships", ""])
        for rel in spec.get("relationships", []):
            lines.append(
                f"- {rel.get('type')}: "
                f"{class_names.get(rel.get('from'), rel.get('from'))} -> "
                f"{class_names.get(rel.get('to'), rel.get('to'))}"
            )
        lines.extend(["", "## Traceability", ""])
        for trace in spec.get("traceability", []):
            lines.append(
                f"- {trace.get('element_id')}: page {trace.get('page')} "
                f"from {trace.get('source')}"
            )
        out = STATE_DIR / "reviews" / f"{Path(spec_path).stem}.md"
        out.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return {"path": str(out), "markdown": "\n".join(lines)}


def _tool_result(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=True, indent=2)}],
        "structuredContent": payload,
    }


def _expand_path(raw: str) -> list[Path]:
    path = Path(raw).expanduser().resolve()
    if path.is_dir():
        return sorted(
            item
            for item in path.rglob("*")
            if item.is_file() and item.suffix.lower() in {".pdf", ".txt", ".md"}
        )
    return [path]


def _read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _is_state_file(path: Path) -> bool:
    try:
        path.resolve().relative_to(STATE_DIR.resolve())
        return True
    except ValueError:
        return False


def tool_definitions() -> list[dict[str, Any]]:
    return [
        {
            "name": "ingest_reference_corpus",
            "description": "Read local PDFs/text files into the private reference corpus.",
            "inputSchema": {
                "type": "object",
                "properties": {"paths": {"type": "array", "items": {"type": "string"}}},
                "required": ["paths"],
            },
        },
        {
            "name": "extract_teacher_style",
            "description": "Infer class diagram style conventions from solved reference documents.",
            "inputSchema": {
                "type": "object",
                "properties": {"reference_ids": {"type": "array", "items": {"type": "string"}}},
                "required": ["reference_ids"],
            },
        },
        {
            "name": "generate_class_diagram",
            "description": "Generate a draft ClassDiagramSpec from a local assignment PDF.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "statement_pdf": {"type": "string"},
                    "style_profile_id": {"type": "string"},
                },
                "required": ["statement_pdf"],
            },
        },
        {
            "name": "analyze_visual_paradigm_project",
            "description": "Analyze a local .vpp project and extract diagrams, classes, stereotypes, attributes, operations, and relationships.",
            "inputSchema": {
                "type": "object",
                "properties": {"vpp_path": {"type": "string"}},
                "required": ["vpp_path"],
            },
        },
        {
            "name": "export_visual_paradigm_diagrams",
            "description": "Deep-export Visual Paradigm Class Diagrams from a .vpp file, optionally cross-checking project.xml, XMI, Excel, and data.zip references.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "vpp_path": {"type": "string"},
                    "output_json": {"type": "string"},
                    "diagram_names": {"type": "array", "items": {"type": "string"}},
                    "include_raw_definitions": {"type": "boolean"},
                    "include_importable_specs": {"type": "boolean"},
                    "project_xml": {"type": "string"},
                    "xmi_path": {"type": "string"},
                    "excel_path": {"type": "string"},
                    "data_zip": {"type": "string"},
                },
                "required": ["vpp_path"],
            },
        },
        {
            "name": "ingest_visual_paradigm_plugin_export",
            "description": "Ingest a JSON exported by the Visual Paradigm plugin, normalize teacher style rules, write a dossier, and update the IWEB/Conallen profile.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "export_json": {"type": "string"},
                    "profile_id": {"type": "string"},
                    "controlled_copy": {"type": "string"},
                    "normalized_json": {"type": "string"},
                    "dossier_markdown": {"type": "string"},
                },
                "required": ["export_json"],
            },
        },
        {
            "name": "build_iweb_teacher_profile",
            "description": "Build the fixed iweb_conallen_profesora profile from local PDFs and solved Visual Paradigm .vpp projects.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "reference_vpps": {"type": "array", "items": {"type": "string"}},
                    "reference_pdfs": {"type": "array", "items": {"type": "string"}},
                    "reference_pumls": {"type": "array", "items": {"type": "string"}},
                },
            },
        },
        {
            "name": "build_iweb_profile_from_exports",
            "description": "Build the final iweb_conallen_profesora_v2 profile from deep VisualParadigmDiagramExport JSON files.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "export_ids": {"type": "array", "items": {"type": "string"}},
                    "export_paths": {"type": "array", "items": {"type": "string"}},
                },
            },
        },
        {
            "name": "generate_iweb_class_diagrams",
            "description": "Generate IWEB/Conallen ClassDiagramSpec files from a local statement PDF or pasted statement text.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "statement_pdf": {"type": "string"},
                    "statement_text": {"type": "string"},
                    "style_profile_id": {"type": "string"},
                    "exam_mode": {"type": "boolean"},
                },
            },
        },
        {
            "name": "generate_iweb_exam_solution_vpp",
            # Patch #8 (2026-04-29): la descripción decía "the two exam Class
            # Diagrams" pero la tool puede emitir 2-4 (BD + Vista Lógica
            # mínimo; Mapa Navegación y Vista Componentes opcionales cuando
            # exam_mode=false).
            "description": "Generate the IWEB exam Class Diagrams (mínimo BD + Vista Lógica detallada WAE; opcionalmente Mapa Navegación y Vista Componentes cuando exam_mode=false) and create/apply a native Visual Paradigm .vpp solution.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "statement_pdf": {"type": "string"},
                    "statement_text": {"type": "string"},
                    "process_name": {"type": "string"},
                    "style_profile_id": {"type": "string"},
                    "output_vpp": {"type": "string"},
                    "template_vpp": {"type": "string"},
                    "mode": {"type": "string", "enum": ["dry_run", "execute"]},
                    "overwrite": {"type": "boolean"},
                    "vp_app": {"type": "string"},
                    "import_delay_seconds": {"type": "number"},
                },
                "required": ["output_vpp"],
            },
        },
        {
            "name": "export_claude_iweb_prompt",
            "description": "Return the reusable Claude Code/Cowork prompt for IWEB/Conallen Class Diagrams, optionally filled with a statement.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "statement_text": {"type": "string"},
                    "process_name": {"type": "string"},
                },
            },
        },
        {
            "name": "validate_class_diagram",
            "description": "Validate a ClassDiagramSpec before importing it into Visual Paradigm.",
            "inputSchema": {
                "type": "object",
                "properties": {"spec_id": {"type": "string"}, "spec_path": {"type": "string"}},
            },
        },
        {
            "name": "apply_to_visual_paradigm",
            "description": "Run or preview the Visual Paradigm plugin command for a spec and .vpp project.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "spec_id": {"type": "string"},
                    "spec_path": {"type": "string"},
                    "vpp_path": {"type": "string"},
                    "mode": {"type": "string", "enum": ["dry_run", "execute"]},
                    "vp_app": {"type": "string"},
                },
                "required": ["vpp_path"],
            },
        },
        {
            "name": "create_visual_paradigm_solution_vpp",
            "description": "Create a .vpp solution by copying a template project and applying one or more ClassDiagramSpec files with the Visual Paradigm Open API plugin.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "spec_ids": {"type": "array", "items": {"type": "string"}},
                    "spec_paths": {"type": "array", "items": {"type": "string"}},
                    "template_vpp": {"type": "string"},
                    "output_vpp": {"type": "string"},
                    "mode": {"type": "string", "enum": ["dry_run", "execute"]},
                    "overwrite": {"type": "boolean"},
                    "vp_app": {"type": "string"},
                    "import_delay_seconds": {"type": "number"},
                },
                "required": ["output_vpp"],
            },
        },
        {
            "name": "export_review_bundle",
            "description": "Export markdown evidence, warnings, classes, relationships, and traceability.",
            "inputSchema": {
                "type": "object",
                "properties": {"spec_id": {"type": "string"}, "spec_path": {"type": "string"}},
            },
        },
    ]

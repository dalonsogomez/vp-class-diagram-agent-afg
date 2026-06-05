import unittest
from pathlib import Path

from vp_class_diagram_agent.claude_prompt import export_claude_iweb_prompt
from vp_class_diagram_agent.iweb_profile import build_iweb_profile
from vp_class_diagram_agent.puml_analyzer import analyze_puml
from vp_class_diagram_agent.resource_corpus import summarize_resource_corpus
from vp_class_diagram_agent.visual_paradigm import create_solution_project


RESOURCE_ROOT = Path("resources/vp-uml")


@unittest.skipUnless(RESOURCE_ROOT.exists(), "resource corpus is not available")
class ResourceCorpusTests(unittest.TestCase):
    def test_corpus_detects_reference_materials(self):
        summary = summarize_resource_corpus(RESOURCE_ROOT)
        self.assertTrue(
            {"biblio", "altausuarios", "healthtrack", "healthtrack_final", "vp_users_guide"}.issubset(
                summary["detected_examples"]
            )
        )
        self.assertGreaterEqual(len(summary["pumls"]), 4)
        self.assertGreaterEqual(len(summary["vpps"]), 2)
        self.assertTrue(any(item["name"] == "VP_Users_Guide.pdf" for item in summary["pdfs"]))

    def test_puml_analyzer_reads_database_and_logical_styles(self):
        db = analyze_puml(RESOURCE_ROOT / "biblio" / "BD_gest_BDBiblio.puml")
        logical = analyze_puml(RESOURCE_ROOT / "healthtrack" / "VistaL_gicaReservarCita.puml")
        self.assertEqual("database", db["diagram_kind"])
        self.assertEqual("logical_wae", logical["diagram_kind"])
        self.assertIn("Paciente", {cls["name"] for cls in analyze_puml(RESOURCE_ROOT / "healthtrack" / "BaseDeDatos.puml")["classes"]})
        self.assertIn("formulario HTML", logical["stereotypes"])

    def test_profile_uses_puml_and_skips_large_pdf_ocr_by_default(self):
        profile = build_iweb_profile(
            reference_vpps=[str(RESOURCE_ROOT / "reference" / "AltaUsuarios.vpp")],
            reference_pdfs=[str(RESOURCE_ROOT / "reference" / "VP_Users_Guide.pdf")],
            reference_pumls=[
                str(RESOURCE_ROOT / "biblio" / "BD_gest_BDBiblio.puml"),
                str(RESOURCE_ROOT / "healthtrack" / "VistaL_gicaReservarCita.puml"),
            ],
        )
        self.assertTrue(profile["observed"]["source_pumls"])
        self.assertIn("PlantUML usado solo como evidencia", " ".join(profile["notes"]))
        self.assertIn("Code Engineering", profile["visual_paradigm_recommendation"]["rejected_primary_methods"])
        self.assertTrue(profile["observed"]["source_documents"][0]["warnings"])


class PromptAndSolutionTests(unittest.TestCase):
    def test_claude_prompt_contains_required_constraints(self):
        result = export_claude_iweb_prompt("WEB MYSPORT", "inscripcion de socio")
        prompt = result["prompt"]
        self.assertIn("WEB MYSPORT", prompt)
        self.assertIn("inscripcion de socio", prompt)
        self.assertIn("No uses PlantUML", prompt)
        self.assertIn("foreground rojo", prompt)
        self.assertIn("background blanco", prompt)
        self.assertIn("dos Class Diagram", prompt)
        self.assertIn("Code Engineering", prompt)
        self.assertIn("ClassDiagramSpec", prompt)

    def test_solution_project_dry_run_uses_specs_and_template(self):
        template = RESOURCE_ROOT / "templates" / "empty_project.vpp"
        spec = Path(".vp-class-diagram-agent/specs/iweb_spec_3bca92f70ee2.json")
        if not template.exists() or not spec.exists():
            self.skipTest("template project or MYSPORT spec is not available")
        result = create_solution_project([spec], "output/test-solution-dry-run.vpp", template_vpp=template, mode="dry_run")
        self.assertEqual("dry_run", result["status"])
        self.assertIn("empty_project.vpp", result["template_vpp"])
        self.assertEqual(1, len(result["commands"]))
        self.assertIn("test-solution-dry-run.vpp", result["output_vpp"])


if __name__ == "__main__":
    unittest.main()

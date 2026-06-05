import unittest
from pathlib import Path

from vp_class_diagram_agent.vp_exporter import (
    build_iweb_profile_from_exports,
    export_visual_paradigm_diagrams,
)


RESOURCE_ROOT = Path("resources/vp-uml/profesora")
REFERENCE_VPP = RESOURCE_ROOT / "Gestion_BDBIblio (ref-profesora).vpp"


@unittest.skipUnless(REFERENCE_VPP.exists(), "profesora reference .vpp is not available")
class VisualParadigmDeepExportTests(unittest.TestCase):
    def test_deep_export_contains_teacher_exam_diagrams_and_style(self):
        export = export_visual_paradigm_diagrams(
            REFERENCE_VPP,
            diagram_names=["BD gest BDBiblio", "vista LÓGICO Gestión TablaREfMbro"],
            project_xml=RESOURCE_ROOT / "project.xml",
            xmi_path=RESOURCE_ROOT / "biblio-ref_profesora.xmi",
            excel_path=RESOURCE_ROOT / "ref-profesora.xlsx",
            data_zip=RESOURCE_ROOT / "data.zip",
        )
        diagrams = {diagram["name"]: diagram for diagram in export["diagrams"]}
        self.assertEqual({"BD gest BDBiblio", "vista LÓGICO Gestión TablaREfMbro"}, set(diagrams))

        db = diagrams["BD gest BDBiblio"]
        self.assertEqual(8, len(db["classes"]))
        self.assertEqual(8, len(db["relationships"]))
        classes = {cls["name"]: cls for cls in db["classes"]}
        self.assertEqual([122, 207, 245, 255], list(classes["BD_Biblio"]["shape"]["fill_color"]))
        attrs = {attr["name"]: attr for attr in classes["Contrato"]["attribute_details"]}
        self.assertEqual("primary", attrs["id_contrato"]["key_role"])
        self.assertEqual("foreign", attrs["id_uni"]["key_role"])
        self.assertTrue(db["notes"])
        self.assertIn("raw", classes["BD_Biblio"])
        self.assertIn("importable_spec", db)
        self.assertFalse(db["importable_spec"]["validation"]["errors"])

        logical = diagrams["vista LÓGICO Gestión TablaREfMbro"]
        self.assertIn("link parameter", logical["stereotypes"])
        self.assertIn("submit", logical["stereotypes"])
        self.assertTrue(any(rel.get("association_class") for rel in logical["relationships"]))

        self.assertEqual([122, 207, 245, 255], export["style_summary"]["class_fill_color"])
        self.assertIn("project_xml", export["references"])
        self.assertIn("excel", export["references"])

    def test_profile_can_be_built_from_deep_export(self):
        export = export_visual_paradigm_diagrams(
            REFERENCE_VPP,
            diagram_names=["BD gest BDBiblio", "vista LÓGICO Gestión TablaREfMbro"],
        )
        profile = build_iweb_profile_from_exports([export])
        self.assertEqual("iweb_conallen_profesora_v2", profile["id"])
        self.assertEqual([122, 207, 245, 255], profile["visual_style"]["class_fill_color"])
        self.assertIn("página cte", profile["observed"]["stereotypes"])
        self.assertTrue(profile["observed"]["exports"])


if __name__ == "__main__":
    unittest.main()

import unittest
from pathlib import Path

from vp_class_diagram_agent.plugin_export import (
    build_iweb_profile_from_plugin_export,
    ingest_plugin_export,
    normalize_plugin_export,
)


RESOURCE_ROOT = Path("resources/vp-uml/profesora")
PLUGIN_EXPORT = RESOURCE_ROOT / "visual-paradigm-plugin-export.json"


@unittest.skipUnless(PLUGIN_EXPORT.exists(), "plugin JSON export is not available")
class VisualParadigmPluginExportTests(unittest.TestCase):
    def test_normalizes_teacher_plugin_export(self):
        import json

        raw = json.loads(PLUGIN_EXPORT.read_text(encoding="utf-8"))
        normalized = normalize_plugin_export(raw, source_path=str(PLUGIN_EXPORT))
        self.assertEqual("VisualParadigmPluginExportNormalized", normalized["format"])
        diagrams = {diagram["name"]: diagram for diagram in normalized["diagrams"]}
        self.assertEqual({"BD gest BDBiblio", "vista LÓGICO Gestión TablaREfMbro"}, set(diagrams))

        db = diagrams["BD gest BDBiblio"]
        self.assertEqual(8, db["semantic_class_count"])
        self.assertEqual(8, db["relationship_count"])
        self.assertEqual(1, db["note_count"])
        self.assertEqual(0, db["association_class_artifact_count"])
        self.assertFalse(db["class_stereotypes"])
        self.assertTrue(all(rel["from"]["aggregation_kind"] == "none" for rel in db["relationships"]))
        self.assertTrue({rel["to"]["multiplicity"] for rel in db["relationships"]}.issubset({"0..*", "1..*"}))

        logical = diagrams["vista LÓGICO Gestión TablaREfMbro"]
        self.assertEqual(31, logical["semantic_class_count"])
        self.assertEqual(5, logical["association_class_artifact_count"])
        self.assertEqual(27, logical["relationship_count"])
        self.assertTrue({"página cte", "formulario HTML", "página servidor", "link parameter"}.issubset(logical["class_stereotypes"]))
        self.assertTrue({"link", "submit", "build"}.issubset(logical["relationship_stereotypes"]))
        self.assertTrue(any(rel["from"]["aggregation_kind"] == "shared" for rel in logical["relationships"]))
        self.assertTrue(any(rel["from"]["aggregation_kind"] == "composite" for rel in logical["relationships"]))
        self.assertTrue(any(rel["from"]["navigability"] == "navigable" for rel in logical["relationships"]))

        self.assertEqual([122, 207, 245, 255], normalized["style_summary"]["class_fill_color"])
        self.assertEqual([255, 255, 255, 255], normalized["style_summary"]["primary_key_background"])
        self.assertEqual([255, 0, 0, 255], normalized["style_summary"]["foreign_key_foreground"])

    def test_ingest_writes_profile_and_dossier(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            result = ingest_plugin_export(
                PLUGIN_EXPORT,
                controlled_copy=Path(tmp) / "copy.json",
                normalized_json=Path(tmp) / "normalized.json",
                dossier_markdown=Path(tmp) / "dossier.md",
            )
            self.assertTrue(Path(result["controlled_copy"]).exists())
            self.assertTrue(Path(result["normalized_path"]).exists())
            self.assertTrue(Path(result["dossier_path"]).exists())
            self.assertIn("BD gest BDBiblio", Path(result["dossier_path"]).read_text(encoding="utf-8"))
            profile = build_iweb_profile_from_plugin_export(result["normalized"])
            self.assertEqual("iweb_conallen_profesora_v2", profile["id"])
            self.assertIn("página cte", profile["observed"]["stereotypes"])


if __name__ == "__main__":
    unittest.main()

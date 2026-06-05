import unittest
from pathlib import Path

from vp_class_diagram_agent.vpp_analyzer import analyze_vpp


RESOURCE_ROOT = Path("resources/vp-uml")
GESTION_VPP = RESOURCE_ROOT / "biblio" / "Gestion_BDBIblio (2).vpp"
ALTA_VPP = RESOURCE_ROOT / "reference" / "AltaUsuarios.vpp"
HEALTHTRACK_VPP = RESOURCE_ROOT / "healthtrack" / "ModeladoWebHealthTrackFinal.vpp"


@unittest.skipUnless(GESTION_VPP.exists(), "Gestion_BDBIblio reference .vpp is not available.")
class GestionVppAnalyzerTests(unittest.TestCase):
    def test_extracts_class_diagrams_and_stereotypes(self):
        analysis = analyze_vpp(GESTION_VPP)
        diagrams = {diagram["name"]: diagram for diagram in analysis["class_diagrams"]}
        self.assertIn("BD gest BDBiblio", diagrams)
        self.assertIn("Mapa Navegación Gest Tabla Ref", diagrams)
        self.assertIn("vista LÓGICO Gestión TablaREfMbro", diagrams)
        self.assertIn("Vista componentes gest tabla Ref Mbro", diagrams)
        self.assertIn("página servidor", analysis["stereotypes"])
        self.assertIn("formulario HTML", analysis["stereotypes"])

    def test_extracts_database_classes_attributes_and_relationships(self):
        analysis = analyze_vpp(GESTION_VPP)
        db_diagram = next(
            diagram for diagram in analysis["class_diagrams"] if diagram["name"] == "BD gest BDBiblio"
        )
        classes = {cls["name"]: cls for cls in db_diagram["classes"]}
        self.assertIn("BD_Biblio", classes)
        self.assertIn("id_bd", classes["BD_Biblio"]["attributes"])
        self.assertIn("cosultar_BDUniMbro", classes["BD_Biblio"]["operations"])
        self.assertEqual([122, 207, 245, 255], list(classes["BD_Biblio"]["shape"].get("fill_color")))
        self.assertEqual(1, classes["BD_Biblio"]["shape"].get("show_operation_type"))
        attr_details = {attr["name"]: attr for attr in classes["BD_Biblio"]["attribute_details"]}
        self.assertEqual("primary", attr_details["id_bd"]["key_role"])
        self.assertEqual([255, 255, 255, 255], list(attr_details["id_bd"]["background"]))
        contrato_attrs = {
            attr["name"]: attr
            for attr in classes["Contrato"]["attribute_details"]
        }
        self.assertEqual("foreign", contrato_attrs["id_uni"]["key_role"])
        self.assertEqual([255, 0, 0, 255], list(contrato_attrs["id_uni"]["foreground"]))
        relationships = {(rel["from"], rel["to"]) for rel in db_diagram["relationships"]}
        self.assertIn(("Universidad", "Contrato"), relationships)


@unittest.skipUnless(ALTA_VPP.exists(), "AltaUsuarios reference .vpp is not available.")
class AltaUsuariosVppAnalyzerTests(unittest.TestCase):
    def test_extracts_alta_usuario_profile_elements(self):
        analysis = analyze_vpp(ALTA_VPP)
        diagrams = {diagram["name"]: diagram for diagram in analysis["class_diagrams"]}
        self.assertIn("BD Alta usuarios", diagrams)
        self.assertIn("Vista componentes Reg. usuario + Valid Admin", diagrams)
        db_classes = {cls["name"]: cls for cls in diagrams["BD Alta usuarios"]["classes"]}
        self.assertIn("Usuario", db_classes)
        self.assertIn("registrar_usuario", db_classes["Usuario"]["operations"])
        self.assertIn("hoja estilo", analysis["stereotypes"])


@unittest.skipUnless(HEALTHTRACK_VPP.exists(), "HealthTrack reference .vpp is not available.")
class HealthTrackVppAnalyzerTests(unittest.TestCase):
    def test_extracts_inline_stereotypes_from_healthtrack(self):
        analysis = analyze_vpp(HEALTHTRACK_VPP)
        stereotypes = set(analysis["stereotypes"])
        self.assertIn("página cte", stereotypes)
        self.assertIn("formulario HTML", stereotypes)
        self.assertIn("página servidor", stereotypes)
        diagrams = {diagram["name"]: diagram for diagram in analysis["class_diagrams"]}
        self.assertTrue(any(diagram["diagram_kind"] == "logical_wae" for diagram in diagrams.values()))


if __name__ == "__main__":
    unittest.main()

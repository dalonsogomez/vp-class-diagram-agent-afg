import tempfile
import unittest
from pathlib import Path

from vp_class_diagram_agent.iweb_generator import generate_iweb_class_diagrams
from vp_class_diagram_agent.iweb_profile import base_iweb_profile


class IwebGeneratorTests(unittest.TestCase):
    def _bdbol_statement(self, tmp: str) -> Path:
        statement = Path(tmp) / "bd_bibloograficas_IWEB.txt"
        statement.write_text(
            "BDBOL gestiona referencias bibliograficas online para universidades. "
            "Los miembros registrados gestionan una tabla de referencias y se "
            "requieren vista de base de datos, mapa de navegacion, vista logica "
            "y vista de componentes.",
            encoding="utf-8",
        )
        return statement

    def test_bdbol_statement_generates_two_exam_specs_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            specs = generate_iweb_class_diagrams(self._bdbol_statement(tmp), base_iweb_profile())

        self.assertEqual(2, len(specs))
        by_kind = {spec["diagram"]["diagram_kind"]: spec for spec in specs}
        self.assertEqual({"database", "logical_wae"}, set(by_kind))
        self.assertTrue(all(spec["diagram"].get("exam_mode") for spec in specs))

        db = by_kind["database"]
        classes = {cls["name"]: cls for cls in db["classes"]}
        self.assertFalse(classes["BD_Biblio"]["show_operations"])
        attrs = {attr["name"]: attr for attr in classes["BD_Biblio"]["attributes"]}
        self.assertEqual("primary", attrs["id_bd"]["key_role"])
        self.assertEqual([255, 255, 255, 255], attrs["id_bd"]["background"])

        logical_stereotypes = {
            stereotype
            for rel in by_kind["logical_wae"]["relationships"]
            for stereotype in rel.get("stereotypes", [])
        }
        self.assertTrue({"build", "submit", "link"}.issubset(logical_stereotypes))

    def test_bdbol_statement_can_reproduce_full_reference_when_not_exam_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            specs = generate_iweb_class_diagrams(
                self._bdbol_statement(tmp),
                base_iweb_profile(),
                exam_mode=False,
            )

        self.assertEqual(4, len(specs))
        by_kind = {spec["diagram"]["diagram_kind"]: spec for spec in specs}
        self.assertEqual(
            {"database", "navigation", "logical_wae", "component_wae"},
            set(by_kind),
        )
        db_classes = {cls["name"] for cls in by_kind["database"]["classes"]}
        self.assertTrue(
            {
                "BD_Biblio",
                "Universidad",
                "Miembro_Uni",
                "Contrato",
                "Referencia_biblio",
                "EntradaTabla_ref",
                "Factura",
                "Linea_factura",
            }.issubset(db_classes)
        )
        logical_stereotypes = {
            stereotype
            for rel in by_kind["logical_wae"]["relationships"]
            for stereotype in rel.get("stereotypes", [])
        }
        self.assertTrue({"build", "submit", "link"}.issubset(logical_stereotypes))
        self.assertFalse(by_kind["database"]["validation"]["errors"])

    def test_mysport_statement_generates_database_and_logical_specs(self):
        specs = generate_iweb_class_diagrams(
            style_profile=base_iweb_profile(),
            statement_text=(
                "WEB MYSPORT. Un centro deportivo gestiona salas, entrenadores, "
                "actividades, tarifas por tipo de usuario, socios, recibos "
                "mensuales e inscripcion o reserva de un socio en una actividad "
                "con disponibilidad de plazas."
            ),
        )

        self.assertEqual(2, len(specs))
        by_kind = {spec["diagram"]["diagram_kind"]: spec for spec in specs}
        self.assertEqual({"database", "logical_wae"}, set(by_kind))

        db = by_kind["database"]
        self.assertEqual("BD WEB MYSPORT", db["diagram"]["name"])
        db_classes = {cls["name"] for cls in db["classes"]}
        self.assertTrue(
            {
                "Sala",
                "Entrenador",
                "Actividad",
                "Tipo_usuario",
                "Tarifa",
                "Socio",
                "Clase_programada",
                "Inscripcion",
                "Recibo",
            }.issubset(db_classes)
        )
        self.assertFalse(db["validation"]["errors"])
        self.assertIn("plazas_libres es derivado", db["diagram"]["documentation"])
        self.assertTrue(all(not cls.get("show_operations", True) for cls in db["classes"]))
        socio = next(cls for cls in db["classes"] if cls["name"] == "Socio")
        socio_attrs = {attr["name"]: attr for attr in socio["attributes"]}
        self.assertEqual("primary", socio_attrs["NIF_socio"]["key_role"])
        self.assertEqual("foreign", socio_attrs["id_tipo_usuario"]["key_role"])
        self.assertEqual([255, 0, 0, 255], socio_attrs["id_tipo_usuario"]["foreground"])

        logical = by_kind["logical_wae"]
        class_stereotypes = {
            stereotype
            for cls in logical["classes"]
            for stereotype in cls.get("stereotypes", [])
        }
        self.assertTrue(
            {
                "página cte",
                "formulario HTML",
                "página servidor",
                "link parameter",
            }.issubset(class_stereotypes)
        )
        rel_stereotypes = {
            stereotype
            for rel in logical["relationships"]
            for stereotype in rel.get("stereotypes", [])
        }
        self.assertTrue({"build", "submit", "link"}.issubset(rel_stereotypes))
        self.assertFalse(logical["validation"]["errors"])

    def test_healthtrack_statement_generates_database_and_reservation_logical_specs(self):
        specs = generate_iweb_class_diagrams(
            style_profile=base_iweb_profile(),
            statement_text=(
                "HealthTrack permite a pacientes reservar cita con medicos por "
                "especialidad, consultar horarios, salas y gestionar expediente "
                "clinico, encuestas, historial y recordatorios."
            ),
        )

        self.assertEqual(2, len(specs))
        by_kind = {spec["diagram"]["diagram_kind"]: spec for spec in specs}
        self.assertEqual({"database", "logical_wae"}, set(by_kind))
        db_classes = {cls["name"] for cls in by_kind["database"]["classes"]}
        self.assertTrue({"Paciente", "Medico", "Cita", "Especialidad", "Horario", "Sala"}.issubset(db_classes))
        logical_stereotypes = {
            stereotype
            for cls in by_kind["logical_wae"]["classes"]
            for stereotype in cls.get("stereotypes", [])
        }
        self.assertIn("link parameter", logical_stereotypes)
        rel_stereotypes = {
            stereotype
            for rel in by_kind["logical_wae"]["relationships"]
            for stereotype in rel.get("stereotypes", [])
        }
        self.assertTrue({"build", "submit", "link"}.issubset(rel_stereotypes))

    def test_bike_loan_statement_generates_database_and_start_loan_logical_specs(self):
        specs = generate_iweb_class_diagrams(
            style_profile=base_iweb_profile(),
            statement_text=(
                "El Ayuntamiento ofrece bicicletas electricas en estaciones. "
                "Gestiona operarios, usuarios, tarifas, prestamos, pagos, "
                "mantenimientos e incidencias. El proceso web permite validar "
                "al usuario, consultar disponibilidad por estacion, seleccionar "
                "una bicicleta disponible e iniciar el prestamo."
            ),
        )

        self.assertEqual(2, len(specs))
        by_kind = {spec["diagram"]["diagram_kind"]: spec for spec in specs}
        self.assertEqual({"database", "logical_wae"}, set(by_kind))

        db = by_kind["database"]
        self.assertEqual("BD WEB BICICLETAS", db["diagram"]["name"])
        self.assertEqual(9, len(db["classes"]))
        self.assertEqual(14, len(db["relationships"]))
        self.assertTrue(all(not rel.get("name") for rel in db["relationships"]))
        self.assertFalse(
            {
                rel.get("name")
                for rel in db["relationships"]
                if rel.get("name") in {"reporta", "entrega", "retirada", "asignada", "afectada"}
            }
        )
        self.assertEqual("exam_hub_spoke", db["diagram"]["layout_strategy"])
        self.assertTrue(all(rel.get("waypoints") for rel in db["relationships"]))
        db_classes = {cls["name"]: cls for cls in db["classes"]}
        self.assertTrue(
            {
                "Estacion",
                "Bicicleta",
                "Operario",
                "Usuario",
                "Tarifa",
                "Prestamo",
                "Pago",
                "Mantenimiento",
                "Incidencia",
            }.issubset(db_classes)
        )
        self.assertTrue(all(not cls.get("show_operations", True) for cls in db["classes"]))
        bicicleta_attrs = {attr["name"]: attr for attr in db_classes["Bicicleta"]["attributes"]}
        self.assertEqual("primary", bicicleta_attrs["cod_bicicleta"]["key_role"])
        self.assertEqual([255, 255, 255, 255], bicicleta_attrs["cod_bicicleta"]["background"])
        self.assertEqual("foreign", bicicleta_attrs["cod_estacion"]["key_role"])
        self.assertEqual([255, 0, 0, 255], bicicleta_attrs["cod_estacion"]["foreground"])
        self.assertEqual("ok", db["exam_association_audit"]["status"])
        self.assertEqual(14, len(db["exam_association_audit"]["approved_relationships"]))
        self.assertFalse(db["exam_association_audit"]["redundant_relationships"])
        db_class_names = {cls["id"]: cls["name"] for cls in db["classes"]}
        db_pairs = {
            frozenset((db_class_names[rel["from"]], db_class_names[rel["to"]]))
            for rel in db["relationships"]
        }
        self.assertNotIn(frozenset(("Usuario", "Pago")), db_pairs)
        self.assertNotIn(frozenset(("Operario", "Bicicleta")), db_pairs)
        self.assertNotIn(frozenset(("Mantenimiento", "Incidencia")), db_pairs)
        self.assertNotIn(frozenset(("Tarifa", "Prestamo")), db_pairs)
        self.assertFalse(_has_overlapping_positions(db["classes"]))
        self.assertFalse(db["validation"]["errors"])

        logical = by_kind["logical_wae"]
        self.assertEqual("Vista Lógica Inicio Préstamo Bicicleta", logical["diagram"]["name"])
        self.assertEqual("exam_process_bands", logical["diagram"]["layout_strategy"])
        self.assertEqual(27, len(logical["classes"]))
        self.assertEqual(28, len(logical["relationships"]))
        self.assertTrue(all(rel.get("waypoints") for rel in logical["relationships"]))
        self.assertFalse(_has_overlapping_positions(logical["classes"]))
        logical_classes = {cls["name"]: cls for cls in logical["classes"]}
        self.assertNotIn("bicicleta seleccionada", logical_classes)
        self.assertNotIn("seleccion estacion bicicleta", logical_classes)
        self.assertNotIn("confirmar inicio prestamo", logical_classes)
        self.assertIn("preparar inicio prestamo", logical_classes)
        self.assertIn("inicio prestamo", logical_classes)
        self.assertIn("datos inicio prestamo", logical_classes)
        self.assertEqual(
            ["cod_estacion_retirada", "cod_bicicleta"],
            [attr["name"] for attr in logical_classes["datos inicio prestamo"]["attributes"]],
        )
        class_stereotypes = {
            stereotype
            for cls in logical["classes"]
            for stereotype in cls.get("stereotypes", [])
        }
        self.assertTrue(
            {
                "página cte",
                "formulario HTML",
                "página servidor",
                "link parameter",
            }.issubset(class_stereotypes)
        )
        rel_stereotypes = {
            stereotype
            for rel in logical["relationships"]
            for stereotype in rel.get("stereotypes", [])
        }
        self.assertTrue({"build", "submit", "link"}.issubset(rel_stereotypes))
        self.assertTrue(any(rel.get("aggregation_kind") == "Shared" for rel in logical["relationships"]))
        self.assertTrue(any(rel.get("aggregation_kind") == "Composited" for rel in logical["relationships"]))
        self.assertTrue(any(rel.get("association_class") for rel in logical["relationships"]))
        logical_class_names = {cls["id"]: cls["name"] for cls in logical["classes"]}
        logical_class_stereotypes = {cls["id"]: set(cls.get("stereotypes", [])) for cls in logical["classes"]}
        self.assertFalse(
            [
                rel
                for rel in logical["relationships"]
                if "link" in rel.get("stereotypes", [])
                and "formulario HTML" in logical_class_stereotypes.get(rel["to"], set())
            ]
        )
        self.assertTrue(
            any(
                logical_class_names[rel["from"]] == "mostrar listado bicicletas"
                and logical_class_names[rel["to"]] == "preparar inicio prestamo"
                and rel.get("name") == "bicicleta seleccionada"
                and "link" in rel.get("stereotypes", [])
                and not rel.get("association_class")
                for rel in logical["relationships"]
            )
        )
        self.assertTrue(
            any(
                logical_class_names[rel["from"]] == "preparar inicio prestamo"
                and logical_class_names[rel["to"]] == "inicio prestamo"
                and "build" in rel.get("stereotypes", [])
                for rel in logical["relationships"]
            )
        )
        self.assertTrue(
            any(
                logical_class_names[rel["from"]] == "inicio prestamo"
                and logical_class_names[rel["to"]] == "datos inicio prestamo"
                and rel.get("aggregation_kind") == "Shared"
                for rel in logical["relationships"]
            )
        )
        self.assertTrue(
            any(
                logical_class_names[rel["from"]] == "datos inicio prestamo"
                and logical_class_names[rel["to"]] == "validar inicio prestamo"
                and "submit" in rel.get("stereotypes", [])
                for rel in logical["relationships"]
            )
        )
        self.assertFalse(logical["validation"]["errors"])


def _has_overlapping_positions(classes):
    boxes = []
    for cls in classes:
        pos = cls.get("position", {})
        boxes.append(
            (
                cls["name"],
                pos.get("x", 0),
                pos.get("y", 0),
                pos.get("x", 0) + pos.get("width", 0),
                pos.get("y", 0) + pos.get("height", 0),
            )
        )
    for index, left in enumerate(boxes):
        for right in boxes[index + 1 :]:
            if left[1] < right[3] and left[3] > right[1] and left[2] < right[4] and left[4] > right[2]:
                return True
    return False


if __name__ == "__main__":
    unittest.main()

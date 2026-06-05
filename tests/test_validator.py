import json
import unittest
from pathlib import Path

from vp_class_diagram_agent.validator import validate_spec


class ValidatorTests(unittest.TestCase):
    def test_sample_spec_is_valid(self):
        spec = json.loads(Path("examples/sample_spec.json").read_text(encoding="utf-8"))
        validation = validate_spec(spec, {"requires_multiplicity": True})
        self.assertEqual([], validation["errors"])

    def test_unknown_relationship_target_is_error(self):
        spec = {
            "diagram": {"name": "Broken"},
            "classes": [{"id": "a", "name": "A", "attributes": [{"name": "id"}]}],
            "relationships": [{"id": "r1", "type": "association", "from": "a", "to": "b"}],
            "traceability": [],
        }
        validation = validate_spec(spec)
        self.assertTrue(any("unknown to class" in item for item in validation["errors"]))


if __name__ == "__main__":
    unittest.main()


import json
import subprocess
import sys
import unittest


class McpSmokeTests(unittest.TestCase):
    def test_initialize_and_tools_list(self):
        proc = subprocess.Popen(
            [sys.executable, "-m", "vp_class_diagram_agent"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        assert proc.stdin is not None
        assert proc.stdout is not None
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}) + "\n")
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}) + "\n")
        proc.stdin.flush()
        first = json.loads(proc.stdout.readline())
        second = json.loads(proc.stdout.readline())
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=2)
        assert proc.stdin is not None
        assert proc.stdout is not None
        assert proc.stderr is not None
        proc.stdin.close()
        proc.stdout.close()
        proc.stderr.close()
        self.assertEqual("vp-class-diagram-agent", first["result"]["serverInfo"]["name"])
        names = {tool["name"] for tool in second["result"]["tools"]}
        self.assertIn("generate_class_diagram", names)
        self.assertIn("generate_iweb_class_diagrams", names)
        self.assertIn("generate_iweb_exam_solution_vpp", names)
        self.assertIn("analyze_visual_paradigm_project", names)
        self.assertIn("export_visual_paradigm_diagrams", names)
        self.assertIn("ingest_visual_paradigm_plugin_export", names)
        self.assertIn("build_iweb_profile_from_exports", names)
        self.assertIn("apply_to_visual_paradigm", names)
        self.assertIn("create_visual_paradigm_solution_vpp", names)
        self.assertIn("export_claude_iweb_prompt", names)


if __name__ == "__main__":
    unittest.main()

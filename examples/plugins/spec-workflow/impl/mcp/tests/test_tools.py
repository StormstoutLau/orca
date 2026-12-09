from __future__ import annotations

import os
import tempfile
import unittest

from mcp.server.mcpserver.exceptions import ToolError

from spec_workflow_mcp import tools
from support import make_root


class ToolsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = make_root(self.tmp.name)
        self.old = dict(os.environ)
        os.environ["SPEC_ROOT"] = str(self.root)
        os.environ["SPEC_BATCHES_DIR"] = str(self.root / "spec")
        os.environ["SPEC_ACTIVE_BATCH"] = "p001-demo"

    def tearDown(self) -> None:
        os.environ.clear()
        os.environ.update(self.old)
        self.tmp.cleanup()

    def test_status_tool(self) -> None:
        data = tools.spec_status()
        self.assertEqual(data["batch"], "P-001")
        self.assertEqual(data["step"], 3)

    def test_missing_root_maps_to_tool_error(self) -> None:
        os.environ["SPEC_ROOT"] = str(self.root / "missing")
        with self.assertRaises(ToolError) as ctx:
            tools.spec_status()
        self.assertIn("SPEC_ROOT_MISSING", str(ctx.exception))

    def test_unknown_gate_maps_to_tool_error(self) -> None:
        with self.assertRaises(ToolError) as ctx:
            tools.spec_gate(gate="bogus")
        self.assertIn("GATE_UNKNOWN", str(ctx.exception))

    def test_evidence_limit(self) -> None:
        from spec_workflow_mcp.evidence import append
        batch = self.root / "spec" / "p001-demo"
        for index in range(3):
            append(batch, {
                "batch": "P-001", "step": 3, "kind": "tool.after",
                "tool": f"t{index}", "status": "ok", "summary": "x"
            })
        self.assertEqual(len(tools.spec_evidence(limit=2)), 2)
        self.assertEqual(len(tools.spec_evidence(limit=0)), 1)
        self.assertEqual(len(tools.spec_evidence(limit=999)), 3)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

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

    def test_record_evidence_appends_and_counts(self) -> None:
        result = tools.spec_record_evidence(
            summary="step 3 gate pass", files=["DESIGN.md"]
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["batch"], "P-001")
        self.assertEqual(result["step"], 3)
        self.assertEqual(result["evidenceCount"], 1)
        self.assertTrue(result["id"].startswith("ev-"))
        self.assertEqual(result["record"]["kind"], "agent.step")
        self.assertEqual(result["record"]["files"], ["DESIGN.md"])
        self.assertEqual(tools.spec_status()["evidenceCount"], 1)
        self.assertEqual(tools.spec_evidence(limit=1)[0]["summary"], "step 3 gate pass")

    def test_record_evidence_rejects_invalid_fields(self) -> None:
        with self.assertRaises(ToolError) as ctx:
            tools.spec_record_evidence(summary="x", kind="bogus")
        self.assertIn("MCP_INVALID_INPUT", str(ctx.exception))
        with self.assertRaises(ToolError) as ctx:
            tools.spec_record_evidence(summary="   ")
        self.assertIn("MCP_INVALID_INPUT", str(ctx.exception))

    def test_import_rpc_evidence_tool(self) -> None:
        run = Path(self.tmp.name) / "agent-out" / "202701011410287554"
        run.mkdir(parents=True)
        (run / ".agent-run.json").write_text(
            json.dumps(
                {
                    "task_id": "task-202701011410287554",
                    "model": "local/qwen3.8-flash-next",
                    "status": "completed",
                    "exit_code": 0,
                    "run_s": 53,
                    "content_digest": "sha256:" + "b" * 64,
                    "accept": {"cmd": [], "passed": True},
                    "exec_host": "scott-lau-NEX.local",
                    "session_id": "sess-tool",
                    "loaded_snapshot": {"station": "A"},
                }
            ),
            encoding="utf-8-sig",
        )
        first = tools.spec_import_rpc_evidence(path=str(run))
        second = tools.spec_import_rpc_evidence(path=str(run))
        rows = tools.spec_evidence(limit=5)
        self.assertTrue(first["ok"])
        self.assertEqual(first["imported"], 1)
        self.assertEqual(first["evidenceCount"], 1)
        self.assertEqual(second["skipped"], 1)
        self.assertEqual(rows[0]["kind"], "cluster.task")
        self.assertEqual(rows[0]["runId"], "task-202701011410287554")
        self.assertEqual(rows[0]["station"], "A")
        self.assertEqual(rows[0]["stationSource"], "loaded_snapshot")
        self.assertEqual(rows[0]["host"], "scott-lau-NEX.local")
        self.assertEqual(rows[0]["instance"], "sess-tool")
        self.assertEqual(rows[0]["traceId"], "unknown")
        self.assertEqual(first["records"][0]["stationSource"], "loaded_snapshot")
        self.assertEqual(rows[0]["digest"], "sha256:" + "b" * 64)
        with self.assertRaises(ToolError) as ctx:
            tools.spec_import_rpc_evidence(path="  ")
        self.assertIn("MCP_INVALID_INPUT", str(ctx.exception))
        with self.assertRaises(ToolError) as ctx:
            tools.spec_import_rpc_evidence(path=str(run), station="  ")
        self.assertIn("MCP_INVALID_INPUT", str(ctx.exception))
        with self.assertRaises(ToolError) as ctx:
            tools.spec_import_rpc_evidence(path=str(Path(self.tmp.name) / "missing"))
        self.assertIn("RPC_RUN_NOT_FOUND", str(ctx.exception))

    def test_record_evidence_accepts_cluster_task_kind(self) -> None:
        result = tools.spec_record_evidence(summary="cluster task note", kind="cluster.task")
        self.assertTrue(result["ok"])
        self.assertEqual(result["record"]["kind"], "cluster.task")
        self.assertEqual(result["evidenceCount"], 1)

    def test_record_evidence_accepts_ocr_review_kind(self) -> None:
        result = tools.spec_record_evidence(summary="ocr review note", kind="ocr.review")
        self.assertTrue(result["ok"])
        self.assertEqual(result["record"]["kind"], "ocr.review")
        self.assertEqual(result["evidenceCount"], 1)

    def test_import_ocr_evidence_tool(self) -> None:
        out = Path(self.tmp.name) / "ocr-out" / "result.json"
        out.parent.mkdir(parents=True)
        out.write_text(
            json.dumps(
                {
                    "status": "success",
                    "llm": {"provider": "anthropic", "model": "claude-opus-4-6"},
                    "trace_id": "t-1",
                    "comments": [],
                }
            ),
            encoding="utf-8-sig",
        )
        first = tools.spec_import_ocr_evidence(path=str(out))
        second = tools.spec_import_ocr_evidence(path=str(out))
        rows = tools.spec_evidence(limit=5)
        self.assertTrue(first["ok"])
        self.assertEqual(first["imported"], 1)
        self.assertEqual(first["evidenceCount"], 1)
        self.assertEqual(second["skipped"], 1)
        self.assertEqual(rows[0]["kind"], "ocr.review")
        self.assertEqual(rows[0]["runId"], "t-1")
        self.assertEqual(rows[0]["model"], "claude-opus-4-6")
        self.assertEqual(rows[0]["findingCount"], 0)
        with self.assertRaises(ToolError) as ctx:
            tools.spec_import_ocr_evidence(path="  ")
        self.assertIn("MCP_INVALID_INPUT", str(ctx.exception))
        with self.assertRaises(ToolError) as ctx:
            tools.spec_import_ocr_evidence(path=str(Path(self.tmp.name) / "missing"))
        self.assertIn("OCR_RUN_NOT_FOUND", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()

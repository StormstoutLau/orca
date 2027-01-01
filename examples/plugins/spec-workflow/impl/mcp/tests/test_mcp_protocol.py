from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters, stdio_client
from mcp.shared.exceptions import MCPError

from support import make_root

PACKAGE_ROOT = Path(__file__).resolve().parents[1]


class McpProtocolTest(unittest.TestCase):
    def test_initialize_list_and_call(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            env = {
                **os.environ,
                "PYTHONPATH": str(PACKAGE_ROOT),
                "SPEC_ROOT": str(root),
                "SPEC_BATCHES_DIR": str(root / "spec"),
                "SPEC_ACTIVE_BATCH": "p001-demo",
            }
            run_dir = Path(tmp) / "agent-out" / "202701011410287554"
            run_dir.mkdir(parents=True)
            (run_dir / ".agent-run.json").write_text(
                json.dumps(
                    {
                        "task_id": "task-202701011410287554",
                        "model": "local/qwen3.8-flash-next",
                        "status": "completed",
                        "exit_code": 0,
                        "content_digest": "sha256:" + "c" * 64,
                        "accept": {"cmd": [], "passed": True},
                        "loaded_snapshot": {"station": "A"},
                    }
                ),
                encoding="utf-8-sig",
            )
            ocr_dir = Path(tmp) / "ocr-out"
            ocr_dir.mkdir(parents=True)
            (ocr_dir / "result.json").write_text(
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
            params = StdioServerParameters(
                command=sys.executable,
                args=["-m", "spec_workflow_mcp", "serve"],
                env=env,
                cwd=str(PACKAGE_ROOT)
            )
            names, result, extra_error, recorded, imported, ocr = asyncio.run(
                self._run(params, run_dir, ocr_dir)
            )
        self.assertEqual(
            names,
            [
                "spec_status",
                "spec_step",
                "spec_gate",
                "spec_evidence",
                "spec_audit",
                "spec_record_evidence",
                "spec_import_rpc_evidence",
                "spec_import_ocr_evidence",
            ],
        )
        self.assertFalse(result.is_error)
        self.assertIn("P-001", result.content[0].text)
        self.assertTrue(extra_error)
        self.assertFalse(recorded.is_error)
        self.assertEqual(json.loads(recorded.content[0].text)["evidenceCount"], 1)
        self.assertFalse(imported.is_error)
        self.assertEqual(json.loads(imported.content[0].text)["imported"], 1)
        self.assertFalse(ocr.is_error)
        self.assertEqual(json.loads(ocr.content[0].text)["imported"], 1)

    async def _run(self, params: StdioServerParameters, run_dir: Path, ocr_dir: Path):
        async with Client(stdio_client(params)) as client:
            listed = await client.list_tools()
            names = [tool.name for tool in listed.tools]
            result = await client.call_tool("spec_status", {})
            try:
                await client.call_tool("spec_status", {"extra": 1})
                extra_error = False
            except MCPError as exc:
                extra_error = exc.code == -32602
            recorded = await client.call_tool("spec_record_evidence", {"summary": "probe"})
            imported = await client.call_tool(
                "spec_import_rpc_evidence", {"path": str(run_dir)}
            )
            ocr = await client.call_tool(
                "spec_import_ocr_evidence", {"path": str(ocr_dir)}
            )
            return names, result, extra_error, recorded, imported, ocr


if __name__ == "__main__":
    unittest.main()

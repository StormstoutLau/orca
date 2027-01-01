from __future__ import annotations

import json
import tempfile
import threading
import unittest

from spec_workflow_mcp.evidence import append, append_unique, read
from spec_workflow_mcp.errors import SpecError
from support import make_root


class EvidenceTest(unittest.TestCase):
    def test_append_and_read_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch = root / "spec" / "p001-demo"
            record = {
                "batch": "P-001",
                "step": 3,
                "kind": "tool.after",
                "tool": "read_file",
                "status": "ok",
                "summary": "read DESIGN.md"
            }
            append(batch, record)
            rows = read(batch, 10)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["tool"], "read_file")
        self.assertTrue(rows[0]["id"].startswith("ev-"))

    def test_secret_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch = root / "spec" / "p001-demo"
            append(batch, {
                "batch": "P-001", "step": 3, "kind": "tool.after",
                "tool": "env", "status": "ok", "summary": "api_key=sk-123456"
            })
            row = read(batch, 1)[0]
        self.assertNotIn("sk-123456", row["summary"])
        self.assertIn("[REDACTED]", row["summary"])

    def test_bad_lines_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch = root / "spec" / "p001-demo"
            evidence = batch / "evidence"
            evidence.mkdir()
            (evidence / "agent-tool.jsonl").write_text(
                '{"id":"ok"}\nnot-json\n', encoding="utf-8"
            )
            rows = read(batch, 10)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], "ok")

    def test_truncation_policy_drops_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch = root / "spec" / "p001-demo"
            append(batch, {
                "batch": "P-001", "step": 3, "kind": "tool.after",
                "tool": "t", "status": "ok", "summary": "s" * 900,
                "files": [f"{'p' * 1400}{i}.md" for i in range(50)]
            })
            row = read(batch, 1)[0]
        self.assertTrue(row["truncated"])
        self.assertEqual(row["files"], [])
        self.assertLessEqual(len(row["summary"]), 200)

    def test_hard_limit_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch = root / "spec" / "p001-demo"
            with self.assertRaises(SpecError) as ctx:
                append(batch, {
                    "batch": "P-001", "step": 3, "kind": "tool.after",
                    "tool": "t", "status": "ok", "summary": "s",
                    "blob": "x" * 70000
                })
        self.assertEqual(ctx.exception.code, "MCP_OUTPUT_TOO_LARGE")

    def test_concurrent_append_no_loss(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch = root / "spec" / "p001-demo"

            def worker(index: int) -> None:
                append(batch, {
                    "batch": "P-001", "step": 3, "kind": "tool.after",
                    "tool": f"t{index}", "status": "ok", "summary": "x"
                })

            threads = [threading.Thread(target=worker, args=(i,)) for i in range(20)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
            rows = read(batch, 100)
        self.assertEqual(len(rows), 20)
        for row in rows:
            json.loads(json.dumps(row))

    def test_append_unique_returns_existing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch = root / "spec" / "p001-demo"
            record = {
                "batch": "P-001",
                "step": 3,
                "kind": "cluster.task",
                "tool": "rpc.agent-cli",
                "status": "ok",
                "summary": "r1",
                "runId": "run-1",
            }
            first = append_unique(batch, record, key="runId", value="run-1")
            second = append_unique(batch, record, key="runId", value="run-1")
            rows = read(batch, 10)
        self.assertFalse(first["duplicate"])
        self.assertTrue(second["duplicate"])
        self.assertEqual(second["id"], first["id"])
        self.assertEqual(len(rows), 1)

    def test_append_unique_concurrent_single_row(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch = root / "spec" / "p001-demo"
            results: list[dict] = []
            lock = threading.Lock()

            def worker(index: int) -> None:
                result = append_unique(
                    batch,
                    {
                        "batch": "P-001",
                        "step": 3,
                        "kind": "cluster.task",
                        "tool": "rpc.agent-cli",
                        "status": "ok",
                        "summary": f"x{index}",
                        "runId": "run-1",
                    },
                    key="runId",
                    value="run-1",
                )
                with lock:
                    results.append(result)

            threads = [threading.Thread(target=worker, args=(i,)) for i in range(10)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
            rows = read(batch, 10)
        self.assertEqual(len(rows), 1)
        self.assertEqual(sum(1 for item in results if not item["duplicate"]), 1)

    def test_append_unique_hard_limit_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch = root / "spec" / "p001-demo"
            with self.assertRaises(SpecError) as ctx:
                append_unique(
                    batch,
                    {
                        "batch": "P-001",
                        "step": 3,
                        "kind": "cluster.task",
                        "tool": "rpc.agent-cli",
                        "status": "ok",
                        "summary": "s",
                        "runId": "run-1",
                        "blob": "x" * 70000,
                    },
                    key="runId",
                    value="run-1",
                )
        self.assertEqual(ctx.exception.code, "MCP_OUTPUT_TOO_LARGE")


if __name__ == "__main__":
    unittest.main()

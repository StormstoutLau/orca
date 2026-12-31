from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

from spec_workflow_mcp.spec_service import status, step
from support import make_root, write_session


class StatusTest(unittest.TestCase):
    def test_step_parsed_from_design(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp, step="3-4")
            data = step(str(root), "p001-demo", None, str(root / "spec"))
        self.assertEqual(data["step"], 3)
        self.assertEqual(data["stepName"], "DESIGN")
        self.assertIn("DESIGN.md", data["requiredDocs"])

    def test_status_reads_latest_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            event = {
                "ts": "2026-12-09T10:00:00Z",
                "seq": 1,
                "session": "p001-demo-dc-validator-20261209",
                "source": "gate",
                "event": "gate",
                "gate": {"name": "dc-validator", "exit": 1, "verdict": "fail"}
            }
            write_session(root, "p001-demo-dc-validator-20261209.jsonl", json.dumps(event))
            data = status(str(root), "p001-demo", None, str(root / "spec"))
        self.assertEqual(data["batch"], "P-001")
        self.assertEqual(data["gate"]["name"], "dc-validator")
        self.assertEqual(data["gate"]["status"], "failed")

    def test_status_reports_bad_evidence_lines(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch = root / "spec" / "p001-demo"
            evidence = batch / "evidence"
            evidence.mkdir()
            (evidence / "agent-tool.jsonl").write_text(
                '{"id":"ok"}\nnot-json\n', encoding="utf-8"
            )
            data = status(str(root), "p001-demo", None, str(root / "spec"))
        self.assertIn("evidence_bad_lines=1", data["warnings"])

    def test_status_counts_evidence_and_warns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp, step="5-6")
            batch = root / "spec" / "p001-demo"
            evidence = batch / "evidence"
            evidence.mkdir()
            (evidence / "agent-tool.jsonl").write_text(
                '{"id":"1"}\n\n{"id":"2"}\n', encoding="utf-8"
            )
            data = status(str(root), "p001-demo", None, str(root / "spec"))
        self.assertEqual(data["evidenceCount"], 2)
        self.assertTrue(any("missing" in w for w in data["warnings"]))

    def test_status_strict_reflects_portable_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            config = Path(tmp) / "config.json"
            previous = os.environ.get("SPEC_WORKFLOW_CONFIG")
            os.environ["SPEC_WORKFLOW_CONFIG"] = str(config)
            try:
                config.write_text('{"strictGate": true}', encoding="utf-8")
                strict_on = status(str(root), "p001-demo", None, str(root / "spec"))
                config.write_text('{"strictGate": false}', encoding="utf-8")
                strict_off = status(str(root), "p001-demo", None, str(root / "spec"))
            finally:
                if previous is None:
                    os.environ.pop("SPEC_WORKFLOW_CONFIG", None)
                else:
                    os.environ["SPEC_WORKFLOW_CONFIG"] = previous
        self.assertIs(strict_on["strict"], True)
        self.assertIs(strict_off["strict"], False)


if __name__ == "__main__":
    unittest.main()

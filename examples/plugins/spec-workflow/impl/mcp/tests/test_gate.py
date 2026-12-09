from __future__ import annotations

import json
import tempfile
import textwrap
import unittest
from pathlib import Path

from spec_workflow_mcp.errors import SpecError
from spec_workflow_mcp.runner import run_gate, run_audit
from support import make_root


def write_fake_tools(root: Path, exit_code: int) -> None:
    scripts = root / "scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    (scripts / "dc_validator.py").write_text(
        textwrap.dedent(
            f"""
            import sys
            print("P2 fake finding")
            sys.exit({exit_code})
            """
        ),
        encoding="utf-8",
    )
    (scripts / "repo_stats.py").write_text("raise SystemExit(0)\n", encoding="utf-8")
    runner_dir = root / "tools" / "spec_runner"
    runner_dir.mkdir(parents=True, exist_ok=True)
    (runner_dir / "spec_runner.py").write_text(
        textwrap.dedent(
            """
            import json
            import sys
            from pathlib import Path

            args = sys.argv[1:]
            if not args or args[0] != "gate-record":
                raise SystemExit(2)
            data = {}
            it = iter(args[1:])
            for key in it:
                data[key] = next(it)
            session = data["--session"]
            out = Path(__file__).parent / "sessions" / f"{session}.jsonl"
            out.parent.mkdir(parents=True, exist_ok=True)
            event = {
                "ts": "2026-12-09T10:00:00Z",
                "seq": 1,
                "session": session,
                "source": "gate",
                "event": "gate",
                "gate": {
                    "name": data["--name"],
                    "exit": int(data["--exit"]),
                    "verdict": "pass" if data["--exit"] == "0" else "fail",
                },
            }
            out.write_text(json.dumps(event) + "\\n", encoding="utf-8")
            """
        ),
        encoding="utf-8",
    )


class GateTest(unittest.TestCase):
    def test_gate_ok_and_records_session(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_fake_tools(root, 0)
            result = run_gate(root, root / "spec" / "p001-demo", "dc-validator", 5000)
            sessions = list((root / "tools" / "spec_runner" / "sessions").glob("p001-demo-dc-validator-*.jsonl"))
        self.assertTrue(result["ok"])
        self.assertEqual(result["exitCode"], 0)
        self.assertEqual(len(sessions), 1)
        self.assertIn("DESIGN.md", result["command"])

    def test_gate_nonzero_is_not_ok(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_fake_tools(root, 1)
            result = run_gate(root, root / "spec" / "p001-demo", "dc-validator", 5000)
        self.assertFalse(result["ok"])
        self.assertEqual(result["exitCode"], 1)
        self.assertTrue(any("P2" in f for f in result["findings"]))

    def test_unknown_gate_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            with self.assertRaises(SpecError) as ctx:
                run_gate(root, root / "spec" / "p001-demo", "rm -rf", 5000)
        self.assertEqual(ctx.exception.code, "GATE_UNKNOWN")

    def test_gate_timeout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            scripts = root / "scripts"
            scripts.mkdir()
            (scripts / "dc_validator.py").write_text("import time; time.sleep(5)\n", encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                run_gate(root, root / "spec" / "p001-demo", "dc-validator", 200)
        self.assertEqual(ctx.exception.code, "GATE_TIMEOUT")

    def test_audit_phase_whitelist(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            write_fake_tools(root, 0)
            result = run_audit(root, root / "spec" / "p001-demo", "structure", 5000)
            with self.assertRaises(SpecError):
                run_audit(root, root / "spec" / "p001-demo", "bogus", 5000)
        self.assertTrue(result["ok"])


if __name__ == "__main__":
    unittest.main()

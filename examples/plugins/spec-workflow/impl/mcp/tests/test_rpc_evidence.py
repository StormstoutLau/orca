from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from spec_workflow_mcp import evidence, rpc_evidence, spec_service
from spec_workflow_mcp.errors import SpecError
from support import make_root


def write_run(base: Path, name: str = "202701011410287554", **overrides) -> Path:
    run = base / name
    run.mkdir(parents=True, exist_ok=True)
    payload = {
        "proj": "orca-main",
        "task_id": f"task-{name}",
        "cli": "opencode",
        "model": "local/qwen3.8-flash-next",
        "status": "completed",
        "exit_code": 0,
        "run_s": 53,
        "content_digest": "sha256:" + "a" * 64,
        "accept": {"cmd": ["true"], "passed": True},
        "loaded_snapshot": {"station": "A"},
        "evidence_manifest": {
            "version": "1",
            "subjects": [
                {"name": "agent-output", "path": "agent-output.txt", "ephemeral": False},
                {"name": "review", "path": "review.json", "ephemeral": True},
                {"name": "step1-research-s1", "path": "step1-research-s1.md", "ephemeral": False},
            ],
        },
    }
    payload.update(overrides)
    (run / "agent-output.txt").write_text("out", encoding="utf-8")
    (run / "step1-research-s1.md").write_text("# s1", encoding="utf-8")
    (run / ".agent-run.json").write_text(json.dumps(payload), encoding="utf-8-sig")
    return run


class RpcEvidenceMapTest(unittest.TestCase):
    def test_map_run_maps_fields_and_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "agent-out"
            run = write_run(
                base,
                evidence_manifest={
                    "version": "1",
                    "subjects": [
                        {"name": "agent-output", "path": "agent-output.txt", "ephemeral": False},
                        {"name": "review", "path": "review.json", "ephemeral": True},
                        {"name": "slash", "path": "sub/x.txt", "ephemeral": False},
                        {"name": "hidden", "path": ".hidden", "ephemeral": False},
                        {"name": "backslash", "path": "sub\\y.txt", "ephemeral": False},
                        {"name": "step1-research-s1", "path": "step1-research-s1.md", "ephemeral": False},
                    ],
                },
            )
            (run / "sub").mkdir()
            (run / "sub" / "x.txt").write_text("x", encoding="utf-8")
            (run / ".hidden").write_text("h", encoding="utf-8")
            record = rpc_evidence.map_run(run, batch="P-005", step=5)
            fallback = write_run(base, "run-fallback", task_id="")
            fallback_record = rpc_evidence.map_run(fallback, batch="P-005", step=5)
        self.assertEqual(record["kind"], "cluster.task")
        self.assertEqual(record["tool"], "rpc.agent-cli")
        self.assertEqual(record["status"], "ok")
        self.assertEqual(record["runId"], "task-202701011410287554")
        self.assertEqual(record["station"], "A")
        self.assertEqual(record["model"], "local/qwen3.8-flash-next")
        self.assertEqual(record["digest"], "sha256:" + "a" * 64)
        self.assertIn("completed", record["summary"])
        self.assertIn("exit=0", record["summary"])
        self.assertIn("accept=passed", record["summary"])
        self.assertIn("run_s=53", record["summary"])
        self.assertEqual(
            record["files"],
            [
                "agent-out/202701011410287554/agent-output.txt",
                "agent-out/202701011410287554/step1-research-s1.md",
                "agent-out/202701011410287554/.agent-run.json",
            ],
        )
        self.assertEqual(fallback_record["runId"], "run-fallback")

    def test_station_precedence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "agent-out"
            egress = write_run(
                base, "r1", loaded_snapshot=None, egress_pick={"route_station": "B"}
            )
            plain = write_run(base, "r2", loaded_snapshot=None)
            snapshot = write_run(base, "r3")
            long_station = write_run(base, "r4", loaded_snapshot={"station": "S" * 40})
            self.assertEqual(
                rpc_evidence.map_run(egress, batch="P-005", step=5, station="C")["station"], "B"
            )
            self.assertEqual(
                rpc_evidence.map_run(plain, batch="P-005", step=5, station="C")["station"], "C"
            )
            self.assertEqual(
                rpc_evidence.map_run(plain, batch="P-005", step=5)["station"], "unknown"
            )
            self.assertEqual(
                rpc_evidence.map_run(snapshot, batch="P-005", step=5, station="C")["station"], "A"
            )
            self.assertEqual(
                rpc_evidence.map_run(long_station, batch="P-005", step=5)["station"], "S" * 32
            )

    def test_status_mapping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "agent-out"
            timeout = write_run(base, "r1", status="timeout", exit_code=6)
            rejected = write_run(base, "r2", accept={"cmd": [], "passed": False})
            bare = write_run(base, "r3", accept=None, loaded_snapshot=None)
            minimal = write_run(base, "r4", exit_code=None, run_s=None)
            self.assertEqual(
                rpc_evidence.map_run(timeout, batch="P-005", step=5)["status"], "failed"
            )
            self.assertEqual(
                rpc_evidence.map_run(rejected, batch="P-005", step=5)["status"], "failed"
            )
            bare_record = rpc_evidence.map_run(bare, batch="P-005", step=5)
            self.assertEqual(bare_record["status"], "ok")
            self.assertNotIn("accept=", bare_record["summary"])
            self.assertIn("station=unknown", bare_record["summary"])
            minimal_record = rpc_evidence.map_run(minimal, batch="P-005", step=5)
            self.assertNotIn("exit=", minimal_record["summary"])
            self.assertNotIn("run_s=", minimal_record["summary"])

    def test_invalid_runs_raise(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "agent-out"
            missing = base / "empty"
            missing.mkdir(parents=True)
            with self.assertRaises(SpecError) as ctx:
                rpc_evidence.map_run(missing, batch="P-005", step=5)
            self.assertEqual(ctx.exception.code, "RPC_RUN_NOT_FOUND")

            broken = base / "broken"
            broken.mkdir()
            (broken / ".agent-run.json").write_text("{not-json", encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                rpc_evidence.map_run(broken, batch="P-005", step=5)
            self.assertEqual(ctx.exception.code, "RPC_RUN_INVALID")

            no_digest = write_run(base, "r1", content_digest="")
            with self.assertRaises(SpecError) as ctx:
                rpc_evidence.map_run(no_digest, batch="P-005", step=5)
            self.assertEqual(ctx.exception.code, "RPC_RUN_INVALID")
            self.assertIn("content_digest", ctx.exception.message)

            array = base / "array"
            array.mkdir()
            (array / ".agent-run.json").write_text("[]", encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                rpc_evidence.map_run(array, batch="P-005", step=5)
            self.assertEqual(ctx.exception.code, "RPC_RUN_INVALID")

            big = base / "big"
            big.mkdir()
            (big / ".agent-run.json").write_text(
                '{"status":"completed","model":"m","content_digest":"d","pad":"'
                + "x" * (512 * 1024)
                + '"}',
                encoding="utf-8",
            )
            with self.assertRaises(SpecError) as ctx:
                rpc_evidence.map_run(big, batch="P-005", step=5)
            self.assertEqual(ctx.exception.code, "RPC_RUN_INVALID")
            self.assertIn("exceeds", ctx.exception.message)


class RpcEvidenceDiscoverTest(unittest.TestCase):
    def test_discover_single_parent_and_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "agent-out"
            first = write_run(base, "202701011410287554")
            second = write_run(base, "202701011411413013")
            (base / "not-a-run").mkdir()
            self.assertEqual(rpc_evidence.discover_runs(base), [first, second])
            self.assertEqual(rpc_evidence.discover_runs(first), [first])
            self.assertEqual(rpc_evidence.discover_runs(first / ".agent-run.json"), [first])

    def test_discover_missing_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            with self.assertRaises(SpecError) as ctx:
                rpc_evidence.discover_runs(base / "missing")
            self.assertEqual(ctx.exception.code, "RPC_RUN_NOT_FOUND")
            with self.assertRaises(SpecError) as ctx:
                rpc_evidence.discover_runs(base)
            self.assertEqual(ctx.exception.code, "RPC_RUN_NOT_FOUND")
            other = base / "other.json"
            other.write_text("{}", encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                rpc_evidence.discover_runs(other)
            self.assertEqual(ctx.exception.code, "RPC_RUN_NOT_FOUND")


class RpcEvidenceServiceTest(unittest.TestCase):
    def test_import_dedupes_and_reports_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch_dir = root / "spec" / "p001-demo"
            base = root / "agent-out"
            write_run(base, "202701011410287554")
            write_run(base, "202701011411413013", model="strixfold/dsv41", loaded_snapshot=None)
            broken = base / "202701011315420161"
            broken.mkdir()
            (broken / ".agent-run.json").write_text("not-json", encoding="utf-8")
            first = spec_service.import_rpc_evidence(
                str(root), "p001-demo", None, str(base), None, str(root / "spec")
            )
            second = spec_service.import_rpc_evidence(
                str(root), "p001-demo", None, str(base), None, str(root / "spec")
            )
            rows = evidence.read(batch_dir, 10)
        self.assertFalse(first["ok"])
        self.assertEqual(first["imported"], 2)
        self.assertEqual(first["skipped"], 0)
        self.assertEqual(first["failed"], 1)
        self.assertEqual(first["evidenceCount"], 2)
        self.assertEqual(first["errors"][0]["code"], "RPC_RUN_INVALID")
        self.assertEqual(second["imported"], 0)
        self.assertEqual(second["skipped"], 2)
        self.assertEqual(second["evidenceCount"], 2)
        self.assertEqual([row["kind"] for row in rows], ["cluster.task", "cluster.task"])
        self.assertEqual(rows[1]["station"], "unknown")
        self.assertEqual(rows[1]["model"], "strixfold/dsv41")
        self.assertEqual(rows[0]["step"], 3)


if __name__ == "__main__":
    unittest.main()

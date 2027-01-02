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
        "exec_host": "scott-lau-NEX.local",
        "session_id": "sess-abc",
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
        self.assertEqual(record["stationSource"], "loaded_snapshot")
        self.assertEqual(record["host"], "scott-lau-NEX.local")
        self.assertEqual(record["instance"], "sess-abc")
        self.assertEqual(record["traceId"], "unknown")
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
            blank_snapshot = write_run(
                base,
                "r5",
                loaded_snapshot={"station": "  "},
                egress_pick={"route_station": "C"},
            )
            egress_chosen = write_run(
                base,
                "r6",
                loaded_snapshot=None,
                egress_pick={"chosen": "C", "route_station": "B"},
            )
            egress_record = rpc_evidence.map_run(egress, batch="P-005", step=5, station="C")
            explicit_record = rpc_evidence.map_run(plain, batch="P-005", step=5, station="C")
            plain_record = rpc_evidence.map_run(plain, batch="P-005", step=5)
            snapshot_record = rpc_evidence.map_run(snapshot, batch="P-005", step=5, station="C")
            long_record = rpc_evidence.map_run(long_station, batch="P-005", step=5)
            blank_record = rpc_evidence.map_run(blank_snapshot, batch="P-005", step=5)
            chosen_record = rpc_evidence.map_run(egress_chosen, batch="P-005", step=5)
        self.assertEqual(
            (egress_record["station"], egress_record["stationSource"]), ("B", "egress_pick")
        )
        self.assertEqual(
            (chosen_record["station"], chosen_record["stationSource"]), ("C", "egress_pick")
        )
        self.assertEqual(
            (explicit_record["station"], explicit_record["stationSource"]), ("C", "explicit")
        )
        self.assertEqual(
            (plain_record["station"], plain_record["stationSource"]), ("unknown", "unknown")
        )
        self.assertEqual(
            (snapshot_record["station"], snapshot_record["stationSource"]), ("A", "loaded_snapshot")
        )
        self.assertEqual(
            (long_record["station"], long_record["stationSource"]), ("S" * 32, "loaded_snapshot")
        )
        self.assertEqual(
            (blank_record["station"], blank_record["stationSource"]), ("C", "egress_pick")
        )

    def test_attribution_fallbacks_and_caps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "agent-out"
            bare = write_run(
                base,
                "r1",
                exec_host="  ",
                session_id="",
                arbiter_host="DESKTOP-BR5R8EV",
                loaded_snapshot=None,
            )
            long_values = write_run(
                base,
                "r2",
                exec_host="H" * 200,
                session_id="S" * 200,
                trace_id="T" * 200,
                loaded_snapshot=None,
            )
            explicit_instance = write_run(
                base,
                "r3",
                instance_id="worker-7",
                session_id="sess-abc",
                loaded_snapshot=None,
            )
            blank_instance = write_run(
                base,
                "r4",
                instance_id="  ",
                session_id="sess-abc",
                loaded_snapshot=None,
            )
            typed = write_run(
                base,
                "r5",
                exec_host=123,
                session_id=["s"],
                trace_id={"id": "t"},
                loaded_snapshot=None,
            )
            bare_record = rpc_evidence.map_run(bare, batch="P-009", step=5)
            long_record = rpc_evidence.map_run(long_values, batch="P-009", step=5)
            instance_record = rpc_evidence.map_run(explicit_instance, batch="P-009", step=5)
            blank_record = rpc_evidence.map_run(blank_instance, batch="P-009", step=5)
            typed_record = rpc_evidence.map_run(typed, batch="P-009", step=5)
        self.assertEqual(bare_record["host"], "unknown")
        self.assertEqual(bare_record["instance"], "unknown")
        self.assertEqual(bare_record["traceId"], "unknown")
        self.assertEqual(long_record["host"], "H" * 128)
        self.assertEqual(long_record["instance"], "S" * 128)
        self.assertEqual(long_record["traceId"], "T" * 128)
        self.assertEqual(instance_record["instance"], "worker-7")
        self.assertEqual(blank_record["instance"], "sess-abc")
        self.assertEqual(typed_record["host"], "unknown")
        self.assertEqual(typed_record["instance"], "unknown")
        self.assertEqual(typed_record["traceId"], "unknown")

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
            write_run(base, "202701011412324675", loaded_snapshot=None)
            explicit_run = write_run(
                Path(tmp) / "agent-out-explicit", "202701011413000000", loaded_snapshot=None
            )
            broken = base / "202701011315420161"
            broken.mkdir()
            (broken / ".agent-run.json").write_text("not-json", encoding="utf-8")
            first = spec_service.import_rpc_evidence(
                str(root), "p001-demo", None, str(base), None, str(root / "spec")
            )
            second = spec_service.import_rpc_evidence(
                str(root), "p001-demo", None, str(explicit_run), "C", str(root / "spec")
            )
            third = spec_service.import_rpc_evidence(
                str(root), "p001-demo", None, str(base), "A", str(root / "spec")
            )
            fourth = spec_service.import_rpc_evidence(
                str(root), "p001-demo", None, str(explicit_run), "A", str(root / "spec")
            )
            rows = evidence.read(batch_dir, 10)
        self.assertFalse(first["ok"])
        self.assertEqual(first["imported"], 3)
        self.assertEqual(first["skipped"], 0)
        self.assertEqual(first["failed"], 1)
        self.assertEqual(first["evidenceCount"], 3)
        self.assertEqual(first["errors"][0]["code"], "RPC_RUN_INVALID")
        self.assertEqual(
            [record["stationSource"] for record in first["records"]],
            ["loaded_snapshot", "unknown", "unknown"],
        )
        self.assertTrue(second["ok"])
        self.assertEqual(second["imported"], 1)
        self.assertEqual(second["evidenceCount"], 4)
        self.assertEqual(
            (second["records"][0]["station"], second["records"][0]["stationSource"]),
            ("C", "explicit"),
        )
        self.assertEqual(third["imported"], 0)
        self.assertEqual(third["skipped"], 3)
        self.assertEqual(third["failed"], 1)
        self.assertEqual(third["evidenceCount"], 4)
        self.assertEqual(
            (third["records"][1]["station"], third["records"][1]["stationSource"]),
            ("unknown", "unknown"),
        )
        self.assertTrue(third["records"][1]["duplicate"])
        self.assertTrue(fourth["ok"])
        self.assertEqual(fourth["imported"], 0)
        self.assertEqual(fourth["skipped"], 1)
        self.assertEqual(fourth["evidenceCount"], 4)
        self.assertEqual(
            (fourth["records"][0]["station"], fourth["records"][0]["stationSource"]),
            ("C", "explicit"),
        )
        self.assertTrue(fourth["records"][0]["duplicate"])
        self.assertEqual([row["kind"] for row in rows], ["cluster.task"] * 4)
        self.assertEqual(rows[0]["stationSource"], "loaded_snapshot")
        self.assertEqual(rows[1]["station"], "unknown")
        self.assertEqual(rows[1]["stationSource"], "unknown")
        self.assertEqual(rows[1]["host"], "scott-lau-NEX.local")
        self.assertEqual(rows[1]["instance"], "sess-abc")
        self.assertEqual(rows[1]["traceId"], "unknown")
        self.assertEqual(rows[1]["model"], "strixfold/dsv41")
        self.assertEqual((rows[2]["station"], rows[2]["stationSource"]), ("unknown", "unknown"))
        self.assertEqual((rows[3]["station"], rows[3]["stationSource"]), ("C", "explicit"))
        self.assertEqual(rows[0]["step"], 3)


if __name__ == "__main__":
    unittest.main()

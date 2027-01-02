from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from spec_workflow_mcp import evidence, ocr_evidence, spec_service
from spec_workflow_mcp.errors import SpecError
from support import make_root


def digest_of(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(base: Path, name: str = "result.json", **overrides) -> Path:
    payload = {
        "status": "success",
        "llm": {"provider": "anthropic", "model": "claude-opus-4-6"},
        "trace_id": "trace-001",
        "session_id": "sess-001",
        "summary": {
            "files_reviewed": 2,
            "comments": 3,
            "total_tokens": 21344,
            "input_tokens": 18012,
            "output_tokens": 3332,
            "cache_read_tokens": 100,
            "cache_write_tokens": 50,
            "elapsed": "1m12s",
            "budget_exceeded": False,
        },
        "comments": [
            {
                "path": "src/a.go",
                "content": "Concurrent map access without a lock",
                "suggestion_code": "mu.Lock(); defer mu.Unlock(); m[k] = v",
                "existing_code": "m[k] = v",
                "start_line": 42,
                "end_line": 47,
                "thinking": "map write at line 42",
                "category": "bug",
                "severity": "high",
            },
            {
                "path": "src/a.go",
                "content": "Missing error check",
                "start_line": 10,
                "end_line": 12,
                "category": "maintainability",
                "severity": "low",
            },
            {
                "path": "src/b.go",
                "content": "Hardcoded secret api_key=sk-123456",
                "start_line": 1,
                "end_line": 1,
                "category": "security",
                "severity": "critical",
            },
        ],
    }
    payload.update(overrides)
    base.mkdir(parents=True, exist_ok=True)
    path = base / name
    path.write_text(json.dumps(payload), encoding="utf-8-sig")
    return path


def sarif_payload(**overrides) -> dict:
    payload = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "OpenCodeReview",
                        "version": "1.2.3",
                        "informationUri": "https://github.com/alibaba/open-code-review",
                        "rules": [{"id": "security", "name": "Security", "shortDescription": {"text": "Security vulnerability"}}],
                    }
                },
                "results": [
                    {
                        "ruleId": "security",
                        "level": "error",
                        "message": {"text": "SQL injection via string concat"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": "src/q.go"},
                                    "region": {"startLine": 7, "endLine": 9},
                                }
                            }
                        ],
                        "partialFingerprints": {"ocrFinding/v1": "ab" * 32},
                        "fixes": [
                            {
                                "artifactChanges": [
                                    {
                                        "artifactLocation": {"uri": "src/q.go"},
                                        "replacements": [
                                            {
                                                "deletedRegion": {"startLine": 7, "endLine": 9},
                                                "insertedContent": {"text": "db.Query(\"SELECT 1\")"},
                                            }
                                        ],
                                    }
                                ]
                            }
                        ],
                    },
                    {
                        "ruleId": "style",
                        "level": "note",
                        "message": {"text": "Variable naming"},
                        "locations": [
                            {
                                "physicalLocation": {
                                    "artifactLocation": {"uri": "src/s.go"},
                                }
                            }
                        ],
                    },
                ],
                "invocations": [
                    {
                        "executionSuccessful": True,
                        "toolExecutionNotifications": [
                            {"level": "warning", "message": {"text": "partial coverage: 1 file failed"}}
                        ],
                    }
                ],
            }
        ],
    }
    payload.update(overrides)
    return payload


def write_sarif(base: Path, name: str = "report.sarif", **overrides) -> Path:
    base.mkdir(parents=True, exist_ok=True)
    path = base / name
    path.write_text(json.dumps(sarif_payload(**overrides)), encoding="utf-8")
    return path


class OcrEvidenceMapTest(unittest.TestCase):
    def test_map_json_maps_fields_findings_and_usage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_json(Path(tmp))
            digest = digest_of(path)
            record = ocr_evidence.map_output(path, batch="P-007", step=5)
        self.assertEqual(record["kind"], "ocr.review")
        self.assertEqual(record["tool"], "ocr.review")
        self.assertEqual(record["status"], "ok")
        self.assertEqual(record["ocrStatus"], "success")
        self.assertEqual(record["runId"], "trace-001")
        self.assertEqual(record["digest"], digest)
        self.assertEqual(record["model"], "claude-opus-4-6")
        self.assertEqual(record["provider"], "anthropic")
        self.assertEqual(record["traceId"], "trace-001")
        self.assertEqual(record["sessionId"], "sess-001")
        self.assertEqual(record["disposition"], "unrecorded")
        self.assertEqual(record["files"], ["src/a.go", "src/b.go"])
        self.assertEqual(record["findingCount"], 3)
        self.assertEqual(len(record["findings"]), 3)
        first = record["findings"][0]
        self.assertEqual(first["path"], "src/a.go")
        self.assertEqual(first["startLine"], 42)
        self.assertEqual(first["endLine"], 47)
        self.assertEqual(first["category"], "bug")
        self.assertEqual(first["severity"], "high")
        self.assertEqual(first["message"], "Concurrent map access without a lock")
        expected_fp = hashlib.sha256(
            b"src/a.go|42|47|bug|Concurrent map access without a lock"
        ).hexdigest()[:16]
        self.assertEqual(first["fingerprint"], expected_fp)
        self.assertNotIn("sk-123456", record["findings"][2]["message"])
        self.assertIn("[REDACTED]", record["findings"][2]["message"])
        self.assertEqual(
            record["usage"],
            {
                "filesReviewed": 2,
                "comments": 3,
                "totalTokens": 21344,
                "inputTokens": 18012,
                "outputTokens": 3332,
                "cacheReadTokens": 100,
                "cacheWriteTokens": 50,
                "elapsed": "1m12s",
            },
        )
        self.assertNotIn("budgetExceeded", record)
        for part in (
            "OCR success trace-001",
            "findings=3",
            "max=critical",
            "files=2",
            "model=claude-opus-4-6",
            "provider=anthropic",
        ):
            self.assertIn(part, record["summary"])

    def test_status_mapping_fail_closed_and_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            partial = ocr_evidence.map_output(
                write_json(base / "p", status="partial"), batch="P-007", step=5
            )
            errors = ocr_evidence.map_output(
                write_json(base / "e", status="completed_with_errors"), batch="P-007", step=5
            )
            warnings = ocr_evidence.map_output(
                write_json(
                    base / "w",
                    status="completed_with_warnings",
                    warnings=[{"type": "subtask_error", "file": "a.go", "message": "timeout"}],
                ),
                batch="P-007",
                step=5,
            )
            failed = ocr_evidence.map_output(
                write_json(base / "f", status="failed"), batch="P-007", step=5
            )
            skipped = ocr_evidence.map_output(
                write_json(base / "s", status="skipped", summary=None, comments=[]),
                batch="P-007",
                step=5,
            )
            manifest = ocr_evidence.map_output(
                write_json(
                    base / "m",
                    status="",
                    manifest={"terminal_state": "partial"},
                ),
                batch="P-007",
                step=5,
            )
            unknown = ocr_evidence.map_output(
                write_json(base / "u", status="bogus"), batch="P-007", step=5
            )
            budget = ocr_evidence.map_output(
                write_json(
                    base / "b",
                    summary={"total_tokens": 9, "budget_exceeded": True, "elapsed": "2s"},
                ),
                batch="P-007",
                step=5,
            )
            many = ocr_evidence.map_output(
                write_json(
                    base / "many",
                    warnings=[{"type": "t", "message": f"w{index}"} for index in range(11)],
                ),
                batch="P-007",
                step=5,
            )
        self.assertEqual(partial["status"], "failed")
        self.assertEqual(partial["ocrStatus"], "partial")
        self.assertEqual(errors["status"], "failed")
        self.assertEqual(errors["ocrStatus"], "completed_with_errors")
        self.assertEqual(warnings["status"], "ok")
        self.assertEqual(warnings["warnings"], ["a.go: timeout"])
        self.assertIn("warnings=1", warnings["summary"])
        self.assertEqual(failed["status"], "failed")
        self.assertEqual(skipped["status"], "ok")
        self.assertNotIn("usage", skipped)
        self.assertEqual(manifest["status"], "failed")
        self.assertEqual(manifest["ocrStatus"], "partial")
        self.assertEqual(unknown["status"], "failed")
        self.assertEqual(unknown["ocrStatus"], "bogus")
        self.assertTrue(budget["budgetExceeded"])
        self.assertIn("budget=exceeded", budget["summary"])
        self.assertEqual(budget["usage"], {"totalTokens": 9, "elapsed": "2s"})
        self.assertEqual(many["status"], "ok")
        self.assertEqual(len(many["warnings"]), 10)
        self.assertIn("warnings=11", many["summary"])

    def test_findings_cap_and_runid_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_json(
                Path(tmp),
                trace_id="",
                comments=[
                    {
                        "path": f"src/f{index}.go",
                        "content": f"issue {index}",
                        "start_line": index + 1,
                        "end_line": index + 1,
                        "category": "bug",
                        "severity": "medium",
                    }
                    for index in range(55)
                ],
            )
            digest = digest_of(path)
            record = ocr_evidence.map_output(path, batch="P-007", step=5)
        self.assertEqual(record["traceId"], "unknown")
        self.assertEqual(record["runId"], "ocr-" + digest[7:23])
        self.assertEqual(record["findingCount"], 55)
        self.assertEqual(len(record["findings"]), 20)
        self.assertEqual(len(record["files"]), 50)
        self.assertEqual(record["files"][-1], "src/f49.go")
        self.assertNotIn("truncated", record)
        self.assertIn("findings=55", record["summary"])

    def test_map_sarif_maps_findings_fingerprints_and_invocation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_sarif(Path(tmp))
            digest = digest_of(path)
            record = ocr_evidence.map_output(path, batch="P-007", step=5)
        self.assertEqual(record["kind"], "ocr.review")
        self.assertEqual(record["status"], "ok")
        self.assertEqual(record["ocrStatus"], "success")
        self.assertEqual(record["runId"], "ocr-" + digest[7:23])
        self.assertEqual(record["model"], "unknown")
        self.assertEqual(record["provider"], "unknown")
        self.assertEqual(record["traceId"], "unknown")
        self.assertEqual(record["sessionId"], "unknown")
        self.assertEqual(record["files"], ["src/q.go", "src/s.go"])
        self.assertEqual(record["findingCount"], 2)
        first = record["findings"][0]
        self.assertEqual(first["category"], "security")
        self.assertEqual(first["severity"], "high")
        self.assertEqual(first["startLine"], 7)
        self.assertEqual(first["endLine"], 9)
        self.assertEqual(first["message"], "SQL injection via string concat")
        self.assertEqual(first["fingerprint"], "ab" * 32)
        second = record["findings"][1]
        self.assertEqual(second["severity"], "low")
        self.assertEqual(second["startLine"], 0)
        self.assertEqual(len(second["fingerprint"]), 16)
        self.assertEqual(record["warnings"], ["partial coverage: 1 file failed"])
        self.assertIn("warnings=1", record["summary"])
        self.assertNotIn("usage", record)

    def test_sarif_invocation_status_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            payload = sarif_payload()
            payload["runs"][0]["invocations"] = [{"executionSuccessful": False}]
            failed_path = base / "failed.sarif"
            failed_path.write_text(json.dumps(payload), encoding="utf-8")
            payload = sarif_payload()
            del payload["runs"][0]["invocations"]
            missing_path = base / "missing.sarif"
            missing_path.write_text(json.dumps(payload), encoding="utf-8")
            payload = sarif_payload()
            payload["runs"][0]["results"][0]["locations"][0]["physicalLocation"]["region"] = {
                "startLine": 7
            }
            second = json.loads(json.dumps(payload["runs"][0]))
            second["results"] = [
                {
                    "ruleId": "bug",
                    "message": {"text": "Second run finding"},
                    "locations": [
                        {
                            "physicalLocation": {
                                "artifactLocation": {"uri": "src/r.go"},
                                "region": {"startLine": 3, "endLine": 4},
                            }
                        }
                    ],
                    "partialFingerprints": {"ocrFinding/v1": "token=secret123"},
                }
            ]
            second["invocations"] = [{"executionSuccessful": True}]
            payload["runs"].append(second)
            multi_path = base / "multi.sarif"
            multi_path.write_text(json.dumps(payload), encoding="utf-8")
            payload["runs"][1]["invocations"] = [{"executionSuccessful": False}]
            multi_failed_path = base / "multi-failed.sarif"
            multi_failed_path.write_text(json.dumps(payload), encoding="utf-8")
            payload = sarif_payload()
            payload["runs"][0]["results"][0]["locations"][0]["physicalLocation"]["region"] = {}
            del payload["runs"][0]["results"][0]["level"]
            defaults_path = base / "defaults.sarif"
            defaults_path.write_text(json.dumps(payload), encoding="utf-8")
            failed = ocr_evidence.map_output(failed_path, batch="P-007", step=5)
            missing = ocr_evidence.map_output(missing_path, batch="P-007", step=5)
            multi = ocr_evidence.map_output(multi_path, batch="P-007", step=5)
            multi_failed = ocr_evidence.map_output(multi_failed_path, batch="P-007", step=5)
            defaults = ocr_evidence.map_output(defaults_path, batch="P-007", step=5)
        self.assertEqual(failed["status"], "failed")
        self.assertEqual(failed["ocrStatus"], "failed")
        self.assertEqual(missing["status"], "failed")
        self.assertEqual(missing["ocrStatus"], "failed")
        self.assertEqual(multi["status"], "ok")
        self.assertEqual(multi["findingCount"], 3)
        self.assertEqual(multi["findings"][0]["endLine"], 7)
        self.assertEqual(multi["findings"][2]["path"], "src/r.go")
        self.assertEqual(multi["findings"][2]["severity"], "medium")
        self.assertEqual(multi["findings"][2]["fingerprint"], "token=[REDACTED]")
        self.assertEqual(multi["files"], ["src/q.go", "src/s.go", "src/r.go"])
        self.assertEqual(multi_failed["status"], "failed")
        self.assertEqual(multi_failed["ocrStatus"], "failed")
        self.assertEqual(multi_failed["findingCount"], 3)
        self.assertEqual(defaults["findings"][0]["startLine"], 1)
        self.assertEqual(defaults["findings"][0]["endLine"], 1)
        self.assertEqual(defaults["findings"][0]["severity"], "medium")
        self.assertEqual(defaults["findings"][1]["startLine"], 0)

    def test_invalid_outputs_raise(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.map_output(base / "missing.json", batch="P-007", step=5)
            self.assertEqual(ctx.exception.code, "OCR_RUN_NOT_FOUND")

            broken = base / "broken.json"
            broken.write_text("{not-json", encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.map_output(broken, batch="P-007", step=5)
            self.assertEqual(ctx.exception.code, "OCR_RUN_INVALID")

            array = base / "array.json"
            array.write_text("[]", encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.map_output(array, batch="P-007", step=5)
            self.assertEqual(ctx.exception.code, "OCR_RUN_INVALID")

            empty = base / "empty.json"
            empty.write_text("{}", encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.map_output(empty, batch="P-007", step=5)
            self.assertEqual(ctx.exception.code, "OCR_RUN_INVALID")

            no_status = base / "no-status.json"
            no_status.write_text('{"comments": []}', encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.map_output(no_status, batch="P-007", step=5)
            self.assertEqual(ctx.exception.code, "OCR_RUN_INVALID")
            self.assertIn("status", ctx.exception.message)

            bad_comments = base / "bad-comments.json"
            bad_comments.write_text('{"status": "success", "comments": {}}', encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.map_output(bad_comments, batch="P-007", step=5)
            self.assertEqual(ctx.exception.code, "OCR_RUN_INVALID")

            bad_version = base / "bad-version.sarif"
            bad_version.write_text(json.dumps(sarif_payload(version="1.0.0")), encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.map_output(bad_version, batch="P-007", step=5)
            self.assertEqual(ctx.exception.code, "OCR_RUN_INVALID")

            no_runs = base / "no-runs.sarif"
            no_runs.write_text(json.dumps(sarif_payload(runs=[])), encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.map_output(no_runs, batch="P-007", step=5)
            self.assertEqual(ctx.exception.code, "OCR_RUN_INVALID")

            big = base / "big.json"
            big.write_text(
                '{"status":"success","comments":[],"pad":"' + "x" * (512 * 1024) + '"}',
                encoding="utf-8",
            )
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.map_output(big, batch="P-007", step=5)
            self.assertEqual(ctx.exception.code, "OCR_RUN_INVALID")
            self.assertIn("exceeds", ctx.exception.message)


class OcrEvidenceDiscoverTest(unittest.TestCase):
    def test_discover_files_and_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            first = write_json(base / "out", "a.json")
            second = write_sarif(base / "out", "b.sarif")
            upper = write_json(base / "out", "upper.JSON")
            (base / "out" / "c.txt").write_text("x", encoding="utf-8")
            (base / "out" / ".hidden.json").write_text("{}", encoding="utf-8")
            (base / "out" / "nested").mkdir()
            (base / "out" / "nested" / "d.json").write_text("{}", encoding="utf-8")
            self.assertEqual(ocr_evidence.discover_outputs(base / "out"), [first, second, upper])
            self.assertEqual(ocr_evidence.discover_outputs(first), [first])
            self.assertEqual(ocr_evidence.discover_outputs(second), [second])
            self.assertEqual(ocr_evidence.discover_outputs(upper), [upper])

    def test_discover_missing_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.discover_outputs(base / "missing")
            self.assertEqual(ctx.exception.code, "OCR_RUN_NOT_FOUND")
            empty = base / "empty"
            empty.mkdir()
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.discover_outputs(empty)
            self.assertEqual(ctx.exception.code, "OCR_RUN_NOT_FOUND")
            with mock.patch.object(Path, "iterdir", side_effect=OSError("denied")):
                with self.assertRaises(SpecError) as ctx:
                    ocr_evidence.discover_outputs(empty)
            self.assertEqual(ctx.exception.code, "OCR_RUN_INVALID")
            self.assertIn("denied", ctx.exception.message)
            other = base / "result.txt"
            other.write_text("{}", encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                ocr_evidence.discover_outputs(other)
            self.assertEqual(ctx.exception.code, "OCR_RUN_NOT_FOUND")


class OcrEvidenceServiceTest(unittest.TestCase):
    def test_import_dedupes_and_reports_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch_dir = root / "spec" / "p001-demo"
            out = root / "ocr-out"
            write_json(out, "a.json")
            write_json(out, "b.json", comments=[])
            write_sarif(out, "c.sarif")
            (out / "broken.json").write_text("not-json", encoding="utf-8")
            first = spec_service.import_ocr_evidence(
                str(root), "p001-demo", None, str(out), str(root / "spec")
            )
            second = spec_service.import_ocr_evidence(
                str(root), "p001-demo", None, str(out), str(root / "spec")
            )
            rows = evidence.read(batch_dir, 10)
        self.assertFalse(first["ok"])
        self.assertEqual(first["imported"], 2)
        self.assertEqual(first["skipped"], 1)
        self.assertEqual(first["failed"], 1)
        self.assertEqual(first["evidenceCount"], 2)
        self.assertEqual(first["errors"][0]["file"], "broken.json")
        self.assertEqual(first["errors"][0]["code"], "OCR_RUN_INVALID")
        self.assertEqual(first["records"][0]["runId"], "trace-001")
        self.assertEqual(first["records"][0]["status"], "ok")
        self.assertEqual(first["records"][0]["ocrStatus"], "success")
        self.assertTrue(first["records"][1]["duplicate"])
        self.assertEqual(second["imported"], 0)
        self.assertEqual(second["skipped"], 3)
        self.assertEqual(second["evidenceCount"], 2)
        self.assertEqual([row["kind"] for row in rows], ["ocr.review", "ocr.review"])
        self.assertEqual(rows[0]["step"], 3)
        self.assertEqual(rows[0]["traceId"], "trace-001")
        self.assertEqual(rows[1]["traceId"], "unknown")
        self.assertEqual(rows[1]["runId"], first["records"][2]["runId"])


if __name__ == "__main__":
    unittest.main()

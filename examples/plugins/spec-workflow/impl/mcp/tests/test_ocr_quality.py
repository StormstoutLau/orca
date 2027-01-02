from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from spec_workflow_mcp import evidence, ocr_quality, spec_service
from spec_workflow_mcp.errors import SpecError
from support import make_root


def run_row(run_id: str, findings: list[dict], **overrides) -> dict:
    row = {
        "id": "ev-" + run_id,
        "kind": "ocr.review",
        "runId": run_id,
        "findingCount": len(findings),
        "findings": findings,
    }
    row.update(overrides)
    return row


def finding(path: str, start: int, end: int, severity: str, message: str, fingerprint: str, category: str = "bug") -> dict:
    return {
        "path": path,
        "startLine": start,
        "endLine": end,
        "category": category,
        "severity": severity,
        "message": message,
        "fingerprint": fingerprint,
    }


def write_json(base: Path, name: str, payload) -> str:
    path = base / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return str(path)


class OcrQualityTest(unittest.TestCase):
    def test_cross_format_dedupe_and_metrics(self) -> None:
        rows = [
            run_row(
                "ocr-a",
                [
                    finding("src/a.py", 120, 121, "medium", "endLine fallback", "a" * 16),
                    finding("src/a.py", 38, 38, "low", "iterdir", "b" * 16),
                ],
                usage={"totalTokens": 1000, "elapsed": "10s"},
            ),
            run_row(
                "ocr-b",
                [
                    finding("src/a.py", 118, 121, "medium", "endLine warning", "c" * 64),
                    finding("src/a.py", 35, 39, "low", "iterdir note", "d" * 64),
                ],
            ),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            adjudication = write_json(
                base,
                "adj.json",
                {
                    "findings": [
                        {"id": "U1", "path": "src/a.py", "line": 120, "confirmed": True, "disposition": "acted"},
                        {"id": "U2", "path": "src/a.py", "line": 38, "confirmed": True, "disposition": "acted"},
                    ]
                },
            )
            metrics = write_json(
                base, "metrics.json", {"ocr-b": {"label": "R2", "tokens": 500, "durationSeconds": 5.0}}
            )
            report = ocr_quality.analyze(
                rows,
                runs=["ocr-a", "ocr-b"],
                adjudication_path=adjudication,
                run_metrics_path=metrics,
            )
        self.assertTrue(report["ok"])
        self.assertEqual(report["runs"], ["ocr-a", "ocr-b"])
        self.assertEqual(len(report["clusters"]), 2)
        by_adj = {item["adjudicationId"]: item for item in report["clusters"]}
        self.assertEqual(by_adj["U1"]["startLine"], 118)
        self.assertEqual(by_adj["U1"]["endLine"], 121)
        self.assertEqual(by_adj["U1"]["severity"], "medium")
        self.assertEqual(by_adj["U1"]["runs"], ["ocr-a", "ocr-b"])
        self.assertEqual(len(by_adj["U1"]["fingerprints"]), 2)
        self.assertEqual(by_adj["U2"]["occurrences"], 2)
        self.assertEqual(report["unmatchedAdjudication"], [])
        self.assertEqual(report["unadjudicatedClusters"], [])
        self.assertEqual(report["warnings"], [])
        first, second = report["metrics"]["runs"]
        self.assertEqual(first["precision"], 1.0)
        self.assertEqual(first["seriousPrecision"], 1.0)
        self.assertEqual(first["actionability"], 1.0)
        self.assertEqual(first["recall"], 1.0)
        self.assertEqual(first["seriousRecall"], 1.0)
        self.assertEqual(first["tokens"], 1000)
        self.assertEqual(first["durationSeconds"], 10.0)
        self.assertEqual(first["tokensPerConfirmed"], 500.0)
        self.assertEqual(first["tokensPerConfirmedSerious"], 1000.0)
        self.assertEqual(first["secondsPerConfirmedSerious"], 10.0)
        self.assertEqual(second["label"], "R2")
        self.assertEqual(second["tokens"], 500)
        self.assertEqual(second["durationSeconds"], 5.0)
        union = report["metrics"]["union"]
        self.assertEqual(union["clusters"], 2)
        self.assertEqual(union["confirmed"], 2)
        self.assertEqual(union["confirmedSerious"], 1)
        self.assertEqual(union["precision"], 1.0)
        self.assertEqual(union["actionability"], 1.0)
        self.assertEqual(union["tokens"], 1500)
        self.assertEqual(union["durationSeconds"], 15.0)
        self.assertEqual(union["tokensPerConfirmed"], 750.0)
        self.assertEqual(union["tokensPerConfirmedSerious"], 1500.0)
        self.assertEqual(union["secondsPerConfirmedSerious"], 15.0)

    def test_exact_fingerprint_merge_and_ignored_cluster(self) -> None:
        rows = [
            run_row(
                "ocr-a",
                [
                    finding("src/a.py", 10, 11, "low", "same fp", "x" * 16),
                    finding("src/a.py", 200, 201, "medium", "design choice", "y" * 16),
                    finding("src/b.py", 1, 2, "low", "no adjudication", "z" * 16),
                ],
                usage={"totalTokens": 300},
            ),
            run_row(
                "ocr-b",
                [finding("src/a.py", 50, 51, "low", "moved lines", "x" * 16)],
                usage={"totalTokens": 100},
            ),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            adjudication = write_json(
                base,
                "adj.json",
                {
                    "findings": [
                        {"id": "A", "path": "src/a.py", "line": 10, "confirmed": True, "disposition": "acted"},
                        {"id": "B", "path": "src/a.py", "line": 200, "confirmed": False, "disposition": "ignored"},
                        {"id": "X", "path": "src/missing.py", "line": 1, "confirmed": True, "disposition": "acted"},
                    ]
                },
            )
            report = ocr_quality.analyze(rows, adjudication_path=adjudication)
        clusters = {item["adjudicationId"]: item for item in report["clusters"] if item["adjudicationId"]}
        self.assertEqual(clusters["A"]["runs"], ["ocr-a", "ocr-b"])
        self.assertEqual(clusters["A"]["occurrences"], 2)
        self.assertEqual(clusters["B"]["confirmed"], False)
        self.assertEqual(clusters["B"]["disposition"], "ignored")
        self.assertEqual(len(report["unadjudicatedClusters"]), 1)
        self.assertEqual(len(report["unmatchedAdjudication"]), 1)
        self.assertEqual(report["unmatchedAdjudication"][0]["reason"], "no-match")
        self.assertTrue(any("unadjudicated clusters" in item for item in report["warnings"]))
        self.assertTrue(any("unmatched" in item for item in report["warnings"]))
        first, second = report["metrics"]["runs"]
        self.assertEqual(first["findings"], 3)
        self.assertEqual(first["confirmed"], 1)
        self.assertEqual(first["acted"], 1)
        self.assertEqual(first["seriousFindings"], 1)
        self.assertEqual(first["confirmedSerious"], 0)
        self.assertEqual(first["seriousPrecision"], 0.0)
        self.assertEqual(first["precision"], 0.3333)
        self.assertEqual(first["actionability"], 0.3333)
        self.assertEqual(first["tokensPerConfirmed"], 300.0)
        self.assertIsNone(first["tokensPerConfirmedSerious"])
        self.assertEqual(second["precision"], 1.0)
        self.assertEqual(second["recall"], 1.0)
        self.assertEqual(report["metrics"]["union"]["clusters"], 3)
        self.assertEqual(report["metrics"]["union"]["precision"], 0.3333)
        self.assertEqual(report["metrics"]["union"]["seriousPrecision"], 0.0)

    def test_missing_run_and_invalid_inputs(self) -> None:
        rows = [run_row("ocr-a", [])]
        with self.assertRaises(SpecError) as ctx:
            ocr_quality.analyze([])
        self.assertEqual(ctx.exception.code, "OCR_RUN_NOT_FOUND")
        with self.assertRaises(SpecError) as ctx:
            ocr_quality.analyze(rows, runs=["ocr-missing"])
        self.assertEqual(ctx.exception.code, "OCR_RUN_NOT_FOUND")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bad_adj = write_json(
                base,
                "bad-adj.json",
                {"findings": [{"path": "a.py", "line": 1, "confirmed": True, "disposition": "done"}]},
            )
            with self.assertRaises(SpecError) as ctx:
                ocr_quality.analyze(rows, adjudication_path=bad_adj)
            self.assertEqual(ctx.exception.code, "OCR_QUALITY_INVALID")
            bad_shape = write_json(base, "bad-shape.json", {"findings": "x"})
            with self.assertRaises(SpecError) as ctx:
                ocr_quality.analyze(rows, adjudication_path=bad_shape)
            self.assertEqual(ctx.exception.code, "OCR_QUALITY_INVALID")
            bad_metrics = write_json(base, "bad-metrics.json", {"ocr-a": {"tokens": True}})
            with self.assertRaises(SpecError) as ctx:
                ocr_quality.analyze(rows, run_metrics_path=bad_metrics)
            self.assertEqual(ctx.exception.code, "OCR_QUALITY_INVALID")
            broken = base / "broken.json"
            broken.write_text("{oops", encoding="utf-8")
            with self.assertRaises(SpecError) as ctx:
                ocr_quality.analyze(rows, adjudication_path=str(broken))
            self.assertEqual(ctx.exception.code, "OCR_QUALITY_INVALID")
            with self.assertRaises(SpecError) as ctx:
                ocr_quality.analyze(rows, adjudication_path=str(base / "missing.json"))
            self.assertEqual(ctx.exception.code, "OCR_QUALITY_INVALID")

    def test_truncated_findings_warning_and_service(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp)
            batch_dir = root / "spec" / "p001-demo"
            findings = [
                finding("src/a.py", index + 1, index + 1, "low", f"m{index}", f"{index:016x}")
                for index in range(20)
            ]
            evidence.append(
                batch_dir,
                {
                    "batch": "P-001",
                    "step": 3,
                    "kind": "ocr.review",
                    "tool": "ocr.review",
                    "status": "ok",
                    "summary": "OCR success run-1",
                    "runId": "run-1",
                    "findingCount": 25,
                    "findings": findings,
                },
            )
            report = spec_service.ocr_quality(
                str(root), "p001-demo", None, ["run-1"], "", "", str(root / "spec")
            )
        self.assertEqual(report["batch"], "P-001")
        self.assertTrue(report["metrics"]["runs"][0]["truncated"])
        self.assertEqual(report["metrics"]["runs"][0]["findings"], 20)
        self.assertEqual(report["metrics"]["runs"][0]["findingCount"], 25)
        self.assertTrue(any("truncated" in item for item in report["warnings"]))
        self.assertEqual(len(report["unadjudicatedClusters"]), 20)
        self.assertIsNone(report["metrics"]["union"]["tokens"])
        self.assertFalse(report["metrics"]["union"]["tokensComplete"])


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check_spec_docs.py"


def load_checker():
    spec = importlib.util.spec_from_file_location("check_spec_docs", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def doc(front: str, body: str = "# t\n") -> str:
    return f"---\n{front.strip()}\n---\n\n{body}"


VALID_FRONT = """
id: p999-demo-RESEARCH
type: design
version: 1.0
status: verified
date: 2027-01-01
depends: []
upstream: null
"""

STATS_OK = """### 10.1 验收统计

| 类别 | 总数 | 通过 | 失败 | 待办 |
| --- | --- | --- | --- | --- |
| 文档一致性 | 1 | 1 | 0 | 0 |
| 功能 | 1 | 1 | 0 | 0 |
| 接口 | 1 | 1 | 0 | 0 |
| 不变式 | 1 | 1 | 0 | 0 |
| 错误处理 | 1 | 1 | 0 | 0 |
| 性能 | 1 | 1 | 0 | 0 |
| 兼容性 | 1 | 1 | 0 | 0 |
| ADD 审计 | 1 | 1 | 0 | 0 |
| **总计** | 8 | 8 | 0 | 0 |
"""


class SpecDocsCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self.checker = load_checker()

    def write(self, root: Path, name: str, text: str) -> Path:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_valid_document_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = self.write(root, "RESEARCH.md", doc(VALID_FRONT))
            self.assertEqual(self.checker.check_document(path, root), [])

    def test_non_dc_doc_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = self.write(root, "README.md", "# no front matter\n")
            self.assertEqual(self.checker.check_document(path, root), [])

    def test_parse_frontmatter_states(self) -> None:
        fm, _ = self.checker.parse_frontmatter(doc(VALID_FRONT))
        self.assertEqual(fm["id"], "p999-demo-RESEARCH")
        self.assertEqual(self.checker.parse_frontmatter("# no fm\n")[0], None)
        self.assertEqual(self.checker.parse_frontmatter("---\nnot a pair\n---\n")[0], "UNPARSABLE")

    def test_missing_fields_and_invalid_vocab(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing = self.write(root, "a.md", doc("id: x\ntype: design\n"))
            codes = [v.code for v in self.checker.check_document(missing, root)]
            self.assertIn("dc1", codes)
            bad_type = self.write(root, "b.md", doc(VALID_FRONT.replace("type: design", "type: evidence")))
            self.assertIn("dc2", [v.code for v in self.checker.check_document(bad_type, root)])
            bad_status = self.write(
                root, "c.md", doc(VALID_FRONT.replace("status: verified", "status: active"))
            )
            self.assertIn("dc2", [v.code for v in self.checker.check_document(bad_status, root)])

    def test_unparsable_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = self.write(root, "a.md", "---\nnot a pair\n---\n")
            violations = self.checker.check_document(path, root)
            self.assertEqual(violations[0].code, "dc1")
            self.assertEqual(violations[0].severity, "P1")

    def test_broken_link_and_code_span_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            broken = self.write(root, "a.md", doc(VALID_FRONT, "[x](./missing.md)\n"))
            self.assertIn("m5", [v.code for v in self.checker.check_document(broken, root)])
            ignored = self.write(
                root,
                "b.md",
                doc(VALID_FRONT, "`[x](./missing.md)`\n\n```\n[x](./missing.md)\n```\n"),
            )
            self.assertEqual(self.checker.check_document(ignored, root), [])

    def test_version_ref_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write(root, "DESIGN.md", doc(VALID_FRONT.replace("1.0", "1.2", 1)))
            stale = self.write(
                root,
                "CHECKLIST.md",
                doc(
                    VALID_FRONT.replace("p999-demo-RESEARCH", "p999-demo-CHECKLIST")
                    .replace("verified", "accepting"),
                    "> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0\n",
                ),
            )
            self.assertIn("dc5", [v.code for v in self.checker.check_document(stale, root)])
            fresh = self.write(
                root,
                "FRESH.md",
                doc(VALID_FRONT, "> **基于设计**: [DESIGN.md](./DESIGN.md) v1.2\n"),
            )
            self.assertEqual(self.checker.check_document(fresh, root), [])

    def test_checklist_stats_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            front = VALID_FRONT.replace("p999-demo-RESEARCH", "p999-demo-CHECKLIST").replace(
                "verified", "accepting"
            )
            bad = self.write(root, "CHECKLIST.md", doc(front, STATS_OK.replace("| 功能 | 1 | 1 | 0 | 0 |", "| 功能 | 2 | 1 | 0 | 0 |")))
            self.assertIn("m4", [v.code for v in self.checker.check_document(bad, root)])
            good = self.write(root, "GOOD-CHECKLIST.md", doc(front, STATS_OK))
            self.assertEqual(self.checker.check_document(good, root), [])

    def test_checklist_stats_total_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            front = VALID_FRONT.replace("p999-demo-RESEARCH", "p999-demo-CHECKLIST").replace(
                "verified", "accepting"
            )
            bad = self.write(
                root,
                "CHECKLIST.md",
                doc(front, STATS_OK.replace("| **总计** | 8 | 8 | 0 | 0 |", "| **总计** | 9 | 8 | 0 | 0 |")),
            )
            self.assertIn("m4", [v.code for v in self.checker.check_document(bad, root)])

    def test_checklist_stats_missing_category_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            front = VALID_FRONT.replace("p999-demo-RESEARCH", "p999-demo-CHECKLIST").replace(
                "verified", "accepting"
            )
            missing = self.write(
                root,
                "CHECKLIST.md",
                doc(front, STATS_OK.replace("| 功能 | 1 | 1 | 0 | 0 |\n", "")),
            )
            self.assertEqual(self.checker.check_document(missing, root), [])

    def test_version_ref_target_without_version_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write(
                root,
                "DESIGN.md",
                doc(VALID_FRONT.replace("version: 1.0\n", "")),
            )
            ref = self.write(
                root,
                "REF.md",
                doc(VALID_FRONT, "> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0\n"),
            )
            self.assertEqual(self.checker.check_document(ref, root), [])

    def test_reuse_evidence_required(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            front = VALID_FRONT.replace("p999-demo-RESEARCH", "p999-demo-IMPLEMENTATION")
            missing = self.write(root, "IMPLEMENTATION.md", doc(front, "## 1. x\n"))
            self.assertIn("dc6", [v.code for v in self.checker.check_document(missing, root)])
            na = self.write(root, "OK-IMPLEMENTATION.md", doc(front, "> 外部复用: N/A（理由：测试）\n"))
            self.assertEqual(self.checker.check_document(na, root), [])

    def test_cli_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write(root, "RESEARCH.md", doc(VALID_FRONT))
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                self.assertEqual(self.checker.main([str(root)]), 0)
                self.assertIn("passed", out.getvalue())
            self.write(root, "BAD.md", doc(VALID_FRONT, "[x](./missing.md)\n"))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(self.checker.main([str(root)]), 1)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(self.checker.main([str(root / "missing")]), 2)


if __name__ == "__main__":
    unittest.main()

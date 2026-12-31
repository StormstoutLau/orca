#!/usr/bin/env python3
"""Portable DC subset checker for spec-workflow plugin docs.

Mirrors the rules subset documented in p004-engineering-standards/IMPLEMENTATION.md;
F:\\Spec_Workflow\\scripts\\dc_validator.py remains the full authoritative validator.
"""
import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

REQUIRED_FIELDS = ("id", "type", "version", "status", "date", "depends", "upstream")
TYPE_VOCAB = {
    "adr": {"proposed", "accepted", "superseded", "deferred"},
    "discovery": {"open", "resolved", "toolized"},
    "process-spec": {"active", "deprecated"},
    "framework": {"active", "deprecated"},
    "template": {"draft", "in-review", "verified"},
    "design": {"draft", "in-review", "verified", "superseded"},
}
CHECKLIST_STATUS_VOCAB = {"pending", "accepting", "accepted"}
UNPARSABLE = "UNPARSABLE"
FM_WINDOW = 10
TIER_PREFIXES = ("源项目·", "外部·", "本地工具·")
QUOTE_MARKERS = ("引文:", '"quote":')
CL_CATEGORIES = ("文档一致性", "功能", "接口", "不变式", "错误处理", "性能", "兼容性", "ADD 审计")
RE_CL_STAT_HEAD = re.compile(r"^###\s*10\.1\s*验收统计\s*$", re.M)
RE_MD_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
RE_REF_HEADER = re.compile(
    r"^\s*>?\s*\*\*(?:基于实施|基于设计|基于调研|设计来源|设计依据|被验收物)\*\*\s*[:：]"
)
RE_VER_IN_LABEL = re.compile(r"v(\d+\.\d+)\s*$")
RE_VER_AFTER_LINK = re.compile(r"^\s*\**\s*v(\d+\.\d+)")
REUSE_KEYS = ("外部方案扫描", "源码级锚点", "复用决策", "集成与回退", "验证锚点")
REUSE_NA = re.compile(r"外部复用\s*[:：]\s*N/A")
RE_CL_INT = re.compile(r"\d+")


@dataclass(frozen=True)
class Violation:
    code: str
    file: str
    severity: str
    message: str
    line: int | None = None


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, int | None]:
    lines = text.splitlines()
    open_idx = None
    for i, line in enumerate(lines[:FM_WINDOW]):
        if line.strip() == "---":
            open_idx = i
            break
    if open_idx is None:
        return None, None
    fm: dict[str, str] = {}
    kv_count = 0
    for j in range(open_idx + 1, len(lines)):
        line = lines[j]
        if line.strip() == "---":
            if kv_count == 0:
                return None, None
            return fm, j
        if not line.strip():
            continue
        match = re.match(r"^([A-Za-z_-]+):\s?(.*)$", line)
        if not match:
            if kv_count == 0:
                has_close = any(later.strip() == "---" for later in lines[j + 1 :])
                return (UNPARSABLE, None) if has_close else (None, None)
            return UNPARSABLE, None
        fm[match.group(1)] = match.group(2).strip()
        kv_count += 1
    return (UNPARSABLE, None) if kv_count else (None, None)


def _is_checklist(fm: dict[str, str]) -> bool:
    return "-CHECKLIST" in fm.get("id", "")


def check_frontmatter(file: str, text: str) -> list[Violation]:
    fm, _ = parse_frontmatter(text)
    if fm is None:
        return []
    if fm == UNPARSABLE:
        return [Violation("dc1", file, "P1", "front-matter 非合法结构：存在无 key: value 的行")]
    results: list[Violation] = []
    for key in REQUIRED_FIELDS:
        if key not in fm:
            results.append(Violation("dc1", file, "P1", f"DC1 缺失字段: {key}"))
    doc_type = fm.get("type")
    status = fm.get("status")
    if doc_type is not None and doc_type not in TYPE_VOCAB:
        results.append(Violation("dc2", file, "P1", f"DC2 非法 type: {doc_type!r}"))
    elif doc_type in TYPE_VOCAB and status is not None:
        vocab = CHECKLIST_STATUS_VOCAB if _is_checklist(fm) else TYPE_VOCAB[doc_type]
        if status not in vocab:
            results.append(Violation("dc2", file, "P1", f"DC2 非法 status: {status!r}"))
    return results


def strip_inline_code(line: str) -> str:
    if "`" not in line:
        return line
    out: list[str] = []
    i, n = 0, len(line)
    while i < n:
        if line[i] == "`":
            j = i
            while j < n and line[j] == "`":
                j += 1
            run = j - i
            k, close = j, -1
            while k < n:
                if line[k] == "`":
                    m = k
                    while m < n and line[m] == "`":
                        m += 1
                    if m - k == run:
                        close = m
                        break
                    k = m
                else:
                    k += 1
            if close < 0:
                out.append(line[i:j])
                i = j
            else:
                out.append(" ")
                i = close
            continue
        out.append(line[i])
        i += 1
    return "".join(out)


def check_links(file: str, text: str, base_dir: Path) -> list[Violation]:
    results: list[Violation] = []
    in_fence = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or any(marker in line for marker in QUOTE_MARKERS):
            continue
        for match in RE_MD_LINK.finditer(strip_inline_code(line)):
            label, target = match.group(1).strip(), match.group(2).strip()
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            if label.startswith(TIER_PREFIXES) or "<" in target or ">" in target:
                continue
            path = target.split("#")[0].strip()
            if not path:
                continue
            if not (base_dir / path).exists():
                results.append(Violation("m5", file, "P2", f"相对链接不可解析: {target}", i))
    return results


def check_version_refs(file: str, text: str, base_dir: Path) -> list[Violation]:
    results: list[Violation] = []
    fm_cache: dict[Path, dict[str, str] | None] = {}
    in_fence = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not RE_REF_HEADER.match(line):
            continue
        scanned = strip_inline_code(line)
        for match in RE_MD_LINK.finditer(scanned):
            label, target = match.group(1).strip(), match.group(2).strip()
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            path = target.split("#")[0].strip()
            if not path.endswith(".md"):
                continue
            target_path = (base_dir / path).resolve()
            if not target_path.exists():
                continue
            vm = RE_VER_IN_LABEL.search(label)
            version = vm.group(1) if vm else None
            if version is None:
                after = RE_VER_AFTER_LINK.match(scanned[match.end() :])
                version = after.group(1) if after else None
            if version is None:
                continue
            if target_path not in fm_cache:
                fm_cache[target_path] = parse_frontmatter(
                    target_path.read_text(encoding="utf-8", errors="replace")
                )[0]
            target_fm = fm_cache[target_path]
            if not isinstance(target_fm, dict) or "version" not in target_fm:
                continue
            actual = target_fm["version"].strip()
            if actual != version:
                results.append(
                    Violation(
                        "dc5",
                        file,
                        "P2",
                        f"版本引用过期: 「{label}」写 v{version}，目标 {path} 为 v{actual}",
                        i,
                    )
                )
    return results


def _strip_fences(text: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def _cl_int(cell: str) -> int | None:
    value = cell.replace("*", "").strip()
    return int(value) if RE_CL_INT.fullmatch(value) else None


def check_checklist_stats(file: str, text: str, fm: dict[str, str]) -> list[Violation]:
    if not _is_checklist(fm):
        return []
    body = _strip_fences(text)
    head = RE_CL_STAT_HEAD.search(body)
    if not head:
        return []
    rows: list[tuple[str, tuple[int | None, ...]]] = []
    total: tuple[int | None, ...] | None = None
    started = False
    for line in body[head.end() :].splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            if started:
                break
            continue
        started = True
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if len(cells) < 5:
            continue
        label = cells[0].replace("*", "").strip()
        if not label or set(label) <= set("-: "):
            continue
        values = tuple(_cl_int(cell) for cell in cells[1:5])
        if label == "总计":
            total = values
        elif label in CL_CATEGORIES:
            rows.append((label, values))
    if total is None or {label for label, _ in rows} != set(CL_CATEGORIES):
        return []
    if any(value is None for value in total) or any(
        value is None for _, values in rows for value in values
    ):
        return []
    results: list[Violation] = []
    for label, values in rows:
        count, passed, failed, todo = values
        assert count is not None and passed is not None and failed is not None and todo is not None
        if count != passed + failed + todo:
            results.append(
                Violation(
                    "m4",
                    file,
                    "P1",
                    f"§10.1 行「{label}」总数 {count} ≠ 通过+失败+待办 {passed + failed + todo}",
                )
            )
    sums = [sum(values[i] for _, values in rows) for i in range(4)]
    for index, name in enumerate(("总数", "通过", "失败", "待办")):
        assert total[index] is not None
        if total[index] != sums[index]:
            results.append(
                Violation(
                    "m4",
                    file,
                    "P1",
                    f"§10.1 总计列 {name} {total[index]} ≠ 类行求和 {sums[index]}",
                )
            )
    return results


def check_reuse_evidence(file: str, text: str, fm: dict[str, str]) -> list[Violation]:
    if "-IMPLEMENTATION" not in fm.get("id", ""):
        return []
    if REUSE_NA.search(text) or all(key in text for key in REUSE_KEYS):
        return []
    return [
        Violation(
            "dc6",
            file,
            "P2",
            "IMPLEMENTATION 缺少 `外部复用: N/A` 或 §11 五节（外部方案扫描/源码级锚点/复用决策/集成与回退/验证锚点）",
        )
    ]


def _rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def check_document(path: Path, root: Path) -> list[Violation]:
    text = path.read_text(encoding="utf-8", errors="replace")
    fm, _ = parse_frontmatter(text)
    if fm is None:
        return []
    file = _rel(path, root)
    if fm == UNPARSABLE:
        return [Violation("dc1", file, "P1", "front-matter 非合法结构：存在无 key: value 的行")]
    base_dir = path.parent
    results = check_frontmatter(file, text)
    results.extend(check_links(file, text, base_dir))
    results.extend(check_version_refs(file, text, base_dir))
    results.extend(check_checklist_stats(file, text, fm))
    results.extend(check_reuse_evidence(file, text, fm))
    return results


def _collect(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            for candidate in sorted(path.rglob("*.md")):
                if "__pycache__" in candidate.parts or "templates" in candidate.parts:
                    continue
                files.append(candidate)
        else:
            files.append(path)
    return files


def check_paths(paths: list[Path], root: Path | None = None) -> tuple[int, list[Violation]]:
    base = root or Path.cwd()
    files = _collect(paths)
    violations: list[Violation] = []
    for path in files:
        violations.extend(check_document(path, base))
    violations.sort(key=lambda item: (item.file, item.line or 0, item.code, item.message))
    return len(files), violations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check spec-workflow docs against DC subset")
    parser.add_argument("paths", nargs="*", help="files or directories (default: plugin spec/)")
    args = parser.parse_args(argv)
    default = Path(__file__).resolve().parents[2] / "spec"
    raw_paths = [Path(item) for item in args.paths] if args.paths else [default]
    for path in raw_paths:
        if not path.exists():
            print(f"path not found: {path}", file=sys.stderr)
            return 2
    try:
        count, violations = check_paths(raw_paths)
    except OSError as exc:
        print(f"read failed: {exc}", file=sys.stderr)
        return 2
    if violations:
        for item in violations:
            location = f"{item.file}:{item.line}" if item.line else item.file
            print(f"[{item.severity}] {location}: {item.message}")
        return 1
    print(f"DC subset check passed: {count} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

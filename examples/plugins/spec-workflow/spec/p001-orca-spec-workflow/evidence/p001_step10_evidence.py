"""P-001 Step 10 E2 boundary evidence. Run: python <this file> <out.json>"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, r"d:\orca-main\impl\mcp")
os.environ["PYTHONPATH"] = r"d:\orca-main\impl\mcp"

from filelock import FileLock  # noqa: E402

from spec_workflow_mcp.evidence import append, read  # noqa: E402
from spec_workflow_mcp.errors import SpecError  # noqa: E402
from spec_workflow_mcp.paths import resolve_batch, resolve_batches_dir, resolve_root  # noqa: E402
from spec_workflow_mcp.runner import run_gate  # noqa: E402

results: dict[str, object] = {}


def make_root(base: Path) -> Path:
    (base / "SPEC_PROCESS.md").write_text("# SPEC\n", encoding="utf-8")
    batch = base / "spec" / "p001-demo"
    batch.mkdir(parents=True)
    (batch / "DESIGN.md").write_text("> **Spec 步骤**: Step 3-4\n", encoding="utf-8")
    return base


def rec(summary: str = "s", files: list[str] | None = None) -> dict:
    return {
        "batch": "P-001",
        "step": 1,
        "kind": "tool.after",
        "tool": "t",
        "status": "ok",
        "summary": summary,
        **({"files": files} if files is not None else {}),
    }


# 1. EVIDENCE_WRITE_FAILED — lock held by another holder
base = Path(tempfile.mkdtemp())
make_root(base)
batch = base / "spec" / "p001-demo"
(batch / "evidence").mkdir(parents=True)
(batch / "evidence" / "agent-tool.jsonl").write_text("{}\n", encoding="utf-8")
lock = FileLock(str(batch / "evidence" / "agent-tool.jsonl.lock"))
lock.acquire()
try:
    append(batch, rec())
    results["EVIDENCE_WRITE_FAILED"] = "NOT_RAISED"
except SpecError as exc:
    results["EVIDENCE_WRITE_FAILED"] = exc.code
finally:
    lock.release()

# 2. 64KB truncation policy (long files list, summary >500 chars)
base = Path(tempfile.mkdtemp())
make_root(base)
batch = base / "spec" / "p001-demo"
append(batch, rec("s" * 900, [f"{'p' * 1200}{i}.md" for i in range(60)]))
row = read(batch, 1)[0]
results["TRUNCATION"] = {
    "summaryLen": len(row["summary"]),
    "filesLen": len(row.get("files", [])),
    "truncated": row.get("truncated", False),
}

# 3. GATE_RUNNER_MISSING — fixture root without tools/spec_runner
base = Path(tempfile.mkdtemp())
make_root(base)
scripts = base / "scripts"
scripts.mkdir()
(scripts / "dc_validator.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
gate = run_gate(base, base / "spec" / "p001-demo", "dc-validator", 5000)
results["GATE_RUNNER_MISSING"] = {
    "ok": gate["ok"],
    "warnings": gate["warnings"],
}

# 4. batch auto-discovery by mtime (no explicit batch)
base = Path(tempfile.mkdtemp())
make_root(base)
older = base / "spec" / "p002-old"
older.mkdir()
(older / "RESEARCH.md").write_text("> **Spec 步骤**: Step 1-2\n", encoding="utf-8")
os.utime(older / "RESEARCH.md", (1, 1))
found = resolve_batch(base, resolve_batches_dir(base), None, None)
results["AUTO_DISCOVERY"] = found.name

# 5. traversal via pid-like key stays inside batches dir
try:
    resolve_batch(base, resolve_batches_dir(base), "../../etc", None)
    results["TRAVERSAL"] = "NOT_RAISED"
except SpecError as exc:
    results["TRAVERSAL"] = exc.code

print(json.dumps(results, ensure_ascii=False, indent=2))
out = sys.argv[1] if len(sys.argv) > 1 else None
if out:
    Path(out).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

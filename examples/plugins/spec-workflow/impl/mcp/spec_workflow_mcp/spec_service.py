from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import evidence as evidence_store
from . import ocr_evidence as ocr_evidence_mapper
from . import ocr_quality as ocr_quality_mod
from . import rpc_evidence as rpc_evidence_mapper
from . import runner
from .errors import SpecError
from .paths import (
    DOC_NAMES,
    batch_display,
    batch_docs,
    resolve_batch,
    resolve_batches_dir,
    resolve_root,
    strict_gate,
)

STEP_RE = re.compile(r"Spec\s*步骤\**\s*[:：]\s*Step\s*(\d+)(?:\s*-\s*(\d+))?", re.IGNORECASE)
STEP_NAMES = {
    1: "RESEARCH",
    2: "RESEARCH",
    3: "DESIGN",
    4: "DESIGN",
    5: "IMPLEMENTATION",
    6: "IMPLEMENTATION",
    7: "CHECKLIST",
    8: "CHECKLIST",
    9: "EXECUTION",
    10: "FINALIZE",
}
REQUIRED_BY_STEP = {
    1: ["RESEARCH.md"],
    2: ["RESEARCH.md"],
    3: ["DESIGN.md"],
    4: ["DESIGN.md"],
    5: ["IMPLEMENTATION.md"],
    6: ["IMPLEMENTATION.md"],
    7: ["CHECKLIST.md"],
    8: ["CHECKLIST.md"],
    9: [],
    10: [],
}
HEAD_BYTES = 4096
MAX_EVIDENCE_LINES = 100_000
EVIDENCE_KINDS = {
    "agent.step",
    "agent.note",
    "gate",
    "audit",
    "tool.after",
    "cluster.task",
    "ocr.review",
}
EVIDENCE_STATUSES = {"ok", "failed", "skipped"}


def _head(path: Path) -> str:
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        return handle.read(HEAD_BYTES)


def parse_step(batch_dir: Path) -> tuple[int, str]:
    for name in ("CHECKLIST.md", "IMPLEMENTATION.md", "DESIGN.md", "RESEARCH.md"):
        path = batch_dir / name
        if not path.is_file():
            continue
        match = STEP_RE.search(_head(path))
        if match:
            step = int(match.group(1))
            return step, STEP_NAMES.get(step, "UNKNOWN")
    if (batch_dir / "CHECKLIST.md").is_file():
        return 7, STEP_NAMES[7]
    if (batch_dir / "IMPLEMENTATION.md").is_file():
        return 5, STEP_NAMES[5]
    if (batch_dir / "DESIGN.md").is_file():
        return 3, STEP_NAMES[3]
    if (batch_dir / "RESEARCH.md").is_file():
        return 1, STEP_NAMES[1]
    return 0, "UNKNOWN"


def _sessions_dir(root: Path) -> Path:
    raw = os.environ.get("SR_SESSIONS_DIR")
    return Path(raw).expanduser().resolve() if raw else root / "tools" / "spec_runner" / "sessions"


def _read_gate(root: Path, batch_dir: Path) -> dict[str, Any]:
    sessions = _sessions_dir(root)
    if not sessions.is_dir():
        return {"name": None, "status": "pending", "at": None}
    files = [path for path in sessions.glob(f"{batch_dir.name}-*.jsonl") if path.is_file()]
    if not files:
        return {"name": None, "status": "pending", "at": None}
    latest = max(files, key=lambda path: path.stat().st_mtime)
    with open(latest, "rb") as handle:
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        handle.seek(max(0, size - 65536))
        text = handle.read().decode("utf-8", errors="replace")
    for line in reversed(text.splitlines()):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(event, dict) or event.get("event") != "gate":
            continue
        gate = event.get("gate") or {}
        verdict = str(gate.get("verdict", "")).lower()
        return {
            "name": gate.get("name"),
            "status": "passed" if verdict == "pass" else "failed",
            "at": event.get("ts"),
        }
    return {"name": None, "status": "pending", "at": None}


def _age_hours(value: str | None) -> float | None:
    if not value:
        return None
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - stamp).total_seconds() / 3600
    except ValueError:
        return None


def _count_evidence(batch_dir: Path) -> tuple[int, bool, int]:
    target = batch_dir / "evidence" / "agent-tool.jsonl"
    if not target.is_file():
        return 0, False, 0
    count = 0
    bad = 0
    truncated = False
    with open(target, "r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if not line.strip():
                continue
            count += 1
            try:
                json.loads(line)
            except json.JSONDecodeError:
                bad += 1
            if count >= MAX_EVIDENCE_LINES:
                truncated = True
                break
    return count, truncated, bad


def _resolve(root_arg: str | None, batches_dir: str | None, batch: str | None, active: str | None):
    root = resolve_root(root_arg)
    batches = resolve_batches_dir(root, batches_dir)
    batch_dir = resolve_batch(root, batches, batch, active)
    return root, batches, batch_dir


def step(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    batches_dir: str | None = None,
) -> dict[str, Any]:
    _, batches, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    current, name = parse_step(batch_dir)
    return {
        "schemaVersion": 1,
        "batch": batch_display(batch_dir.name),
        "batchDir": batch_dir.name,
        "batchesDir": str(batches),
        "step": current,
        "stepName": name,
        "requiredDocs": REQUIRED_BY_STEP.get(current, []),
    }


def status(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    batches_dir: str | None = None,
) -> dict[str, Any]:
    root, batches, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    current, name = parse_step(batch_dir)
    gate = _read_gate(root, batch_dir)
    evidence_count, truncated, bad_lines = _count_evidence(batch_dir)
    warnings: list[str] = []
    for doc in REQUIRED_BY_STEP.get(current, []):
        if not (batch_dir / doc).is_file():
            warnings.append(f"missing {doc} for step {current}")
    if evidence_count == 0:
        warnings.append("no evidence recorded")
    if bad_lines:
        warnings.append(f"evidence_bad_lines={bad_lines}")
    if truncated:
        warnings.append("evidence_count_truncated")
    age = _age_hours(gate.get("at"))
    if age is not None and age > 24:
        warnings.append("gate reading older than 24h")
    return {
        "schemaVersion": 1,
        "root": str(root),
        "batchesDir": str(batches),
        "batch": batch_display(batch_dir.name),
        "batchDir": batch_dir.name,
        "step": current,
        "stepName": name,
        "gate": gate,
        "strict": strict_gate(),
        "evidenceCount": evidence_count,
        "warnings": warnings,
        "updatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }


def gate(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    name: str = "dc-validator",
    timeout_ms: int = 120_000,
    batches_dir: str | None = None,
) -> dict[str, Any]:
    root, _, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    return runner.run_gate(root, batch_dir, name, timeout_ms)


def evidence(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    limit: int = 20,
    batches_dir: str | None = None,
) -> list[dict[str, Any]]:
    _, _, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    return evidence_store.read(batch_dir, limit)


def ocr_quality(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    runs: list[str] | None = None,
    adjudication: str = "",
    run_metrics: str = "",
    batches_dir: str | None = None,
) -> dict[str, Any]:
    _, _, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    report = ocr_quality_mod.analyze(
        evidence_store.read_all(batch_dir),
        runs=runs,
        adjudication_path=adjudication,
        run_metrics_path=run_metrics,
    )
    report["batch"] = batch_display(batch_dir.name)
    return report


def audit(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    phase: str = "all",
    timeout_ms: int = 120_000,
    batches_dir: str | None = None,
) -> dict[str, Any]:
    root, _, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    return runner.run_audit(root, batch_dir, phase, timeout_ms)


def append_evidence(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    record: dict[str, Any] | None = None,
    batches_dir: str | None = None,
) -> dict[str, Any]:
    _, _, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    if not isinstance(record, dict):
        raise SpecError("EVIDENCE_WRITE_FAILED", "record must be a JSON object")
    return evidence_store.append(batch_dir, record)


def record_evidence(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    summary: str = "",
    kind: str = "agent.step",
    tool: str = "spec_record_evidence",
    status: str = "ok",
    files: list[str] | None = None,
    batches_dir: str | None = None,
) -> dict[str, Any]:
    _, _, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    text = summary.strip() if isinstance(summary, str) else ""
    if not text:
        raise SpecError("MCP_INVALID_INPUT", "summary is required")
    if kind not in EVIDENCE_KINDS:
        raise SpecError("MCP_INVALID_INPUT", f"invalid kind: {kind}")
    if status not in EVIDENCE_STATUSES:
        raise SpecError("MCP_INVALID_INPUT", f"invalid status: {status}")
    if not isinstance(tool, str) or not tool.strip():
        raise SpecError("MCP_INVALID_INPUT", "tool is required")
    if files is not None and (
        not isinstance(files, list) or not all(isinstance(item, str) for item in files)
    ):
        raise SpecError("MCP_INVALID_INPUT", "files must be a list of strings")
    current, _ = parse_step(batch_dir)
    record = {
        "batch": batch_display(batch_dir.name),
        "step": current,
        "kind": kind,
        "tool": tool.strip()[:64],
        "status": status,
        "summary": text,
        "files": files or [],
    }
    stored = evidence_store.append(batch_dir, record)
    count, _, _ = _count_evidence(batch_dir)
    return {
        "ok": True,
        "id": stored["id"],
        "path": stored["path"],
        "batch": record["batch"],
        "step": current,
        "evidenceCount": count,
        "record": stored.get("record"),
    }


def import_rpc_evidence(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    path: str = "",
    station: str | None = None,
    batches_dir: str | None = None,
) -> dict[str, Any]:
    _, _, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    text = path.strip() if isinstance(path, str) else ""
    if not text:
        raise SpecError("MCP_INVALID_INPUT", "path is required")
    if station is not None and (not isinstance(station, str) or not station.strip()):
        raise SpecError("MCP_INVALID_INPUT", "station must be a non-empty string")
    target = Path(text).expanduser().resolve()
    runs = rpc_evidence_mapper.discover_runs(target)
    current, _ = parse_step(batch_dir)
    label = batch_display(batch_dir.name)
    records: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    imported = 0
    skipped = 0
    for run_dir in runs:
        try:
            record = rpc_evidence_mapper.map_run(
                run_dir, batch=label, step=current, station=station
            )
            stored = evidence_store.append_unique(
                batch_dir, record, key="runId", value=record["runId"]
            )
        except SpecError as exc:
            errors.append({"runDir": run_dir.name, "code": exc.code, "message": exc.message})
            continue
        duplicate = bool(stored.get("duplicate"))
        if duplicate:
            skipped += 1
        else:
            imported += 1
        saved = stored.get("record") if isinstance(stored.get("record"), dict) else {}
        records.append(
            {
                "runId": saved.get("runId", record["runId"]),
                "id": stored.get("id"),
                "status": saved.get("status", record["status"]),
                "station": saved.get("station", record["station"]),
                "stationSource": saved.get("stationSource", "unknown"),
                "duplicate": duplicate,
            }
        )
    count, _, _ = _count_evidence(batch_dir)
    return {
        "ok": not errors,
        "batch": label,
        "step": current,
        "path": str(target),
        "imported": imported,
        "skipped": skipped,
        "failed": len(errors),
        "evidenceCount": count,
        "records": records,
        "errors": errors,
    }


def import_ocr_evidence(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    path: str = "",
    batches_dir: str | None = None,
) -> dict[str, Any]:
    _, _, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    text = path.strip() if isinstance(path, str) else ""
    if not text:
        raise SpecError("MCP_INVALID_INPUT", "path is required")
    target = Path(text).expanduser().resolve()
    outputs = ocr_evidence_mapper.discover_outputs(target)
    current, _ = parse_step(batch_dir)
    label = batch_display(batch_dir.name)
    records: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    imported = 0
    skipped = 0
    for output in outputs:
        try:
            record = ocr_evidence_mapper.map_output(output, batch=label, step=current)
            stored = evidence_store.append_unique(
                batch_dir, record, key="runId", value=record["runId"]
            )
        except SpecError as exc:
            errors.append({"file": output.name, "code": exc.code, "message": exc.message})
            continue
        duplicate = bool(stored.get("duplicate"))
        if duplicate:
            skipped += 1
        else:
            imported += 1
        records.append(
            {
                "runId": record["runId"],
                "id": stored.get("id"),
                "status": record["status"],
                "ocrStatus": record["ocrStatus"],
                "duplicate": duplicate,
            }
        )
    count, _, _ = _count_evidence(batch_dir)
    return {
        "ok": not errors,
        "batch": label,
        "step": current,
        "path": str(target),
        "imported": imported,
        "skipped": skipped,
        "failed": len(errors),
        "evidenceCount": count,
        "records": records,
        "errors": errors,
    }

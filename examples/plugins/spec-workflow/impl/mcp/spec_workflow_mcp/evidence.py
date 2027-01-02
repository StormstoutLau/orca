from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from filelock import FileLock, Timeout

from .errors import SpecError

REQUIRED = ("batch", "step", "kind", "tool", "status", "summary")
SECRET_RE = re.compile(r"(?i)(api[_-]?key|token|password|secret)\s*[:=]\s*\S+")
MAX_RECORD_BYTES = 64 * 1024
MAX_SUMMARY = 500
MAX_FILES = 50


def redact(text: str) -> str:
    return SECRET_RE.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _record_path(batch_dir: Path) -> Path:
    return batch_dir / "evidence" / "agent-tool.jsonl"


def _prepare(record: dict[str, Any]) -> tuple[dict[str, Any], str]:
    missing = [key for key in REQUIRED if not record.get(key) and record.get(key) != 0]
    if missing:
        raise SpecError("EVIDENCE_WRITE_FAILED", f"record missing: {', '.join(missing)}")

    row: dict[str, Any] = {
        "schemaVersion": 1,
        "id": f"ev-{uuid.uuid4().hex[:12]}",
        "ts": _now(),
        **record,
    }
    row["summary"] = redact(str(row["summary"]))[:MAX_SUMMARY]
    if isinstance(row.get("files"), list):
        row["files"] = [str(item) for item in row["files"][:MAX_FILES]]

    text = json.dumps(row, ensure_ascii=False, separators=(",", ":"))
    if len(text.encode("utf-8")) > MAX_RECORD_BYTES:
        row["files"] = []
        row["truncated"] = True
        row["summary"] = row["summary"][:200]
        text = json.dumps(row, ensure_ascii=False, separators=(",", ":"))
    if len(text.encode("utf-8")) > MAX_RECORD_BYTES:
        raise SpecError("MCP_OUTPUT_TOO_LARGE", "evidence record exceeds 64KB")
    return row, text


def _write(target: Path, text: str) -> None:
    with open(target, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def _find_existing(target: Path, key: str, value: str) -> dict[str, Any] | None:
    if not target.is_file():
        return None
    try:
        text = target.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise SpecError("EVIDENCE_READ_FAILED", str(exc)) from exc
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(row, dict) and row.get(key) == value:
            return row
    return None


def append(batch_dir: Path, record: dict[str, Any]) -> dict[str, Any]:
    row, text = _prepare(record)
    target = _record_path(batch_dir)
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with FileLock(f"{target}.lock", timeout=2):
            _write(target, text)
    except (OSError, Timeout) as exc:
        raise SpecError("EVIDENCE_WRITE_FAILED", str(exc)) from exc
    return {"ok": True, "id": row["id"], "path": str(target), "record": row}


def append_unique(
    batch_dir: Path, record: dict[str, Any], *, key: str, value: str
) -> dict[str, Any]:
    row, text = _prepare(record)
    target = _record_path(batch_dir)
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        with FileLock(f"{target}.lock", timeout=2):
            existing = _find_existing(target, key, value)
            if existing is not None:
                return {
                    "ok": True,
                    "id": existing.get("id"),
                    "path": str(target),
                    "record": existing,
                    "duplicate": True,
                }
            _write(target, text)
    except (OSError, Timeout) as exc:
        raise SpecError("EVIDENCE_WRITE_FAILED", str(exc)) from exc
    return {
        "ok": True,
        "id": row["id"],
        "path": str(target),
        "record": row,
        "duplicate": False,
    }


def read_report(batch_dir: Path, limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 100))
    target = _record_path(batch_dir)
    if not target.is_file():
        return {"rows": [], "badLines": 0}
    try:
        text = target.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise SpecError("EVIDENCE_READ_FAILED", str(exc)) from exc
    rows: list[dict[str, Any]] = []
    bad = 0
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            bad += 1
            continue
        if isinstance(value, dict):
            rows.append(value)
        else:
            bad += 1
    return {"rows": rows[-limit:], "badLines": bad}


def read(batch_dir: Path, limit: int = 20) -> list[dict[str, Any]]:
    return read_report(batch_dir, limit)["rows"]


def read_all(batch_dir: Path) -> list[dict[str, Any]]:
    target = _record_path(batch_dir)
    if not target.is_file():
        return []
    try:
        text = target.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise SpecError("EVIDENCE_READ_FAILED", str(exc)) from exc
    rows: list[dict[str, Any]] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            rows.append(value)
    return rows

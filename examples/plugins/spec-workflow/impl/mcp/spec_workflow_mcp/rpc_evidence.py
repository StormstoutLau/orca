from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .errors import SpecError

KIND = "cluster.task"
TOOL = "rpc.agent-cli"
RUN_FILE = ".agent-run.json"
MAX_RUN_BYTES = 512 * 1024
MAX_STATION = 32
MAX_HOST = 128
MAX_INSTANCE = 128
MAX_TRACE = 128


def discover_runs(path: Path) -> list[Path]:
    target = path.expanduser()
    if target.is_file():
        if target.name != RUN_FILE:
            raise SpecError("RPC_RUN_NOT_FOUND", f"not an {RUN_FILE} file: {target}")
        return [target.parent]
    if not target.is_dir():
        raise SpecError("RPC_RUN_NOT_FOUND", f"run path not found: {target}")
    if (target / RUN_FILE).is_file():
        return [target]
    runs = sorted(
        (item for item in target.iterdir() if item.is_dir() and (item / RUN_FILE).is_file()),
        key=lambda item: item.name,
    )
    if not runs:
        raise SpecError("RPC_RUN_NOT_FOUND", f"no {RUN_FILE} under: {target}")
    return runs


def read_run(run_dir: Path) -> dict[str, Any]:
    target = run_dir / RUN_FILE
    if not target.is_file():
        raise SpecError("RPC_RUN_NOT_FOUND", f"{RUN_FILE} not found in: {run_dir}")
    try:
        if target.stat().st_size > MAX_RUN_BYTES:
            raise SpecError("RPC_RUN_INVALID", f"{RUN_FILE} exceeds {MAX_RUN_BYTES} bytes")
        data = json.loads(target.read_text(encoding="utf-8-sig"))
    except SpecError:
        raise
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SpecError("RPC_RUN_INVALID", f"invalid {RUN_FILE}: {exc}") from exc
    if not isinstance(data, dict):
        raise SpecError("RPC_RUN_INVALID", f"{RUN_FILE} must be a JSON object")
    return data


def _station(data: dict[str, Any], explicit: str | None) -> tuple[str, str]:
    snapshot = data.get("loaded_snapshot")
    if isinstance(snapshot, dict):
        value = str(snapshot.get("station") or "").strip()
        if value:
            return value[:MAX_STATION], "loaded_snapshot"
    pick = data.get("egress_pick")
    if isinstance(pick, dict):
        for key in ("chosen", "route_station"):
            value = str(pick.get(key) or "").strip()
            if value:
                return value[:MAX_STATION], "egress_pick"
    if explicit:
        value = explicit.strip()
        if value:
            return value[:MAX_STATION], "explicit"
    return "unknown", "unknown"


def _text(data: dict[str, Any], key: str, limit: int) -> str:
    value = data.get(key)
    if not isinstance(value, str):
        return ""
    return value.strip()[:limit]


def _attribution(data: dict[str, Any]) -> tuple[str, str, str]:
    host = _text(data, "exec_host", MAX_HOST) or "unknown"
    instance = (
        _text(data, "instance_id", MAX_INSTANCE)
        or _text(data, "session_id", MAX_INSTANCE)
        or "unknown"
    )
    trace = _text(data, "trace_id", MAX_TRACE) or "unknown"
    return host, instance, trace


def _artifact_files(run_dir: Path, data: dict[str, Any]) -> list[str]:
    names: list[str] = []
    manifest = data.get("evidence_manifest")
    subjects = manifest.get("subjects") if isinstance(manifest, dict) else None
    if isinstance(subjects, list):
        for item in subjects:
            if not isinstance(item, dict) or item.get("ephemeral") is True:
                continue
            name = str(item.get("path") or "").strip()
            if not name or "/" in name or "\\" in name or name.startswith("."):
                continue
            if name not in names and (run_dir / name).is_file():
                names.append(name)
    if RUN_FILE not in names:
        names.append(RUN_FILE)
    prefix = f"{run_dir.parent.name}/{run_dir.name}"
    return [f"{prefix}/{name}" for name in names]


def map_run(
    run_dir: Path, *, batch: str, step: int, station: str | None = None
) -> dict[str, Any]:
    data = read_run(run_dir)
    run_status = str(data.get("status") or "").strip()
    model = str(data.get("model") or "").strip()
    digest = str(data.get("content_digest") or "").strip()
    missing = [
        name
        for name, value in (
            ("status", run_status),
            ("model", model),
            ("content_digest", digest),
        )
        if not value
    ]
    if missing:
        raise SpecError("RPC_RUN_INVALID", f"run record missing: {', '.join(missing)}")

    run_id = str(data.get("task_id") or "").strip() or run_dir.name
    accept = data.get("accept")
    accept_passed = accept.get("passed") if isinstance(accept, dict) else None
    ok = run_status == "completed" and accept_passed is not False
    station_value, station_source = _station(data, station)
    host, instance, trace_id = _attribution(data)

    parts = [f"RPC {run_status} {run_id}"]
    exit_code = data.get("exit_code")
    if isinstance(exit_code, int) and not isinstance(exit_code, bool):
        parts.append(f"exit={exit_code}")
    if accept_passed is not None:
        parts.append(f"accept={'passed' if accept_passed else 'failed'}")
    run_s = data.get("run_s")
    if isinstance(run_s, (int, float)) and not isinstance(run_s, bool):
        parts.append(f"run_s={run_s}")
    parts.append(f"model={model}")
    parts.append(f"station={station_value}")

    return {
        "batch": batch,
        "step": step,
        "kind": KIND,
        "tool": TOOL,
        "status": "ok" if ok else "failed",
        "summary": ", ".join(parts),
        "files": _artifact_files(run_dir, data),
        "runId": run_id,
        "station": station_value,
        "stationSource": station_source,
        "host": host,
        "instance": instance,
        "traceId": trace_id,
        "model": model,
        "digest": digest,
    }

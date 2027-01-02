from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .errors import SpecError
from .evidence import redact

KIND = "ocr.review"
TOOL = "ocr.review"
MAX_FILE_BYTES = 512 * 1024
MAX_FINDINGS = 20
MAX_FILES = 50
MAX_WARNINGS = 10
MAX_PATH = 260
MAX_TEXT = 128
MAX_MESSAGE = 200
SUFFIXES = {".json", ".sarif"}
OK_STATUSES = {"success", "complete", "skipped", "completed_with_warnings"}
SARIF_SEVERITY = {"error": "high", "warning": "medium", "note": "low"}
SEVERITY_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1}
FINGERPRINT_KEY = "ocrFinding/v1"


def discover_outputs(path: Path) -> list[Path]:
    target = path.expanduser()
    if target.is_file():
        if target.suffix.lower() not in SUFFIXES:
            raise SpecError("OCR_RUN_NOT_FOUND", f"not a .json/.sarif OCR output: {target}")
        return [target]
    if not target.is_dir():
        raise SpecError("OCR_RUN_NOT_FOUND", f"OCR output path not found: {target}")
    try:
        files = sorted(
            (
                item
                for item in target.iterdir()
                if item.is_file()
                and not item.name.startswith(".")
                and item.suffix.lower() in SUFFIXES
            ),
            key=lambda item: item.name,
        )
    except OSError as exc:
        raise SpecError("OCR_RUN_INVALID", f"cannot read OCR output directory {target}: {exc}") from exc
    if not files:
        raise SpecError("OCR_RUN_NOT_FOUND", f"no .json/.sarif OCR outputs under: {target}")
    return files


def read_output(path: Path) -> tuple[dict[str, Any], bytes]:
    if not path.is_file():
        raise SpecError("OCR_RUN_NOT_FOUND", f"OCR output not found: {path}")
    try:
        if path.stat().st_size > MAX_FILE_BYTES:
            raise SpecError("OCR_RUN_INVALID", f"{path.name} exceeds {MAX_FILE_BYTES} bytes")
        raw = path.read_bytes()
        data = json.loads(raw.decode("utf-8-sig"))
    except SpecError:
        raise
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SpecError("OCR_RUN_INVALID", f"invalid OCR output {path.name}: {exc}") from exc
    if not isinstance(data, dict):
        raise SpecError("OCR_RUN_INVALID", f"{path.name} must be a JSON object")
    return data, raw


def _int(value: Any) -> int:
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    return 0


def _text(value: Any, limit: int) -> str:
    return value.strip()[:limit] if isinstance(value, str) else ""


def _clean(value: Any, limit: int) -> str:
    return redact(value.strip())[:limit] if isinstance(value, str) else ""


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _finding_json(comment: Any) -> dict[str, Any] | None:
    if not isinstance(comment, dict):
        return None
    path = _text(comment.get("path"), MAX_PATH)
    category = _text(comment.get("category"), MAX_TEXT) or "other"
    severity = _text(comment.get("severity"), MAX_TEXT).lower() or "unknown"
    start = _int(comment.get("start_line"))
    end = _int(comment.get("end_line"))
    content = comment.get("content") if isinstance(comment.get("content"), str) else ""
    return {
        "path": path,
        "startLine": start,
        "endLine": end,
        "category": category,
        "severity": severity,
        "message": _clean(content, MAX_MESSAGE),
        "fingerprint": _sha(f"{path}|{start}|{end}|{category}|{content}"),
    }


def _finding_sarif(result: Any) -> dict[str, Any] | None:
    if not isinstance(result, dict):
        return None
    path = ""
    start = 0
    end = 0
    locations = result.get("locations")
    if isinstance(locations, list) and locations and isinstance(locations[0], dict):
        physical = locations[0].get("physicalLocation")
        if isinstance(physical, dict):
            artifact = physical.get("artifactLocation")
            if isinstance(artifact, dict):
                path = _text(artifact.get("uri"), MAX_PATH)
            region = physical.get("region")
            if isinstance(region, dict):
                start = _int(region.get("startLine")) or 1
                end = _int(region.get("endLine")) or start
    category = _text(result.get("ruleId"), MAX_TEXT) or "other"
    level = _text(result.get("level"), MAX_TEXT).lower()
    severity = SARIF_SEVERITY.get(level or "warning", "unknown")
    message_obj = result.get("message")
    text = message_obj.get("text") if isinstance(message_obj, dict) else ""
    content = text if isinstance(text, str) else ""
    prints = result.get("partialFingerprints")
    fingerprint = ""
    if isinstance(prints, dict):
        fingerprint = _clean(prints.get(FINGERPRINT_KEY), 80)
    if not fingerprint:
        fingerprint = _sha(f"{path}|{start}|{end}|{category}|{content}")
    return {
        "path": path,
        "startLine": start,
        "endLine": end,
        "category": category,
        "severity": severity,
        "message": _clean(content, MAX_MESSAGE),
        "fingerprint": fingerprint,
    }


def _files(findings: list[dict[str, Any]]) -> list[str]:
    names: list[str] = []
    for item in findings:
        path = item["path"]
        if path and path not in names:
            names.append(path)
            if len(names) >= MAX_FILES:
                break
    return names


def _build(
    *,
    batch: str,
    step: int,
    raw_status: str,
    normalized: str,
    digest: str,
    run_id: str,
    model: str,
    provider: str,
    trace_id: str,
    session_id: str,
    findings: list[dict[str, Any]],
    files: list[str],
    usage: dict[str, Any],
    budget_exceeded: bool,
    warnings: list[str],
    warning_count: int,
) -> dict[str, Any]:
    max_severity = "none"
    best = 0
    for item in findings:
        rank = SEVERITY_RANK.get(item["severity"], 0)
        if rank > best:
            best = rank
            max_severity = item["severity"]
    parts = [
        f"OCR {raw_status} {run_id}",
        f"findings={len(findings)}",
        f"max={max_severity}",
        f"files={len(files)}",
        f"model={model}",
        f"provider={provider}",
    ]
    if warning_count:
        parts.append(f"warnings={warning_count}")
    if budget_exceeded:
        parts.append("budget=exceeded")
    record: dict[str, Any] = {
        "batch": batch,
        "step": step,
        "kind": KIND,
        "tool": TOOL,
        "status": normalized,
        "summary": ", ".join(parts),
        "files": files[:MAX_FILES],
        "runId": run_id,
        "digest": digest,
        "ocrStatus": raw_status,
        "model": model,
        "provider": provider,
        "traceId": trace_id,
        "sessionId": session_id,
        "findingCount": len(findings),
        "findings": findings[:MAX_FINDINGS],
        "disposition": "unrecorded",
    }
    if usage:
        record["usage"] = usage
    if budget_exceeded:
        record["budgetExceeded"] = True
    if warnings:
        record["warnings"] = warnings[:MAX_WARNINGS]
    return record


def _map_json(data: dict[str, Any], *, batch: str, step: int, digest: str) -> dict[str, Any]:
    manifest = data.get("manifest") if isinstance(data.get("manifest"), dict) else {}
    raw_status = _text(data.get("status"), 64) or _text(manifest.get("terminal_state"), 64)
    if not raw_status:
        raise SpecError("OCR_RUN_INVALID", "OCR JSON output missing status")
    comments = data.get("comments")
    if comments is None:
        comments = []
    if not isinstance(comments, list):
        raise SpecError("OCR_RUN_INVALID", "OCR JSON comments must be a list")
    llm = data.get("llm") if isinstance(data.get("llm"), dict) else {}
    model = _text(llm.get("model"), 128) or "unknown"
    provider = _text(llm.get("provider"), 64) or "unknown"
    raw_trace = _text(data.get("trace_id"), 128)
    trace_id = raw_trace or "unknown"
    session_id = _text(data.get("session_id"), 128) or "unknown"
    run_id = raw_trace or f"ocr-{digest[7:23]}"
    findings = [item for item in (_finding_json(comment) for comment in comments) if item is not None]
    usage: dict[str, Any] = {}
    budget_exceeded = False
    summary = data.get("summary")
    if isinstance(summary, dict):
        for source, target in (
            ("files_reviewed", "filesReviewed"),
            ("comments", "comments"),
            ("total_tokens", "totalTokens"),
            ("input_tokens", "inputTokens"),
            ("output_tokens", "outputTokens"),
            ("cache_read_tokens", "cacheReadTokens"),
            ("cache_write_tokens", "cacheWriteTokens"),
        ):
            value = summary.get(source)
            if isinstance(value, int) and not isinstance(value, bool):
                usage[target] = value
        elapsed = _text(summary.get("elapsed"), 32)
        if elapsed:
            usage["elapsed"] = elapsed
        budget_exceeded = summary.get("budget_exceeded") is True
    warnings: list[str] = []
    raw_warnings = data.get("warnings")
    if isinstance(raw_warnings, list):
        for warning in raw_warnings:
            if isinstance(warning, dict):
                message = _clean(warning.get("message"), MAX_MESSAGE)
                file_name = _text(warning.get("file"), MAX_PATH)
                text = f"{file_name}: {message}" if file_name and message else message or file_name
            else:
                text = _clean(warning, MAX_MESSAGE)
            if text:
                warnings.append(text)
    return _build(
        batch=batch,
        step=step,
        raw_status=raw_status,
        normalized="ok" if raw_status in OK_STATUSES else "failed",
        digest=digest,
        run_id=run_id,
        model=model,
        provider=provider,
        trace_id=trace_id,
        session_id=session_id,
        findings=findings,
        files=_files(findings),
        usage=usage,
        budget_exceeded=budget_exceeded,
        warnings=warnings,
        warning_count=len(warnings),
    )


def _map_sarif(data: dict[str, Any], *, batch: str, step: int, digest: str) -> dict[str, Any]:
    version = _text(data.get("version"), 32)
    if version != "2.1.0":
        raise SpecError("OCR_RUN_INVALID", f"unsupported SARIF version: {version or 'missing'}")
    runs = data.get("runs")
    if not isinstance(runs, list) or not runs or not all(isinstance(run, dict) for run in runs):
        raise SpecError("OCR_RUN_INVALID", "SARIF runs must be a non-empty list of objects")
    findings: list[dict[str, Any]] = []
    successful = True
    warnings: list[str] = []
    for run in runs:
        results = run.get("results")
        if results is None:
            results = []
        if not isinstance(results, list):
            raise SpecError("OCR_RUN_INVALID", "SARIF results must be a list")
        findings.extend(
            item for item in (_finding_sarif(result) for result in results) if item is not None
        )
        invocations = run.get("invocations")
        invocation = (
            invocations[0]
            if isinstance(invocations, list) and invocations and isinstance(invocations[0], dict)
            else None
        )
        if invocation is None:
            successful = False
            continue
        if invocation.get("executionSuccessful") is not True:
            successful = False
        notifications = invocation.get("toolExecutionNotifications")
        if isinstance(notifications, list):
            for notification in notifications:
                if not isinstance(notification, dict):
                    continue
                message = notification.get("message")
                text = message.get("text") if isinstance(message, dict) else ""
                cleaned = _clean(text, MAX_MESSAGE)
                if cleaned:
                    warnings.append(cleaned)
    raw_status = "success" if successful else "failed"
    return _build(
        batch=batch,
        step=step,
        raw_status=raw_status,
        normalized="ok" if successful else "failed",
        digest=digest,
        run_id=f"ocr-{digest[7:23]}",
        model="unknown",
        provider="unknown",
        trace_id="unknown",
        session_id="unknown",
        findings=findings,
        files=_files(findings),
        usage={},
        budget_exceeded=False,
        warnings=warnings,
        warning_count=len(warnings),
    )


def map_output(path: Path, *, batch: str, step: int) -> dict[str, Any]:
    data, raw = read_output(path)
    digest = "sha256:" + hashlib.sha256(raw).hexdigest()
    if "runs" in data:
        return _map_sarif(data, batch=batch, step=step, digest=digest)
    if "status" in data or "manifest" in data or "comments" in data:
        return _map_json(data, batch=batch, step=step, digest=digest)
    raise SpecError("OCR_RUN_INVALID", f"unrecognized OCR output: {path.name}")

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .errors import SpecError
from .ocr_evidence import SEVERITY_RANK

SERIOUS_RANK = 2
DISPOSITIONS = {"acted", "ignored", "unknown"}
_ELAPSED_RE = re.compile(r"^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$")


def _read_json(path: str, label: str) -> Any:
    target = Path(path).expanduser()
    if not target.is_file():
        raise SpecError("OCR_QUALITY_INVALID", f"{label} not found: {target}")
    try:
        return json.loads(target.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SpecError("OCR_QUALITY_INVALID", f"invalid {label} {target.name}: {exc}") from exc


def _line(value: Any) -> int:
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    return 0


def _overlaps(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    if a_end == 0 and b_end == 0:
        return False
    return a_start <= b_end and b_start <= a_end


def _rank(severity: str) -> int:
    return SEVERITY_RANK.get(severity, 0)


def _ratio(numerator: int, denominator: int) -> float | None:
    return round(numerator / denominator, 4) if denominator else None


def _parse_elapsed(text: Any) -> float | None:
    if not isinstance(text, str):
        return None
    match = _ELAPSED_RE.fullmatch(text.strip())
    if not match or not any(match.groups()):
        return None
    hours, minutes, seconds = (int(part or 0) for part in match.groups())
    return float(hours * 3600 + minutes * 60 + seconds)


def _load_adjudication(path: str) -> list[dict[str, Any]]:
    if not path or not path.strip():
        return []
    data = _read_json(path.strip(), "adjudication file")
    if not isinstance(data, dict) or not isinstance(data.get("findings"), list):
        raise SpecError("OCR_QUALITY_INVALID", "adjudication file must have findings list")
    entries: list[dict[str, Any]] = []
    for index, raw in enumerate(data["findings"]):
        if not isinstance(raw, dict):
            raise SpecError("OCR_QUALITY_INVALID", f"adjudication findings[{index}] must be object")
        target_path = raw.get("path")
        line = raw.get("line")
        confirmed = raw.get("confirmed")
        disposition = raw.get("disposition", "unknown")
        if not isinstance(target_path, str) or not target_path.strip():
            raise SpecError("OCR_QUALITY_INVALID", f"adjudication findings[{index}] missing path")
        if not isinstance(line, int) or isinstance(line, bool) or line < 0:
            raise SpecError("OCR_QUALITY_INVALID", f"adjudication findings[{index}] invalid line")
        if not isinstance(confirmed, bool):
            raise SpecError("OCR_QUALITY_INVALID", f"adjudication findings[{index}] invalid confirmed")
        if disposition not in DISPOSITIONS:
            raise SpecError(
                "OCR_QUALITY_INVALID", f"adjudication findings[{index}] invalid disposition"
            )
        entries.append(
            {
                "id": str(raw.get("id") or ""),
                "path": target_path.strip(),
                "line": line,
                "confirmed": confirmed,
                "disposition": disposition,
                "note": str(raw.get("note") or ""),
            }
        )
    return entries


def _load_run_metrics(path: str) -> dict[str, dict[str, Any]]:
    if not path or not path.strip():
        return {}
    data = _read_json(path.strip(), "run metrics file")
    if not isinstance(data, dict):
        raise SpecError("OCR_QUALITY_INVALID", "run metrics file must be an object")
    metrics: dict[str, dict[str, Any]] = {}
    for run_id, raw in data.items():
        if not isinstance(raw, dict):
            raise SpecError("OCR_QUALITY_INVALID", f"run metrics for {run_id} must be object")
        tokens = raw.get("tokens")
        duration = raw.get("durationSeconds")
        if tokens is not None and (
            not isinstance(tokens, int) or isinstance(tokens, bool) or tokens < 0
        ):
            raise SpecError("OCR_QUALITY_INVALID", f"run metrics for {run_id} invalid tokens")
        if duration is not None and (
            not isinstance(duration, (int, float))
            or isinstance(duration, bool)
            or duration < 0
        ):
            raise SpecError("OCR_QUALITY_INVALID", f"run metrics for {run_id} invalid durationSeconds")
        metrics[str(run_id)] = {
            "tokens": tokens,
            "durationSeconds": float(duration) if duration is not None else None,
            "label": str(raw.get("label") or ""),
        }
    return metrics


def _select_runs(rows: list[dict[str, Any]], runs: list[str] | None) -> list[dict[str, Any]]:
    ocr_rows = [
        row for row in rows if isinstance(row, dict) and row.get("kind") == "ocr.review"
    ]
    if not ocr_rows:
        raise SpecError("OCR_RUN_NOT_FOUND", "no ocr.review evidence rows")
    if not runs:
        return ocr_rows
    by_run = {str(row.get("runId")): row for row in ocr_rows}
    selected: list[dict[str, Any]] = []
    for run_id in runs:
        row = by_run.get(run_id)
        if row is None:
            raise SpecError("OCR_RUN_NOT_FOUND", f"OCR evidence run not found: {run_id}")
        selected.append(row)
    return selected


def _cluster(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    clusters: list[dict[str, Any]] = []
    for run in runs:
        run_id = run["runId"]
        for finding in run["findings"]:
            if not isinstance(finding, dict):
                continue
            path = str(finding.get("path") or "")
            category = str(finding.get("category") or "other")
            start = _line(finding.get("startLine"))
            end = _line(finding.get("endLine")) or start
            severity = str(finding.get("severity") or "unknown").lower()
            fingerprint = str(finding.get("fingerprint") or "")
            message = str(finding.get("message") or "")
            member = {
                "runId": run_id,
                "startLine": start,
                "endLine": end,
                "severity": severity,
                "fingerprint": fingerprint,
                "message": message,
            }
            matches = [
                index
                for index, cluster in enumerate(clusters)
                if _matches(cluster, path, category, start, end, fingerprint)
            ]
            if not matches:
                clusters.append(_new_cluster(path, category, member))
                continue
            target = clusters[matches[0]]
            for index in reversed(matches[1:]):
                other = clusters.pop(index)
                _merge(target, other)
            _append(target, member)
    clusters.sort(key=lambda item: (item["path"], item["startLine"], item["endLine"], item["category"]))
    for cluster in clusters:
        key = f"{cluster['path']}|{cluster['category']}|{cluster['startLine']}|{cluster['endLine']}"
        cluster["id"] = "u-" + hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]
        cluster["severity"] = _max_severity(cluster["members"])
        cluster["confirmed"] = False
        cluster["disposition"] = "unknown"
        cluster["adjudicationId"] = ""
        cluster["note"] = ""
        cluster["sampleMessage"] = cluster["members"][0]["message"][:200]
    return clusters


def _new_cluster(path: str, category: str, member: dict[str, Any]) -> dict[str, Any]:
    return {
        "path": path,
        "category": category,
        "startLine": member["startLine"],
        "endLine": member["endLine"],
        "members": [member],
        "fingerprints": {member["fingerprint"]} if member["fingerprint"] else set(),
    }


def _append(cluster: dict[str, Any], member: dict[str, Any]) -> None:
    cluster["members"].append(member)
    cluster["startLine"] = min(cluster["startLine"], member["startLine"])
    cluster["endLine"] = max(cluster["endLine"], member["endLine"])
    if member["fingerprint"]:
        cluster["fingerprints"].add(member["fingerprint"])


def _merge(target: dict[str, Any], other: dict[str, Any]) -> None:
    for member in other["members"]:
        _append(target, member)


def _matches(
    cluster: dict[str, Any], path: str, category: str, start: int, end: int, fingerprint: str
) -> bool:
    if cluster["path"] != path:
        return False
    if fingerprint and fingerprint in cluster["fingerprints"]:
        return True
    if cluster["category"] != category:
        return False
    return _overlaps(start, end, cluster["startLine"], cluster["endLine"])


def _max_severity(members: list[dict[str, Any]]) -> str:
    best = "unknown"
    best_rank = 0
    for member in members:
        rank = _rank(member["severity"])
        if rank > best_rank:
            best_rank = rank
            best = member["severity"]
    return best


def _matches_anchor(cluster: dict[str, Any], entry: dict[str, Any]) -> bool:
    if cluster["path"] != entry["path"]:
        return False
    line = entry["line"]
    return any(member["startLine"] <= line <= member["endLine"] for member in cluster["members"])


def _apply_adjudication(
    clusters: list[dict[str, Any]], entries: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    unmatched: list[dict[str, Any]] = []
    for entry in entries:
        matched = [cluster for cluster in clusters if _matches_anchor(cluster, entry)]
        if len(matched) != 1:
            reason = "no-match" if not matched else "ambiguous"
            unmatched.append({**entry, "reason": reason})
            continue
        cluster = matched[0]
        if cluster["adjudicationId"]:
            unmatched.append({**entry, "reason": "duplicate"})
            continue
        cluster["adjudicationId"] = entry["id"]
        cluster["confirmed"] = entry["confirmed"]
        cluster["disposition"] = entry["disposition"]
        cluster["note"] = entry["note"]
    return unmatched


def _run_metrics_for(
    row: dict[str, Any], metrics: dict[str, dict[str, Any]]
) -> tuple[str, int | None, float | None]:
    run_id = str(row.get("runId"))
    entry = metrics.get(run_id, {})
    usage = row.get("usage") if isinstance(row.get("usage"), dict) else {}
    tokens = entry.get("tokens")
    if tokens is None:
        raw_tokens = usage.get("totalTokens")
        if isinstance(raw_tokens, int) and not isinstance(raw_tokens, bool):
            tokens = raw_tokens
    duration = entry.get("durationSeconds")
    if duration is None:
        duration = _parse_elapsed(usage.get("elapsed"))
    label = entry.get("label") or run_id
    return label, tokens, duration


def _cost(tokens: int | None, duration: float | None, count: int) -> tuple[float | None, float | None]:
    if count <= 0:
        return None, None
    token_cost = round(tokens / count, 1) if tokens is not None else None
    second_cost = round(duration / count, 1) if duration is not None else None
    return token_cost, second_cost


def analyze(
    rows: list[dict[str, Any]],
    *,
    runs: list[str] | None = None,
    adjudication_path: str = "",
    run_metrics_path: str = "",
) -> dict[str, Any]:
    selected_rows = _select_runs(rows, runs)
    metrics_map = _load_run_metrics(run_metrics_path)
    entries = _load_adjudication(adjudication_path)

    normalized: list[dict[str, Any]] = []
    warnings: list[str] = []
    for row in selected_rows:
        run_id = str(row.get("runId"))
        findings = row.get("findings") if isinstance(row.get("findings"), list) else []
        reported = row.get("findingCount")
        if isinstance(reported, int) and not isinstance(reported, bool) and reported > len(findings):
            warnings.append(f"{run_id}: findings truncated ({len(findings)}/{reported})")
        normalized.append(
            {
                "runId": run_id,
                "evidenceId": row.get("id"),
                "findings": findings,
                "findingCount": reported,
                "usage": row.get("usage") if isinstance(row.get("usage"), dict) else {},
                "raw": row,
            }
        )

    clusters = _cluster(normalized)
    unmatched = _apply_adjudication(clusters, entries)
    for entry in unmatched:
        warnings.append(
            f"adjudication {entry.get('id') or '?'} unmatched ({entry['reason']})"
        )
    unadjudicated = [cluster["id"] for cluster in clusters if not cluster["adjudicationId"]]
    if unadjudicated:
        warnings.append(f"unadjudicated clusters: {', '.join(unadjudicated)}")

    confirmed_clusters = [cluster for cluster in clusters if cluster["confirmed"]]
    confirmed_serious = [cluster for cluster in confirmed_clusters if _rank(cluster["severity"]) >= SERIOUS_RANK]
    serious_clusters = [cluster for cluster in clusters if _rank(cluster["severity"]) >= SERIOUS_RANK]
    acted_clusters = [cluster for cluster in clusters if cluster["disposition"] == "acted"]

    per_run: list[dict[str, Any]] = []
    for run in normalized:
        run_id = run["runId"]
        label, tokens, duration = _run_metrics_for(run["raw"], metrics_map)
        if tokens is None:
            warnings.append(f"{run_id}: missing run metrics (tokens)")
        if duration is None:
            warnings.append(f"{run_id}: missing run metrics (durationSeconds)")
        findings = [item for item in run["findings"] if isinstance(item, dict)]
        found_clusters: list[dict[str, Any]] = []
        for cluster in clusters:
            if any(member["runId"] == run_id for member in cluster["members"]):
                found_clusters.append(cluster)
        confirmed = 0
        confirmed_serious_count = 0
        acted = 0
        serious_count = 0
        for cluster in found_clusters:
            for member in cluster["members"]:
                if member["runId"] != run_id:
                    continue
                if _rank(member["severity"]) >= SERIOUS_RANK:
                    serious_count += 1
                    if cluster["confirmed"]:
                        confirmed_serious_count += 1
                if cluster["confirmed"]:
                    confirmed += 1
                if cluster["disposition"] == "acted":
                    acted += 1
        hit_confirmed = sum(1 for cluster in confirmed_clusters if cluster in found_clusters)
        hit_confirmed_serious = sum(
            1
            for cluster in confirmed_serious
            if cluster in found_clusters
            and any(
                member["runId"] == run_id and _rank(member["severity"]) >= SERIOUS_RANK
                for member in cluster["members"]
            )
        )
        token_cost, second_cost = _cost(tokens, duration, confirmed)
        serious_token_cost, serious_second_cost = _cost(
            tokens, duration, confirmed_serious_count
        )
        per_run.append(
            {
                "runId": run_id,
                "evidenceId": run.get("evidenceId"),
                "label": label,
                "findings": len(findings),
                "findingCount": run["findingCount"],
                "truncated": bool(
                    isinstance(run["findingCount"], int) and run["findingCount"] > len(findings)
                ),
                "confirmed": confirmed,
                "acted": acted,
                "seriousFindings": serious_count,
                "confirmedSerious": confirmed_serious_count,
                "precision": _ratio(confirmed, len(findings)),
                "seriousPrecision": _ratio(confirmed_serious_count, serious_count),
                "actionability": _ratio(acted, len(findings)),
                "recall": _ratio(hit_confirmed, len(confirmed_clusters)),
                "seriousRecall": _ratio(hit_confirmed_serious, len(confirmed_serious)),
                "tokens": tokens,
                "durationSeconds": duration,
                "tokensPerConfirmed": token_cost,
                "secondsPerConfirmed": second_cost,
                "tokensPerConfirmedSerious": serious_token_cost,
                "secondsPerConfirmedSerious": serious_second_cost,
                "clusters": [cluster["id"] for cluster in found_clusters],
            }
        )

    tokens_total = sum(item["tokens"] for item in per_run if item["tokens"] is not None)
    tokens_complete = all(item["tokens"] is not None for item in per_run)
    durations = [item["durationSeconds"] for item in per_run]
    duration_complete = all(value is not None for value in durations)
    duration_total = sum(value for value in durations if value is not None) if duration_complete else None
    union_token_cost, union_second_cost = _cost(
        tokens_total if tokens_complete else None,
        duration_total,
        len(confirmed_clusters),
    )
    union_serious_token_cost, union_serious_second_cost = _cost(
        tokens_total if tokens_complete else None,
        duration_total,
        len(confirmed_serious),
    )

    cluster_rows = []
    for cluster in clusters:
        cluster_rows.append(
            {
                "id": cluster["id"],
                "adjudicationId": cluster["adjudicationId"],
                "path": cluster["path"],
                "category": cluster["category"],
                "startLine": cluster["startLine"],
                "endLine": cluster["endLine"],
                "severity": cluster["severity"],
                "confirmed": cluster["confirmed"],
                "disposition": cluster["disposition"],
                "note": cluster["note"],
                "sampleMessage": cluster["sampleMessage"],
                "runs": sorted({member["runId"] for member in cluster["members"]}),
                "fingerprints": sorted(cluster["fingerprints"]),
                "occurrences": len(cluster["members"]),
            }
        )

    return {
        "ok": True,
        "runs": [run["runId"] for run in normalized],
        "clusters": cluster_rows,
        "metrics": {
            "runs": per_run,
            "union": {
                "runs": [run["runId"] for run in normalized],
                "clusters": len(clusters),
                "confirmed": len(confirmed_clusters),
                "acted": len(acted_clusters),
                "seriousClusters": len(serious_clusters),
                "confirmedSerious": len(confirmed_serious),
                "precision": _ratio(len(confirmed_clusters), len(clusters)),
                "seriousPrecision": _ratio(len(confirmed_serious), len(serious_clusters)),
                "actionability": _ratio(len(acted_clusters), len(clusters)),
                "recall": 1.0 if confirmed_clusters else None,
                "seriousRecall": 1.0 if confirmed_serious else None,
                "tokens": tokens_total if tokens_complete else None,
                "tokensComplete": tokens_complete,
                "durationSeconds": duration_total,
                "tokensPerConfirmed": union_token_cost,
                "secondsPerConfirmed": union_second_cost,
                "tokensPerConfirmedSerious": union_serious_token_cost,
                "secondsPerConfirmedSerious": union_serious_second_cost,
            },
        },
        "unmatchedAdjudication": unmatched,
        "unadjudicatedClusters": unadjudicated,
        "warnings": warnings,
    }

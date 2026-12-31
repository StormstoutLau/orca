from __future__ import annotations

import json
import os
import re
from pathlib import Path

from .errors import SpecError

DOC_NAMES = ("RESEARCH.md", "DESIGN.md", "IMPLEMENTATION.md", "CHECKLIST.md")
BATCH_DIR_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")
PID_RE = re.compile(r"^P-(\d{3})$", re.IGNORECASE)
PID_KEY_RE = re.compile(r"^p(\d{3})$")
DEVICE_NAMES = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {
    f"LPT{i}" for i in range(1, 10)
}


def config_path() -> Path:
    raw = os.environ.get("SPEC_WORKFLOW_CONFIG")
    if raw:
        return Path(raw).expanduser()
    if os.name == "nt":
        base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(base) / "orca-spec-workflow" / "config.json"
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "orca-spec-workflow" / "config.json"


def _config() -> dict:
    path = config_path()
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def strict_gate() -> bool:
    return _config().get("strictGate") is True


def resolve_root(explicit: str | None = None) -> Path:
    raw = explicit or os.environ.get("SPEC_ROOT") or _config().get("specRoot")
    if not raw:
        raise SpecError(
            "SPEC_ROOT_MISSING",
            f"SPEC_ROOT is not configured (config: {config_path()})",
        )
    root = Path(raw).expanduser().resolve()
    if not root.is_dir() or not (root / "SPEC_PROCESS.md").is_file():
        raise SpecError("SPEC_ROOT_MISSING", f"not a Spec root: {root}")
    return root


def resolve_batches_dir(root: Path, explicit: str | None = None) -> Path:
    raw = explicit or os.environ.get("SPEC_BATCHES_DIR") or _config().get("batchesDir")
    batches = Path(raw).expanduser().resolve() if raw else (root / "spec").resolve()
    if not batches.is_dir():
        raise SpecError("BATCH_NOT_FOUND", f"batches dir missing: {batches}")
    return batches


def normalize_batch_key(batch: str | None) -> str | None:
    if batch is None:
        return None
    text = batch.strip()
    if not text:
        return None
    match = PID_RE.match(text)
    if match:
        return f"p{match.group(1)}"
    return text.lower()


def _is_device_name(name: str) -> bool:
    return name.split(".", 1)[0].upper() in DEVICE_NAMES


def _assert_contained(candidate: Path, parent: Path) -> None:
    resolved = candidate.resolve()
    if not resolved.is_relative_to(parent.resolve()):
        raise SpecError("BATCH_NOT_FOUND", f"batch escapes batches dir: {candidate}")
    if _is_device_name(resolved.name):
        raise SpecError("BATCH_NOT_FOUND", f"device name refused: {resolved.name}")


def resolve_batch(
    root: Path,
    batches_dir: Path,
    batch: str | None = None,
    active: str | None = None,
) -> Path:
    key = (
        normalize_batch_key(batch)
        or normalize_batch_key(active)
        or normalize_batch_key(os.environ.get("SPEC_ACTIVE_BATCH"))
        or normalize_batch_key(_config().get("activeBatch"))
    )
    if key:
        pid = PID_KEY_RE.match(key)
        if pid:
            prefix = f"p{pid.group(1)}-"
            matches = [
                item
                for item in batches_dir.iterdir()
                if item.is_dir() and item.name.startswith(prefix)
            ]
            if not matches:
                raise SpecError("BATCH_NOT_FOUND", f"no batch for P-{pid.group(1)}")
            if len(matches) > 1:
                raise SpecError(
                    "BATCH_AMBIGUOUS",
                    f"P-{pid.group(1)} matches {len(matches)} batches",
                    {"matches": sorted(item.name for item in matches)},
                )
            candidate = matches[0]
        else:
            if not BATCH_DIR_RE.fullmatch(key) or _is_device_name(key):
                raise SpecError("BATCH_NOT_FOUND", f"invalid batch name: {key}")
            candidate = batches_dir / key
        _assert_contained(candidate, batches_dir)
        if not candidate.is_dir():
            raise SpecError("BATCH_NOT_FOUND", f"batch not found: {candidate.name}")
        return candidate.resolve()

    candidates: list[tuple[float, Path]] = []
    for item in batches_dir.iterdir():
        if not item.is_dir() or item.name.startswith("."):
            continue
        docs = [item / name for name in DOC_NAMES if (item / name).is_file()]
        if docs:
            candidates.append((max(doc.stat().st_mtime for doc in docs), item))
        if len(candidates) >= 200:
            break
    if not candidates:
        raise SpecError("BATCH_NOT_FOUND", f"no batches under {batches_dir}")
    candidates.sort(key=lambda pair: pair[0], reverse=True)
    return candidates[0][1].resolve()


def batch_display(name: str) -> str:
    match = re.match(r"^p(\d{3})-", name, re.IGNORECASE)
    return f"P-{match.group(1)}" if match else name


def batch_docs(batch_dir: Path) -> list[Path]:
    return [batch_dir / name for name in DOC_NAMES if (batch_dir / name).is_file()]


def require_name(value: str, pattern: re.Pattern[str], code: str) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise SpecError(code, f"invalid name: {value!r}")
    return value

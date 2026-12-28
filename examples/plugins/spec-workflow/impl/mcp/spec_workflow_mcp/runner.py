from __future__ import annotations

import os
import re
import shlex
import signal
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from .errors import SpecError
from .paths import batch_docs, require_name

GATES = {
    "dc-validator": ("scripts/dc_validator.py", ["--check-all"]),
    "repo-stats": ("scripts/repo_stats.py", []),
}
AUDIT_PHASES = {
    "all": ["--check-all"],
    "structure": ["--check-frontmatter", "--check-links"],
    "reuse": ["--check-reuse"],
    "namespace": ["--check-namespace"],
}
GATE_KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")
TAIL_BYTES = 8 * 1024


def _tail(text: str) -> str:
    data = text.encode("utf-8", errors="replace")
    return data[-TAIL_BYTES:].decode("utf-8", errors="replace")


def _env() -> dict[str, str]:
    return {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}


def _terminate_tree(proc: subprocess.Popen[str]) -> None:
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
            capture_output=True,
            text=True,
            shell=False,
        )
        return
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        proc.kill()


def _run(argv: list[str], cwd: Path, timeout_ms: int) -> tuple[int, str, str]:
    kwargs: dict[str, object] = {}
    if os.name == "nt":
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    proc = subprocess.Popen(
        argv,
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        shell=False,
        env=_env(),
        **kwargs,
    )
    try:
        out, err = proc.communicate(timeout=max(1, timeout_ms) / 1000)
    except subprocess.TimeoutExpired as exc:
        _terminate_tree(proc)
        out, err = proc.communicate()
        raise SpecError(
            "GATE_TIMEOUT",
            f"command exceeded {timeout_ms}ms",
            {"stdoutTail": _tail(out or ""), "stderrTail": _tail(err or "")},
        ) from exc
    return proc.returncode, out or "", err or ""


def _cmd_display(argv: list[str]) -> str:
    return subprocess.list2cmdline(argv) if os.name == "nt" else shlex.join(argv)


def _findings(stdout: str, stderr: str, exit_code: int) -> list[str]:
    rows: list[str] = []
    for line in f"{stdout}\n{stderr}".splitlines():
        text = line.strip()
        if not text:
            continue
        if re.search(r"\bP[1-3]\b", text) or re.search(r"违规|FAIL|ERROR", text, re.IGNORECASE):
            rows.append(text[:1000])
        if len(rows) >= 100:
            break
    if not rows and exit_code != 0:
        rows = [line.strip()[:1000] for line in (stdout + "\n" + stderr).splitlines() if line.strip()][
            -20:
        ]
    return rows


def _docs_args(batch_dir: Path) -> list[str]:
    return [str(path) for path in batch_docs(batch_dir)]


def _record_gate(
    root: Path, batch_dir: Path, name: str, exit_code: int, argv: list[str], stdout: str
) -> str | None:
    runner = root / "tools" / "spec_runner" / "spec_runner.py"
    if not runner.is_file():
        return "GATE_RUNNER_MISSING"
    session = f"{batch_dir.name}-{name}-{datetime.now():%Y%m%d}"
    try:
        _run(
            [
                sys.executable,
                str(runner),
                "gate-record",
                "--name",
                name,
                "--session",
                session,
                "--exit",
                str(exit_code),
                "--cmd",
                _cmd_display(argv),
                "--stdout-tail",
                _tail(stdout),
            ],
            root,
            15000,
        )
    except SpecError:
        return "GATE_RECORD_FAILED"
    return None


def run_gate(root: Path, batch_dir: Path, name: str, timeout_ms: int) -> dict[str, object]:
    require_name(name, GATE_KEY_RE, "GATE_UNKNOWN")
    if name not in GATES:
        raise SpecError("GATE_UNKNOWN", f"unknown gate: {name}")
    script, flags = GATES[name]
    docs = _docs_args(batch_dir)
    argv = [sys.executable, str(root / script), *flags, *docs]
    started = time.monotonic()
    exit_code, stdout, stderr = _run(argv, root, timeout_ms)
    duration = int((time.monotonic() - started) * 1000)
    warning = _record_gate(root, batch_dir, name, exit_code, argv, stdout)
    warnings = [warning] if warning else []
    return {
        "schemaVersion": 1,
        "batch": batch_dir.name,
        "gate": name,
        "ok": exit_code == 0,
        "exitCode": exit_code,
        "findings": _findings(stdout, stderr, exit_code),
        "evidenceRefs": [],
        "durationMs": duration,
        "stdoutTail": _tail(stdout),
        "stderrTail": _tail(stderr),
        "command": _cmd_display(argv),
        "warnings": warnings,
    }


def run_audit(root: Path, batch_dir: Path, phase: str, timeout_ms: int) -> dict[str, object]:
    require_name(phase, re.compile(r"^(all|structure|reuse|namespace)$"), "AUDIT_FAILED")
    flags = AUDIT_PHASES[phase]
    argv = [sys.executable, str(root / "scripts" / "dc_validator.py"), *flags, *_docs_args(batch_dir)]
    started = time.monotonic()
    exit_code, stdout, stderr = _run(argv, root, timeout_ms)
    duration = int((time.monotonic() - started) * 1000)
    return {
        "schemaVersion": 1,
        "batch": batch_dir.name,
        "phase": phase,
        "ok": exit_code == 0,
        "exitCode": exit_code,
        "findings": _findings(stdout, stderr, exit_code),
        "durationMs": duration,
        "stdoutTail": _tail(stdout),
        "stderrTail": _tail(stderr),
    }

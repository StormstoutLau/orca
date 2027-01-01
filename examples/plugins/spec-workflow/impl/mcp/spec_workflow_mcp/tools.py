from __future__ import annotations

from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from . import __version__
from . import spec_service
from .errors import SpecError

ALLOWED = {
    "spec_status": {"batch", "root", "batches_dir"},
    "spec_step": {"batch", "root", "batches_dir"},
    "spec_gate": {"batch", "gate", "root", "batches_dir"},
    "spec_evidence": {"batch", "limit", "root", "batches_dir"},
    "spec_audit": {"batch", "phase", "root", "batches_dir"},
    "spec_record_evidence": {
        "summary",
        "batch",
        "kind",
        "tool",
        "status",
        "files",
        "root",
        "batches_dir",
    },
    "spec_import_rpc_evidence": {
        "path",
        "batch",
        "station",
        "root",
        "batches_dir",
    },
    "spec_import_ocr_evidence": {
        "path",
        "batch",
        "root",
        "batches_dir",
    },
}

mcp = MCPServer(
    "spec-runner",
    version=__version__,
    instructions="Spec Workflow status, gates, evidence and audit for the active batch.",
)


def _call(function, *args: Any, **kwargs: Any):
    try:
        return function(*args, **kwargs)
    except SpecError as exc:
        raise ToolError(f"{exc.code}: {exc.message}") from exc


@mcp.tool()
def spec_status(
    batch: str | None = None,
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict:
    """Current batch, step, gate reading, evidence count and warnings."""
    return _call(spec_service.status, root, batch, None, batches_dir)


@mcp.tool()
def spec_step(
    batch: str | None = None,
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict:
    """Current step, its name, and the documents it requires."""
    return _call(spec_service.step, root, batch, None, batches_dir)


@mcp.tool()
def spec_gate(
    batch: str | None = None,
    gate: str = "dc-validator",
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict:
    """Run a whitelisted gate for the batch and return its result."""
    return _call(spec_service.gate, root, batch, None, gate, 120_000, batches_dir)


@mcp.tool()
def spec_evidence(
    batch: str | None = None,
    limit: int = 20,
    root: str | None = None,
    batches_dir: str | None = None,
) -> list:
    """Read the newest evidence records for the batch."""
    return _call(spec_service.evidence, root, batch, None, limit, batches_dir)


@mcp.tool()
def spec_audit(
    batch: str | None = None,
    phase: str = "all",
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict:
    """Run a whitelisted audit phase for the batch."""
    return _call(spec_service.audit, root, batch, None, phase, 120_000, batches_dir)


@mcp.tool()
def spec_record_evidence(
    summary: str,
    batch: str | None = None,
    kind: str = "agent.step",
    tool: str = "spec_record_evidence",
    status: str = "ok",
    files: list[str] | None = None,
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict:
    """Append one evidence record for the batch and return the new record and count."""
    return _call(
        spec_service.record_evidence,
        root,
        batch,
        None,
        summary,
        kind,
        tool,
        status,
        files,
        batches_dir,
    )


@mcp.tool()
def spec_import_rpc_evidence(
    path: str,
    batch: str | None = None,
    station: str | None = None,
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict:
    """Import RPC agent-out runs (.agent-run.json) into batch evidence as cluster.task."""
    return _call(
        spec_service.import_rpc_evidence,
        root,
        batch,
        None,
        path,
        station,
        batches_dir,
    )


@mcp.tool()
def spec_import_ocr_evidence(
    path: str,
    batch: str | None = None,
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict:
    """Import OCR review outputs (.json or .sarif) into batch evidence as ocr.review."""
    return _call(
        spec_service.import_ocr_evidence,
        root,
        batch,
        None,
        path,
        batches_dir,
    )

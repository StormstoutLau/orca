from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
if str(PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(PLUGIN_ROOT))

# Tests must not read the developer's real portable config (%APPDATA%/XDG).
os.environ["SPEC_WORKFLOW_CONFIG"] = str(
    Path(tempfile.gettempdir()) / f"spec-workflow-tests-{os.getpid()}.json"
)


def make_root(tmp: str | Path, *, step: str = "3-4") -> Path:
    root = Path(tmp)
    (root / "SPEC_PROCESS.md").write_text("# SPEC\n", encoding="utf-8")
    batch = root / "spec" / "p001-demo"
    batch.mkdir(parents=True, exist_ok=True)
    (batch / "RESEARCH.md").write_text("> **Spec 步骤**: Step 1-2\n", encoding="utf-8")
    (batch / "DESIGN.md").write_text(f"> **Spec 步骤**: Step {step}\n", encoding="utf-8")
    return root


def make_batch(root: Path, name: str = "p001-demo") -> Path:
    batch = root / "spec" / name
    batch.mkdir(parents=True, exist_ok=True)
    (batch / "DESIGN.md").write_text("> **Spec 步骤**: Step 3-4\n", encoding="utf-8")
    return batch


def write_session(root: Path, name: str, payload: str) -> Path:
    sessions = root / "tools" / "spec_runner" / "sessions"
    sessions.mkdir(parents=True, exist_ok=True)
    path = sessions / name
    path.write_text(payload + "\n", encoding="utf-8")
    return path


def env_for(root: Path, batch: str = "p001-demo") -> dict[str, str]:
    return {
        **os.environ,
        "SPEC_ROOT": str(root),
        "SPEC_BATCHES_DIR": str(root / "spec"),
        "SPEC_ACTIVE_BATCH": batch,
    }

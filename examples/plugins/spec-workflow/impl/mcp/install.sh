#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
PYTHON="${1:-python3}"
"$PYTHON" -m pip install --upgrade pip
"$PYTHON" -m pip install .
"$PYTHON" -c "import spec_workflow_mcp; print('spec_workflow_mcp installed')"

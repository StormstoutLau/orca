"""P-001 Step 10: dump MCP tools/list schemas for SIG-1..5 evidence."""
from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters, stdio_client

PACKAGE_ROOT = Path(r"d:\orca-main\impl\mcp")


async def main() -> None:
    env = {
        **os.environ,
        "PYTHONPATH": str(PACKAGE_ROOT),
        "SPEC_ROOT": r"F:\Spec_Workflow",
        "SPEC_BATCHES_DIR": r"D:\orca-main\spec",
        "SPEC_ACTIVE_BATCH": "p001-orca-spec-workflow",
    }
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "spec_workflow_mcp", "serve"],
        env=env,
        cwd=str(PACKAGE_ROOT),
    )
    async with Client(stdio_client(params)) as client:
        listed = await client.list_tools()
        out = {
            tool.name: {
                "description": (tool.description or "").splitlines()[0],
                "inputSchema": tool.input_schema,
            }
            for tool in listed.tools
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        target = Path(sys.argv[1]) if len(sys.argv) > 1 else None
        if target:
            target.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")


asyncio.run(main())

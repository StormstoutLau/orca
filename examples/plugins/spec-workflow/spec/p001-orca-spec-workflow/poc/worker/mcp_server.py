#!/usr/bin/env python3
"""P-001 PoC: minimal MCP stdio server.

Production must use the official MCP SDK; this stub only proves the stdio
framing and tool surface Orca would launch.
"""
import json
import os
import sys

TOOLS = [
    {
        "name": "spec_status",
        "description": "Return the current spec step and gate state.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "spec_gate",
        "description": "Run a named spec gate.",
        "inputSchema": {
            "type": "object",
            "properties": {"gate": {"type": "string"}},
            "required": ["gate"],
        },
    },
]


def send(message):
    sys.stdout.write(json.dumps(message, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue
        method = request.get("method")
        request_id = request.get("id")
        if method == "initialize":
            send(
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "protocolVersion": "2025-06-18",
                        "capabilities": {"tools": {}},
                        "serverInfo": {
                            "name": "spec-workflow-poc",
                            "version": "0.1.0",
                            "env": os.environ.get("SPEC_POC_ENV"),
                        },
                    },
                }
            )
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            send({"jsonrpc": "2.0", "id": request_id, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            params = request.get("params") or {}
            name = params.get("name")
            send(
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps({"tool": name, "ok": True}),
                            }
                        ]
                    },
                }
            )
        else:
            send(
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32601, "message": "Method not found"},
                }
            )


if __name__ == "__main__":
    main()

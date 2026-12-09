from __future__ import annotations

from mcp.shared.exceptions import MCPError

from .tools import ALLOWED, mcp


class StrictArgumentsMiddleware:
    """Reject unknown tool arguments before the SDK's permissive validation drops them."""

    async def __call__(self, ctx, call_next):
        if ctx.method == "tools/call" and isinstance(ctx.params, dict):
            name = ctx.params.get("name")
            arguments = ctx.params.get("arguments") or {}
            allowed = ALLOWED.get(name)
            if allowed is not None and isinstance(arguments, dict):
                extra = sorted(set(arguments) - allowed)
                if extra:
                    raise MCPError(-32602, f"MCP_INVALID_INPUT: {extra[0]}")
        return await call_next(ctx)


mcp.middleware.append(StrictArgumentsMiddleware())


def main() -> None:
    mcp.run("stdio")

# Spec Workflow for Orca

Orca plugin + MCP server that brings the [Spec_Workflow](https://github.com/StormstoutLau/Spec_Workflow)
10-step pipeline into Orca: status, gates, evidence and audit, without changing Orca core.

This folder lives at `examples/plugins/spec-workflow/impl/` in the Orca repo; paths below are
relative to the plugin root (`examples/plugins/spec-workflow/`).

## Requirements

- Orca **1.4.276+** (hooks + `contributes.mcpServers`)
- Python **3.10+**
- A Spec_Workflow checkout containing `SPEC_PROCESS.md`, `scripts/` and `tools/spec_runner/`

## Install

```bash
python -m pip install -e impl/mcp
```

or use `impl/mcp/install.ps1` / `impl/mcp/install.sh`.

Load the plugin folder `impl/plugin` in Orca (`orca plugin dev load impl/plugin`), then configure
`specRoot`, `batchesDir`, `pythonPath` and `activeBatch` in **Settings → Plugins → Spec Workflow**.

The MCP server reads the same paths from a portable config file, written whenever the plugin
settings change:

- Windows: `%APPDATA%\orca-spec-workflow\config.json`
- macOS/Linux: `${XDG_CONFIG_HOME:-~/.config}/orca-spec-workflow/config.json`

`SPEC_WORKFLOW_CONFIG` overrides that path; `SPEC_ROOT` / `SPEC_BATCHES_DIR` remain supported for
CI and terminal use.

## What it adds

- **Spec Console** panel (read-only): batch, step, gate, evidence count, warnings
- Commands: `Spec: Refresh`, `Spec: Run Gate`, `Spec: Show Status`
- Hooks: `agent.prompt.before` (strict gate, fail-open by default), `agent.tool.after` (evidence)
- MCP tools: `spec_status`, `spec_step`, `spec_gate`, `spec_evidence`, `spec_audit`, `spec_record_evidence`, `spec_import_rpc_evidence`, `spec_import_ocr_evidence`

## Layout

| Path                           | Purpose                                                         |
| ------------------------------ | --------------------------------------------------------------- |
| `plugin/`                      | installable Orca plugin (`orca-plugin.json`, worker, TSX panel) |
| `mcp/`                         | Python package `spec_workflow_mcp` (service + MCP server)       |
| `schemas/`                     | documented JSON Schemas for status/gate/evidence                |
| `scripts/prepare-manifest.mjs` | regenerate a local manifest for a specific Python               |

## Development

Engineering rules and gates: [`ENGINEERING_STANDARDS.md`](../ENGINEERING_STANDARDS.md).

From the repository root:

```bash
python -m pip install -e examples/plugins/spec-workflow/impl/mcp
python examples/plugins/spec-workflow/impl/scripts/check_spec_docs.py \
  examples/plugins/spec-workflow/spec examples/plugins/spec-workflow/ENGINEERING_STANDARDS.md
python -m unittest discover -s examples/plugins/spec-workflow/impl/mcp/tests -v
node --test examples/plugins/spec-workflow/impl/plugin/test/worker.test.mjs
orca plugin validate examples/plugins/spec-workflow/impl/plugin
orca plugin check examples/plugins/spec-workflow/impl/plugin
```

## License

MIT. See `LICENSE`.

# Spec Workflow（Orca 插件）使用说明

## 安装

```bash
python -m pip install -e d:\orca-main\impl\mcp
node d:\orca-main\impl\scripts\prepare-manifest.mjs --python python \
  --spec-root F:\Spec_Workflow --batches-dir D:\orca-main\spec
orca plugin dev load d:\orca-main\impl\plugin
```

`--spec-root` 指向含 `SPEC_PROCESS.md`、`scripts/`、`tools/spec_runner/` 的框架仓；`--batches-dir` 指向批次目录（默认 `<spec-root>/spec`）。

## 配置

在 Settings → Plugins → Spec Workflow：

| 键              | 说明                                                  |
| --------------- | ----------------------------------------------------- |
| `specRoot`      | 工具根；MCP server 也通过清单 `env.SPEC_ROOT` 读取    |
| `batchesDir`    | 批次根；空 = `<specRoot>/spec`                        |
| `pythonPath`    | 安装 `spec_workflow_mcp` 的解释器                     |
| `activeBatch`   | 批次目录名或 `P-001`；空 = 最新批次                   |
| `strictGate`    | 为 true 时，新鲜且失败的 gate 读数会拒绝 Agent prompt |
| `gateTimeoutMs` | 门禁超时，默认 120000                                 |

无 UI 时可用面板请求写入设置（真机验收同路径）：

```bash
orca plugin dev request local.spec-workflow spec.configure \
  --data '{"specRoot":"F:\\Spec_Workflow","batchesDir":"D:\\orca-main\\spec","activeBatch":"P-001","strictGate":true}'
```

## 命令与工具

- 命令：`Spec: Refresh` / `Spec: Run Gate` / `Spec: Show Status`
- 面板：Spec Console（只读）
- MCP 工具：`spec_status` / `spec_step` / `spec_gate` / `spec_evidence` / `spec_audit` / `spec_record_evidence` / `spec_import_rpc_evidence` / `spec_import_ocr_evidence`
- `spec_record_evidence`：显式追加一条 evidence（`summary` 必填；`kind`/`status`/`files` 可选）；用于 Bot/结构化会话不触发 `agent.tool.after` 的场景；`spec_status.strict` 反映便携 config 的 `strictGate`
- `spec_import_rpc_evidence`：导入 RPC `agent-out` 运行记录（`.agent-run.json`）为 `kind: cluster.task` evidence（带 `station/stationSource/host/instance/traceId/model/runId/digest`；`stationSource` ∈ `loaded_snapshot`/`egress_pick`/`explicit`/`unknown`，`egress_pick` 取实际派发站 `chosen` 回退 `route_station`；`host` ← `exec_host`、`instance` ← `instance_id`→`session_id`、`traceId` ← `trace_id`，缺失诚实 `unknown`；`path` 可指单 run 目录 / `agent-out` 父目录 / `.agent-run.json`；`station` 仅作显式兜底并记 `stationSource=explicit`；按 `runId` 幂等去重，重复导入返回落盘归属不改写既有记录）；CLI 等价：`python -m spec_workflow_mcp import-rpc-evidence --path <agent-out> --batch <batch> --json`
- `spec_import_ocr_evidence`：导入 OCR review 产物（`--format json` 的 `.json` 或 `--format sarif` 的 `.sarif`）为 `kind: ocr.review` evidence（带 `runId/digest/ocrStatus/model/provider/traceId/sessionId/findings/disposition/usage/warnings`；`path` 可指单文件或目录；按 `runId` 幂等去重；`partial`/`completed_with_errors`/`failed`/未知状态归一为 `failed`；SARIF 由 `executionSuccessful` 推导，`partial`/`skipped` 在 SARIF 中为 `ok`+warnings / `ok`，且 `error` 无法区分 critical/high（记 `high`），状态/严重度敏感场景优先 JSON）；CLI 等价：`python -m spec_workflow_mcp import-ocr-evidence --path <file.json|file.sarif|dir> --batch <batch> --json`
- `ocr-quality`（仅 CLI）：对批次 `ocr.review` evidence 做 U-4 质量度量——跨运行 finding 聚类（同 path + 同 category + 行区间重叠，或同 path 精确指纹）、按 `--adjudication` 锚点（path+line → confirmed/disposition）裁定、按 `--run-metrics`（runId → tokens/durationSeconds）补 SARIF 行成本，输出 per-run 与 union 的 precision/seriousPrecision/actionability/recall/cost；`--run <runId>` 可重复选择运行；用法：`python -m spec_workflow_mcp ocr-quality --batch <batch> --run <runId> --adjudication <adj.json> --run-metrics <metrics.json> --json`（示例输入/输出见 `spec/p006-unresolved-research/u4-pilot/`）

## 排障

| 现象                                              | 处理                                                                                                                                           |
| ------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `spec_workflow_mcp is not installed for <python>` | GUI 的 PATH 可能把 `python` 解析到未安装包的解释器；把 `pythonPath` 设为含包的**绝对路径**（如 `C:\ProgramData\Anaconda3\python.exe`），再刷新 |
| `SPEC_ROOT is not configured`                     | 设置 `specRoot`，或用 `prepare-manifest --spec-root` 重建清单                                                                                  |
| `spec_workflow_mcp is not installed`              | 用 `pythonPath` 对应解释器执行 `pip install -e impl/mcp`                                                                                       |
| `GATE_RUNNER_MISSING`                             | `specRoot/tools/spec_runner/spec_runner.py` 不存在                                                                                             |
| 门禁超时                                          | 调大 `gateTimeoutMs`，或检查门禁脚本                                                                                                           |

## 卸载

1. `orca plugin dev unload d:\orca-main\impl\plugin`（或卸载安装版）
2. `python -m pip uninstall spec-workflow-mcp`
3. Spec root 与批次文档不受影响。

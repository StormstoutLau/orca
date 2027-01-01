---
id: p005-evidence-mapper-RESEARCH
type: design
version: 1.0
status: verified
date: 2027-01-01
depends: 'SPEC-PROCESS v1.8.2, p003-task-collaboration-RESEARCH v1.8, p004-engineering-standards-RESEARCH v1.0'
upstream: null
---

# P-005 调研：RPC 产物 → Spec evidence 转换器（P3 证据统一）

> **Feature**: RPC `agent-out/<ts>/.agent-run.json` → Spec evidence 映射（`kind: cluster.task`）
> **创建日期**: 2027-01-01
> **状态**: verified（Step 1-2 调研与 Review；RULE-5 复审已回写）
> **Spec 步骤**: Step 1-2
> **批次判档**: T1 完整管线（新增 MCP 工具/CLI、证据 kind 白名单与转换模块；触及契约/运行时面）
> **规范权威**: `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2 + `D:\orca-main\AGENTS.md` + [`ENGINEERING_STANDARDS.md`](../../ENGINEERING_STANDARDS.md)

---

## 0. 批前定义

| 项       | 内容                                                                                                                                                          |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 批次对象 | 插件项目 `examples/plugins/spec-workflow/impl/mcp`（Spec Workflow MCP 服务）与 P-003 P3 路线图第 2/3 项                                                       |
| 核心目标 | 把 RPC `agent-out/<ts>/.agent-run.json` 映射为 Spec evidence（`kind: cluster.task`，带 `station/model/runId/digest`），使 `spec_evidence` 能看到并行分片      |
| 非目标   | 不改 Orca 核心 `src/`；不改 `D:\RPC` 派发器；不实现 OCR JSON 转换器（U-1）；不实现 Orca 侧分波调度器（P3 第 1 项）                                            |
| 真值源   | 仓内 `impl/mcp/spec_workflow_mcp/*`；RPC 样本 `D:\orca-main\agent-out\*/.agent-run.json`；`D:\RPC\ops\station-bin\agent-cli.ps1`；P-003 RESEARCH §6.3.4/§7/§9 |

---

## 1. 调研目标

**核心问题**：

1. 现有 Spec evidence 链路（写入/读取/工具/CLI/状态统计）的字段契约、校验边界与测试基线是什么，新增 `cluster.task` 记录应落在哪一层？
2. RPC `agent-out/<ts>/.agent-run.json` 的实际字段形态（含缺失项、编码、状态/验收语义）是什么，`station/model/runId/digest` 从哪些键取得、缺失时如何诚实降级？
3. 如何做到幂等导入（重复/并发导入不产生重复证据）、坏样本不中断批量、且不破坏既有 evidence 行为与跨平台约束？

---

## 2. 调研方法

### 2.1 使用的工具与来源

| 工具/通道                  | 用途                              | 查询/路径                                                                                                                                           |
| -------------------------- | --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Read / Grep（T1 仓内文件） | 读取 evidence 链路与 MCP 工具实现 | `impl/mcp/spec_workflow_mcp/evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、`mcp_server.py`、`impl/schemas/evidence-record.schema.json` |
| Read（T1 仓内文件）        | 读取 P-003 P3 要求与工程规范      | `spec/p003-task-collaboration/RESEARCH.md` §6.3.4/§7/§9/§16、`ENGINEERING_STANDARDS.md`                                                             |
| Read（T1 仓内文件）        | 读取 RPC 产物样本与写出点         | `D:\orca-main\agent-out\*/.agent-run.json`（7 个样本）、`D:\RPC\ops\station-bin\agent-cli.ps1` L3754-3871/L5468-5492                                |
| RunCommand（E1）           | 样本字段/编码统计与测试基线       | `python -c` 样本摘要；`python -m unittest discover ...`（47/47 基线）；`node --test ...`（11/11）                                                   |

> 降级链：本批结论全部来自本机 T1 文件与可重放命令，无外部文献断言。

### 2.2 调研范围

- **时间范围**：工作树 `f1184b6c`（P2 RPC 并行试点产物提交后）。
- **领域**：Spec evidence 数据面、MCP 工具/CLI 入口、RPC `agent-out` 运行事实。
- **排除**：OCR JSON（U-1）、分波调度器、Orca 核心 hook、D:\RPC 派发器改动。

---

## 3. 调研发现

### 3.1 Spec evidence 现状（T1 源码）

| 事实                                                                                                                                 | 来源（T1）                                                                      |
| ------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------- |
| 证据文件固定 `evidence/agent-tool.jsonl`；`append` 追加一行，FileLock（2s）+ fsync；`id=ev-<12hex>`、`ts` UTC                        | [`evidence.py`](../../impl/mcp/spec_workflow_mcp/evidence.py)                   |
| 记录必填 `batch/step/kind/tool/status/summary`；`summary` 经 `SECRET_RE` 脱敏并截 500；`files` 最多 50 项                            | 同上                                                                            |
| 单条记录 64KB 上限；超限先清空 `files`、置 `truncated`、`summary` 截 200；仍超限抛 `MCP_OUTPUT_TOO_LARGE`                            | 同上                                                                            |
| `read_report/read` 仅返回最新 `limit` 条（夹紧 1..100），坏行计入 `badLines`                                                         | 同上                                                                            |
| `EVIDENCE_KINDS = {agent.step, agent.note, gate, audit, tool.after}`；`EVIDENCE_STATUSES = {ok, failed, skipped}`                    | [`spec_service.py`](../../impl/mcp/spec_workflow_mcp/spec_service.py)           |
| `spec_record_evidence` 为第 6 个 MCP 工具；`batch`/`step` 由服务层推导；非法 kind/status 抛 `MCP_INVALID_INPUT`                      | [`tools.py`](../../impl/mcp/spec_workflow_mcp/tools.py)                         |
| `ALLOWED` 白名单配合 `StrictArgumentsMiddleware` 拒绝未声明参数（`-32602`）                                                          | [`mcp_server.py`](../../impl/mcp/spec_workflow_mcp/mcp_server.py)               |
| CLI 现有子命令：`serve/status/step/evidence/gate/audit/append-evidence`；`append-evidence --stdin` 走 JSON                           | [`__main__.py`](../../impl/mcp/spec_workflow_mcp/__main__.py)                   |
| `spec_status.evidenceCount` 按行计数（上限 100000 行，坏行计入 `warnings`）                                                          | [`spec_service.py`](../../impl/mcp/spec_workflow_mcp/spec_service.py)           |
| 证据 schema `additionalProperties: false`，仅列 `schemaVersion/id/ts/batch/step/kind/tool/status/summary/files/redactions/truncated` | [`evidence-record.schema.json`](../../impl/schemas/evidence-record.schema.json) |
| Bot 结构化会话不触发 `agent.tool.after`；`spec_record_evidence` 为显式兼容通道                                                       | `spec/p003-task-collaboration/RESEARCH.md` §14.3/§15                            |
| 既有测试基线：Python `Ran 47 tests OK`（2.6s 量级）、Node `tests 11 pass 11`                                                         | 本批开工实跑（E1）                                                              |

### 3.2 RPC `agent-out` 产物现状（7 个真实样本）

样本位于 `D:\orca-main\agent-out\`（`.gitignore` 已忽略 `agent-out/`），全部由 `D:\RPC\ops\station-bin\agent-cli.ps1` 写出（L3754-3871）。

| 目录 ts            | status    | exit | model                    | accept.passed | run_s | station 来源                |
| ------------------ | --------- | ---- | ------------------------ | ------------- | ----- | --------------------------- |
| 202701011315420161 | failed    | 1    | strixfold/dsv41          | false         | 745   | 无                          |
| 202701011328448975 | timeout   | 6    | strixfold/dsv41          | true          | 600   | 无                          |
| 202701011339241152 | completed | 0    | local/qwen3.8-flash-next | true          | 210   | `loaded_snapshot.station=A` |
| 202701011410287554 | completed | 0    | local/qwen3.8-flash-next | true          | 53    | `loaded_snapshot.station=A` |
| 202701011411413013 | completed | 0    | strixfold/dsv41          | true          | 26    | 无                          |
| 202701011412324675 | completed | 0    | strixfold/dsv41          | true          | 29    | 无                          |
| 202701011412340298 | completed | 0    | local/qwen3.8-flash-next | true          | 33    | `loaded_snapshot.station=A` |

关键事实：

| 事实                                                                                                                                                                                                                                                                                          | 来源（T1）                                         |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| 顶层字段：`proj/task_id/cli/model/sensitivity/readonly/session_id/exit_code/status/boundary/content_digest/usage/queue_s/run_s/slot/output_bytes/output_bps/timestamp_start/timestamp_end/prompt_sha256/card/attach/profile/accept/collect/evidence_manifest/exec_host/arbiter_host/d7_guard` | 7 份 `.agent-run.json`                             |
| **顶层无 `station` 键**；`loaded_snapshot.station` 仅 3/7 出现（A 站本地引擎快照）；`egress_pick.route_station` 为默认出网档的留痕（`agent-cli.ps1` L5468-5492），本批样本未触发                                                                                                              | 样本 + `agent-cli.ps1`                             |
| `judgment-record.txt` 仅含 `TASK_ID/QUEUE_S/RUN_S/TASK_RC/RC_DOMAIN/ACCEPT_OK/ACCEPT_GOLDEN_OK/REVIEW_NEEDED/LOOP_DETECTED/RESUME_ATTEMPTS`，无 station                                                                                                                                       | `agent-out/202701011410287554/judgment-record.txt` |
| 文件为 PowerShell `Set-Content -Encoding utf8` 写出的 **UTF-8 BOM**                                                                                                                                                                                                                           | 样本首字节 `\ufeff`；`agent-cli.ps1` L3871/L5149   |
| `status` 语义：`completed` 仅当 `exit_code=0` 且 accept/golden 通过；`exit_code=6` → `timeout`；其余 `failed`                                                                                                                                                                                 | `agent-cli.ps1` L3765                              |
| `content_digest` 形如 `sha256:<64hex>`；`task_id` 形如 `task-<ts>`；`evidence_manifest.subjects` 含 `name/path/ephemeral`，`review`/`d7-phases` 标 `ephemeral: true`                                                                                                                          | 样本                                               |

### 3.3 缺口对照

| P-003 要求                                      | 现状                                                      | 缺口                                        |
| ----------------------------------------------- | --------------------------------------------------------- | ------------------------------------------- |
| §6.3.4 RPC 产物统一映射为 `kind: cluster.task`  | 仅 `agent.tool.after` / `spec_record_evidence` 两通道     | 无转换器；`cluster.task` 不在 kind 白名单   |
| §7 P3 第 2 项「RPC 产物 → Spec evidence 映射」  | 无映射模块/工具/CLI                                       | 需新增映射器与入口                          |
| §7 P3 第 3 项「`spec_evidence` 能看到并行分片」 | `spec_evidence` 只读 `agent-tool.jsonl`，无 RPC 记录      | 导入后需可读、可去重、可计数                |
| §6.3.4 带 `station/model/runId/digest`          | `.agent-run.json` 顶层无 station、有 model/task_id/digest | station 需优先级提取 + 缺失诚实标 `unknown` |

---

## 4. 综合分析

### 4.1 关键发现总结

1. 证据写入面已具备通用扩展点：`evidence.append` 接受任意附加字段（schema 需同步列新字段），只需扩展 `EVIDENCE_KINDS` 并新增映射/入口 [置信度: ★★★★★，E1 读码]。
2. `.agent-run.json` 无顶层 station，且 4/7 样本无任何 station 事实；直接伪造站名违反诚实原则，必须按 `loaded_snapshot.station → egress_pick.route_station → 显式 --station → unknown` 取值 [置信度: ★★★★★，E1 样本统计]。
3. PowerShell 写出的 UTF-8 BOM 是解析必踩点，读取必须 `utf-8-sig` [置信度: ★★★★★，E1 样本字节]。
4. 重复导入会产生重复行并抬高 `evidenceCount`；去重检查必须与追加在同一 FileLock 内完成，否则并发导入存在竞态 [置信度: ★★★★☆，E3 读码 + E1 并发测试]。
5. 既有 47/47 Python 测试与 11/11 Node 测试构成回归基线；新测试可复用 `tests/` 自动 discover [置信度: ★★★★★，E1 实跑]。

### 4.2 技术方案空间

| 方案                                              | 说明                                                                                                                           | 评价                                                      |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------- |
| A. MCP 包内映射模块 + service + MCP 工具 + CLI    | `rpc_evidence.py` 纯映射；`spec_service.import_rpc_evidence` 编排；`spec_import_rpc_evidence` 工具与 `import-rpc-evidence` CLI | 复用现有服务层/白名单/错误码，Agent 与终端均可调用        |
| B. 独立脚本 `impl/scripts/import_rpc_evidence.py` | 与 MCP 包解耦，只走 CLI                                                                                                        | Bot/结构化会话无法经 MCP 工具触发；错误码与路径解析需重写 |
| C. 仅扩展 `spec_record_evidence` 由人手工填字段   | 不写转换器                                                                                                                     | 不满足 P3「转换器」要求，字段易错且无去重                 |

### 4.3 研究空白

- OCR JSON（`ocr review --format json`）结构尚未取证，留作 U-1。
- 三站全量 station 覆盖依赖后续派发（当前仅 A 站本地引擎快照带 station），留作 U-2。

---

## 5. 幻觉抑制审查（Step 2 Review）

### 5.1 来源验证

| 引用/声明                          | 验证方式                                   | 状态 |
| ---------------------------------- | ------------------------------------------ | ---- |
| evidence 字段/上限/脱敏规则        | 读 `evidence.py` 全文                      | ✅   |
| `EVIDENCE_KINDS` 五项与工具白名单  | 读 `spec_service.py` / `tools.py`          | ✅   |
| 7 个样本 status/model/accept/run_s | 本机 `python -c` 遍历 `agent-out` 摘要输出 | ✅   |
| 顶层无 station / BOM               | 同上；`json.loads(utf-8-sig)` 实测         | ✅   |
| `egress_pick.route_station` 写出点 | 读 `agent-cli.ps1` L5468-5492              | ✅   |
| 测试基线 47/11                     | 本批开工实跑 unittest / node --test        | ✅   |

### 5.2 技术声明验证

| 声明                                       | 验证状态                        |
| ------------------------------------------ | ------------------------------- |
| `evidence.append` 允许附加字段透传         | ✅ 读码 + 既有测试              |
| `StrictArgumentsMiddleware` 依赖 `ALLOWED` | ✅ 读码 `mcp_server.py`         |
| 文件锁可包裹「读-判重-写」                 | ✅ `filelock` 已在用 + 并发测试 |

### 5.3 待修正项

- [x] 无（发现均已在 §4.1 与 DESIGN 约束中体现）

---

## 6. 对设计的输入

### 6.1 可用技术方案

采用方案 A（§4.2）：MCP 包内新增 `rpc_evidence.py`，`evidence.append_unique` 提供锁内幂等追加，`spec_service.import_rpc_evidence` 编排，`tools.py` 新增 `spec_import_rpc_evidence`，`__main__.py` 新增 `import-rpc-evidence`。

### 6.2 关键约束

1. 仅 stdlib + 既有 `filelock`；Python ≥3.10；路径用 `pathlib`，无平台分支。
2. 不修改 Orca 核心 `src/`；变更限定 `examples/plugins/spec-workflow/**`。
3. 诚实降级：station 缺失记 `unknown`；坏 run 进 `errors`，不静默跳过（`failed>0` → `ok=false`）。
4. 幂等：同一 `runId` 至多一条 `cluster.task`；检查与写入同锁。
5. 兼容：`evidence.append` 既有行为（脱敏/截断/64KB/并发）不变；旧记录无需迁移。
6. 测试节制：只补映射/去重/工具/协议的必要用例，放既有 `tests/` discover 面。

### 6.3 风险

| 风险                       | 缓解                                                                  |
| -------------------------- | --------------------------------------------------------------------- |
| 大量 run 时逐条重读 jsonl  | 去重为 O(n) 单次读；单批 run 数量级小（<100）                         |
| station 缺失被误读为“无站” | 记录显式写 `station: "unknown"`，文档声明非伪造                       |
| 坏样本导致整批失败         | 单 run 失败进 `errors` 并继续；`ok=false` 明示                        |
| `.agent-run.json` 结构演进 | 只依赖 `status/model/content_digest/task_id` 四个必需键，其余可选读取 |

### 6.4 未决项登记（四元块）

- **U-1 OCR JSON → Spec evidence 转换器**
  - **判据**：`ocr review --format json` 产物字段取证并产出独立映射器与测试
  - **触发条件**：P4 OCR 审查臂试点启动或取得 ≥1 份真实 `result.json`
  - **当前倾向**：本批仅覆盖 RPC `agent-out`；OCR 另起批次（T1）
  - **证据等级**：E5（未执行）

- **U-2 三站 station 全量覆盖**
  - **判据**：B/C 站派发的 `.agent-run.json` 带可提取 station（`loaded_snapshot` 或 `egress_pick`）≥1 例
  - **触发条件**：三站异构切换完成或下一次多站派发
  - **当前倾向**：保持优先级提取；缺失写 `unknown` 并允许 `--station` 显式补充
  - **证据等级**：E3（`agent-cli.ps1` 读码；本批样本 3/7 有 station）

---

## 7. 来源清单

- [`impl/mcp/spec_workflow_mcp/evidence.py`](../../impl/mcp/spec_workflow_mcp/evidence.py)
- [`impl/mcp/spec_workflow_mcp/spec_service.py`](../../impl/mcp/spec_workflow_mcp/spec_service.py)
- [`impl/mcp/spec_workflow_mcp/tools.py`](../../impl/mcp/spec_workflow_mcp/tools.py)
- [`impl/mcp/spec_workflow_mcp/__main__.py`](../../impl/mcp/spec_workflow_mcp/__main__.py)
- [`impl/mcp/spec_workflow_mcp/mcp_server.py`](../../impl/mcp/spec_workflow_mcp/mcp_server.py)
- [`impl/schemas/evidence-record.schema.json`](../../impl/schemas/evidence-record.schema.json)
- [`spec/p003-task-collaboration/RESEARCH.md`](../p003-task-collaboration/RESEARCH.md) §6.3.4/§7/§9/§16
- `D:\orca-main\agent-out\*/.agent-run.json`（7 个样本，本地运行产物，gitignore）
- `D:\RPC\ops\station-bin\agent-cli.ps1` L3754-3871、L5468-5492

---

**Review 签字**: _________ 日期: _________

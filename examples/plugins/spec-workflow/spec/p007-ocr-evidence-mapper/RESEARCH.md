---
id: p007-ocr-evidence-mapper-RESEARCH
type: design
version: 1.0
status: verified
date: 2027-01-01
depends: 'SPEC-PROCESS v1.8.2, p006-unresolved-research-RESEARCH v1.0, p005-evidence-mapper-RESEARCH v1.0'
upstream: null
---

# P-007 调研：OCR 产物 → Spec evidence 转换器（`kind: ocr.review`）

> **Feature**: OCR `ocr review --format json|sarif` → Spec evidence 映射（`kind: ocr.review`）
> **创建日期**: 2027-01-01
> **状态**: verified（Step 1-2 调研与 Review；RULE-5 复审见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)）
> **Spec 步骤**: Step 1-2
> **批次判档**: T1 完整管线（新增 MCP 工具/CLI、证据 kind 白名单与映射模块；触及契约/运行时面）
> **规范权威**: `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2 + `D:\orca-main\AGENTS.md` + [`ENGINEERING_STANDARDS.md`](../../ENGINEERING_STANDARDS.md)

---

## 0. 批前定义

| 项       | 内容                                                                                                                                                                                                                         |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 批次对象 | 插件项目 `examples/plugins/spec-workflow/impl/mcp`（Spec Workflow MCP 服务）与 P-006 §6.2 建议第 1 项 `p007-ocr-evidence-mapper`                                                                                             |
| 核心目标 | 把 OCR `--format json` / `--format sarif` 产物映射为 Spec evidence（`kind: ocr.review`，带 `runId/digest/ocrStatus/model/provider/traceId/sessionId/findings/disposition/usage`），按 `runId` 幂等导入，`spec_evidence` 可读 |
| 非目标   | 不改 `D:\open-code-review-main`；不改 Orca 核心 `src/`；不运行 OCR 审查/不做质量度量（P-006 U-4）；不做 station 归属增强（P-009）；不做分波调度（P-008）                                                                     |
| 真值源   | 仓内 `impl/mcp/spec_workflow_mcp/*`、P-006 RESEARCH §4.2.1/§6.2、P-005 代码与测试；`D:\open-code-review-main` 本地快照源码与官方文档（`output.go`/`sarif.go`/`review.go`/`cli-reference.md`）                                |

---

## 1. 调研目标

**核心问题**：

1. OCR `--format json` 与 `--format sarif` 的真实字段结构、状态语义与指纹规则是什么（T1 源码/官方文档锚点），P-006 §4.2.1 字段表如何逐项落地？
2. 现有 Spec evidence 链路（P-005 的 `append_unique`、`EVIDENCE_KINDS`、MCP 工具/CLI、schema `additionalProperties:false`、测试基线）有哪些可复用点与扩展点？
3. 无真实 OCR 产物（E5）时如何诚实取证与验收；哪些限制必须登记而不能伪装？

---

## 2. 调研方法

### 2.1 使用的工具与来源

| 工具/通道                    | 用途                                  | 查询/路径                                                                                                                                                                                                               |
| ---------------------------- | ------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Read / Grep（T1 仓内文件）   | 读取证据链路、P-005 模板与 P-006 输入 | `impl/mcp/spec_workflow_mcp/{evidence,spec_service,tools,__main__,rpc_evidence}.py`、`impl/schemas/evidence-record.schema.json`、`spec/p006-unresolved-research/RESEARCH.md` §4.2.1/§6.2、`spec/p005-evidence-mapper/*` |
| Read（T1 本机 OCR 源码）     | 读取 JSON/SARIF 结构体与状态/指纹逻辑 | `D:\open-code-review-main\cmd\opencodereview\{output,sarif,shared_flags}.go`、`internal/model/review.go`、`internal/llmloop/pool.go`、`internal/session/manifest.go`                                                    |
| Read（T1 本机 OCR 官方文档） | 核对 JSON 输出示例与 status 语义      | `D:\open-code-review-main\pages\src\content\docs\zh\cli-reference.md` L256-L338、`shared_flags.go` L34-L39/L116-L124                                                                                                    |
| RunCommand（E1）             | 测试基线、合成 fixture 导入读数       | `python -m unittest discover ...`（基线 59/59）；`node --test ...`（11/11）；`python -m spec_workflow_mcp import-ocr-evidence ...`（合成 3 文件）                                                                       |

> 降级链：本批未运行 `ocr review`（需 LLM 凭据与外部调用，E5）→ 以 OCR 源码结构体 + 官方 `cli-reference.md` JSON 示例构造**合成 fixture**（`result.json`/`partial.json`/`report.sarif`，放 `.build/p007-ocr-fixtures/`，经本地 `.git/info/exclude` 排除），并在文档/验收中明确标注「合成，非真实 OCR 产物」；真实 `result.json` 验收仍留 U-1（后续 2027-01-02 已取证 JSON/SARIF/partial 并导入，见 ACCEPTANCE §7/§7.5）。

### 2.2 调研范围

- **时间范围**：工作树 `4b43b0e5`（P-006 提交后）；OCR 本地快照读取日 2027-01-01（无 `.git`）。
- **领域**：OCR 审查输出契约（JSON/SARIF）、Spec evidence 数据面与 MCP 入口。
- **排除**：运行 OCR 审查、质量度量、station 归属、分波调度、Orca 核心 hook。

---

## 3. 调研发现

### 3.1 Spec evidence 现状与 P-005 基线（T1 源码）

| 事实                                                                                                                                                                                                                                | 来源（T1）                                                                                                                                                                                |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 证据文件固定 `evidence/agent-tool.jsonl`；`append` 追加一行，FileLock（2s）+ fsync；`summary` 经 `SECRET_RE` 脱敏截 500；`files` 截 50                                                                                              | [`evidence.py`](../../impl/mcp/spec_workflow_mcp/evidence.py)                                                                                                                             |
| 单条记录 64KB 上限；超限清空 `files`、置 `truncated`、`summary` 截 200；仍超限抛 `MCP_OUTPUT_TOO_LARGE`                                                                                                                             | 同上                                                                                                                                                                                      |
| `append_unique(batch_dir, record, *, key, value)` 在 FileLock 内按任意行 `row[key] == value` 判重，重复返回既有 `id/record` 与 `duplicate: true` 不写行                                                                             | 同上                                                                                                                                                                                      |
| `EVIDENCE_KINDS = {agent.step, agent.note, gate, audit, tool.after, cluster.task}`；`EVIDENCE_STATUSES = {ok, failed, skipped}`                                                                                                     | [`spec_service.py`](../../impl/mcp/spec_workflow_mcp/spec_service.py)                                                                                                                     |
| 第 7 工具 `spec_import_rpc_evidence`（`ALLOWED` 白名单 + `StrictArgumentsMiddleware` 拒未声明参数 `-32602`）；CLI `import-rpc-evidence`                                                                                             | [`tools.py`](../../impl/mcp/spec_workflow_mcp/tools.py)、[`__main__.py`](../../impl/mcp/spec_workflow_mcp/__main__.py)、[`mcp_server.py`](../../impl/mcp/spec_workflow_mcp/mcp_server.py) |
| schema `additionalProperties: false`，现有可选字段 `files/runId/station/model/digest/redactions/truncated`                                                                                                                          | [`evidence-record.schema.json`](../../impl/schemas/evidence-record.schema.json)                                                                                                           |
| 既有测试基线：Python `Ran 59 tests OK`（`test_rpc_evidence.py` 7、`test_evidence.py` 9、`test_tools.py` 8、`test_mcp_protocol.py` 1、`test_paths.py` 11、`test_spec_docs.py` 13、`test_gate.py` 5、`test_status.py` 5）；Node 11/11 | 本批开工实跑（E1）                                                                                                                                                                        |
| P-006 §4.2.1 已给出 `ocr.review` 字段映射建议、状态归一化与外部标准锚点（SARIF/SLSA/OTel/W3C/论文）                                                                                                                                 | [P-006 RESEARCH](../p006-unresolved-research/RESEARCH.md) §4.2.1/§6.2                                                                                                                     |

### 3.2 OCR 输出格式锚点（`D:\open-code-review-main` 本地快照，无 `.git`）

#### 3.2.1 JSON 输出（`--format json`）

| 事实                                                                                                                                                                                                                                                                        | 锚点（文件 + 行）                                                                  |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `jsonOutput` 顶层字段：`status`、`llm{provider?,model}`、`trace_id`、`message`、`summary`、`tool_calls`、`comments`、`groups`、`warnings`、`project_summary`、`resume`、`session_id`、`manifest`、`retry_report`（后五项多为 omitempty）                                    | `cmd/opencodereview/output.go` L337-L356                                           |
| `jsonSummary`：`files_reviewed`、`comments`、`total_tokens`、`input_tokens`、`output_tokens`、`cache_read_tokens`(omitempty)、`cache_write_tokens`(omitempty)、`elapsed`、`budget_exceeded`(omitempty)                                                                      | `cmd/opencodereview/output.go` L288-L298                                           |
| `LlmComment`：`path`、`content`、`suggestion_code?`、`existing_code?`、`start_line`、`end_line`、`thinking?`、`category?`（bug/security/performance/maintainability/test/style/documentation/other）、`severity?`（critical/high/medium/low）                               | `internal/model/review.go` L6-L21                                                  |
| `warnings[]` 为 `AgentWarning{file,message,type}`                                                                                                                                                                                                                           | `internal/llmloop/pool.go` L28-L32                                                 |
| 状态语义：有 `manifest` 时 `status = manifest.terminal_state`（`complete`/`partial`/`failed`/`skipped`）；无 `manifest` 时为 `success`，有 warnings 时 `completed_with_warnings` 或 `completed_with_errors`；`budget_exceeded` 不覆盖 `status`                              | `cmd/opencodereview/output.go` L379-L431；`internal/session/manifest.go` L159-L170 |
| 官方文档 JSON 示例（`status/llm/summary/comments`）与顶层字段表：`comments` 总是存在可能为空；`summary` 在 `skipped` 时省略；`llm.provider` 仅命名 provider 时存在；`status` 取值含 `complete/partial/failed/skipped/success/completed_with_warnings/completed_with_errors` | `pages/src/content/docs/zh/cli-reference.md` L273-L313                             |
| `--format` 合法值 `text`/`json`/`sarif`                                                                                                                                                                                                                                     | `cmd/opencodereview/shared_flags.go` L34-L39/L116-L124                             |

#### 3.2.2 SARIF 输出（`--format sarif`）

| 事实                                                                                                                                                                                                                                                                                                     | 锚点（文件 + 行）                       |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- |
| SARIF v2.1.0 单 run；`tool.driver{name=OpenCodeReview,version,informationUri,rules[8 类别]}`、`results[]`、`invocations[]`                                                                                                                                                                               | `cmd/opencodereview/sarif.go` L19-L150  |
| `results[]`：`ruleId`（类别，空→other）、`level`（critical/high→error、medium→warning、low/未知→note；**反向映射无法区分 critical/high**）、`message.text`、`locations[].physicalLocation.artifactLocation.uri` + `region{startLine,endLine}`、`partialFingerprints["ocrFinding/v1"]`、`fixes[]`（可选） | `cmd/opencodereview/sarif.go` L153-L297 |
| 指纹：`sha256(path                                                                                                                                                                                                                                                                                       | category                                | existing_code)`（`existing_code`空时用`path | category | start_line`），重复指纹追加 `#n` 后缀 | `cmd/opencodereview/sarif.go` L187-L211/L288-L297 |
| `invocations[0].executionSuccessful = (terminal_state != failed)`，因此 **partial/skipped 仍为 true**；`terminal_state != complete` 与 warnings 写入 `toolExecutionNotifications[{level:warning,message.text}]`                                                                                          | `cmd/opencodereview/sarif.go` L299-L347 |
| SARIF 不含 `llm`/`summary`/`trace_id`/`session_id`/`manifest`（无 token、模型、trace 信息）                                                                                                                                                                                                              | `cmd/opencodereview/sarif.go` L34-L123  |

#### 3.2.3 真实产物缺口（E5）

- 本批开工时未运行 `ocr review`（需 LLM 凭据/外部调用）；当时本机无真实 `result.json`/`.sarif` 产物，验收用**合成 fixture**：`result.json`（照 `cli-reference.md` 示例 + `output.go` 结构体，含 2 findings、summary tokens、manifest complete）、`partial.json`（`status=partial` + `budget_exceeded` + warnings）、`report.sarif`（照 `sarif.go` 结构体，2 results + `ocrFinding/v1` 指纹 + invocation）。
- **2027-01-02 后续取证（E1）**：OCR v1.15.7 经 A 站 halogen Qwen（`127.0.0.1:18083`，`protocol=openai`）对 `fe1312f4` 真实运行 `ocr review --commit HEAD --format json`，取得 `status=complete` 成功产物（5 findings、6/6 文件、10m7s、1,032,916 tokens）；经 `import-ocr-evidence` 导入为第 4 行 `ev-90d109115c3e`（`runId=ocr-dc918bb79b4d5825`、`ocrStatus=complete`、`findingCount=5`、2,826 bytes）。另取得 1 份 `status=failed` 失败产物（超时/隧道中断，`comments=null`）本地留存未导入。详见 [`ACCEPTANCE.md`](./ACCEPTANCE.md) §7。
- **2027-01-02 真实 SARIF 取证（E1）**：2 次真实 SARIF 运行——`e3f389ab`（修复后，1 文件 112s，空 `results=[]`，导入第 5 行 `ev-b75da6b55330`）与 `fe1312f4`（原始 6 文件 diff，2 findings：`warning→medium`/`note→low` + `ocrFinding/v1` 64hex 指纹，导入第 6 行 `ev-f0ecc59f7fe8`）；详见 ACCEPTANCE §7.3。
- **2027-01-02 真实 SARIF `partial` 取证（E1，E5 关闭）**：`--max-tokens-budget 600000` 触发 `terminal_state=partial`（selected 6/completed 4/failed 2 budget）；真实 SARIF `executionSuccessful=true` + 3 条 notifications，mapper → `ok`/`success` + `warnings=3`（与登记有损行为一致），导入第 7 行 `ev-3ea8857d28b9`（ACCEPTANCE §7.5）。真实 SARIF findings 指出的 4 个 low 已全部修复（`iterdir` OSError、外部指纹脱敏、`level` 缺省 `warning`、`startLine` 缺省 1；见 ACCEPTANCE §7.4）。

### 3.3 缺口对照（P-006 §4.2.1 建议 → 现状 → 本批缺口）

| P-006 §4.2.1 建议                                                                                                              | 现状（P-005 后）                             | 本批缺口/决策                                                                                                                |
| ------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `status`/`manifest.terminal_state` 归一化（success→ok；partial/completed_with_errors→failed；completed_with_warnings→ok+告警） | 仅 RPC `completed`→ok 规则                   | 新增 OCR 状态表 + fail-closed 未知状态；SARIF 由 `invocation.executionSuccessful` 推导（partial 限制登记 §4.3）              |
| `llm{provider,model}`、`trace_id`、`session_id` → `model/provider/traceId/sessionId`                                           | 无对应字段                                   | 记录新增 4 字段；缺失统一 `unknown`（与 P-005 `station=unknown` 同口径）                                                     |
| `summary{...}` → `usage` 子对象 + `budgetExceeded`                                                                             | 无                                           | `usage` 映射 8 个数值/耗时字段；`budget_exceeded` → 顶层 `budgetExceeded`（仅 true 时写）                                    |
| `comments[]` → `files` 去重 + `findings[]` + `summary` 总数/最高严重度                                                         | 无                                           | `files` 去重保序截 50；`findings` 最多 20 条、`findingCount` 记总数；`summary` 记 `findings/max`                             |
| `manifest`/`groups`/`warnings`/`retry_report` → 覆盖度与告警；`warnings` 非空在 `summary` 明示                                 | 无                                           | `warnings[]` 最多 10 条（`file: message` 脱敏截 200），`summary` 记 `warnings=<总数>`                                        |
| SARIF `partialFingerprints["ocrFinding/v1"]`；JSON 无指纹需自算                                                                | 无                                           | SARIF 用 `ocrFinding/v1`（缺失自算）；JSON 按 `path                                                                          | startLine | endLine | category | content` 算 16hex |
| 原始 JSON 文件 → `digest`（sha256）+ `tool` + `runId`（`trace_id` 或 digest 截断）+ `append_unique` 按 `runId` 去重            | `append_unique` 已有，仅 `cluster.task` 使用 | `digest=sha256:<64hex>`；`tool=ocr.review`；`runId=trace_id` 否则 `ocr-<digest 前 16hex>`；复用 `append_unique(key="runId")` |
| 处置信号（CodeReviewBench/ICSE 2027 锚点）                                                                                     | 无                                           | OCR 产物无采纳信号 → 诚实记 `disposition: "unrecorded"`（不伪造 acted/ignored）                                              |

---

## 4. 综合分析

### 4.1 关键发现总结

1. **JSON 与 SARIF 字段锚点齐备**：`jsonOutput`/`jsonSummary`/`LlmComment`/`AgentWarning`/`RunManifest` 与 `sarif.go` 结构体 + `cli-reference.md` 示例均为 T1 源码/官方文档，P-006 §4.2.1 字段表可逐项落地 [置信度 ★★★★★，E1]。
2. **状态必须 fail-closed**：`partial`、`completed_with_errors`、`failed` 与未知状态一律归一为 `failed`；`success`/`complete`/`skipped`/`completed_with_warnings` 归一为 `ok`；同时保留原始 `ocrStatus` [置信度 ★★★★★，E1 源码]。
3. **SARIF 状态有损**：`sarif.go` 将 `partial` 记为 `executionSuccessful=true` 并附 warning notification，故 SARIF partial 会映射为 `ok` + warnings；P-006 已建议「优先支持 JSON（含 summary/tokens/manifest），SARIF 作为可选输入」，本批按此实现并登记限制 [置信度 ★★★★★，E1 源码]。
4. **JSON 无指纹、SARIF 有指纹**：JSON 按 `path|startLine|endLine|category|content` 计算 16hex 稳定指纹；SARIF 取 `partialFingerprints["ocrFinding/v1"]`（含 `#n` 后缀），缺失时按同规则自算 [置信度 ★★★★★，E1]。
5. **成本与告警字段可观测**：`summary` → `usage` + `budgetExceeded`；`warnings`/notifications → `warnings[]` 且 `summary` 明示，用于 P-006 U-4/U-6 的后续成本与质量度量 [置信度 ★★★★☆，E1 源码 + P-006 §4.2.1]。
6. **处置信号不可伪造**：OCR 产物不含采纳/忽略；`disposition` 记 `unrecorded`，待 pilot/人工回写 [置信度 ★★★★★，E1 源码 + P-006 论文锚点]。
7. **复用 P-005 幂等通道**：`evidence.append_unique` 已在 FileLock 内按 `runId` 判重，OCR 导入直接复用；同一 `trace_id` 不同文件只留首条，无 `trace_id` 时由 digest 保证内容唯一 [置信度 ★★★★★，E1 源码 + 测试]。

### 4.2 技术方案空间

| 方案                                              | 说明                                                                                                                   | 评价                                                                        |
| ------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| A. MCP 包内映射模块 + service + 第 8 工具 + CLI   | `ocr_evidence.py` 纯映射；`spec_service.import_ocr_evidence` 编排；`spec_import_ocr_evidence` 与 `import-ocr-evidence` | 复用 P-005 既有白名单/错误码/`append_unique`/路径解析；Agent 与终端均可调用 |
| B. 独立脚本 `impl/scripts/import_ocr_evidence.py` | 与 MCP 包解耦只走 CLI                                                                                                  | Bot/结构化会话无法经 MCP 触发；错误码/路径解析重复实现                      |
| C. 仅扩展 `spec_record_evidence` 手工填写         | 不写转换器                                                                                                             | 不满足 P-006 §6.2 建议；字段易错、无去重、无法解析 JSON/SARIF               |

### 4.3 研究空白与限制

- 真实 OCR JSON 与真实 SARIF 产物（空 results、2 findings、partial 共 3 份）已于 2027-01-02 全部取证并导入（E1，见 §3.2.3 / ACCEPTANCE §7/§7.5）；无剩余真实样本 E5；`partial` 有损映射经真实样本验证与登记一致。
- SARIF 状态/严重度有损（见 §3.2.2）：`partial` 与 `skipped` 均 `executionSuccessful=true`（分别记 `ok`+warnings / `ok`），`level=error` 合并 critical/high（映射为 `high`，丢失 critical 区分）；状态/严重度保真优先 JSON。
- OCR 质量/成本基线（precision/recall/actionability/cost per confirmed bug）未测（P-006 U-4）。

---

## 5. 幻觉抑制审查（Step 2 Review）

### 5.1 来源验证

| 引用/声明                                                           | 验证方式                                                                                                                              | 状态                                    |
| ------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- |
| `jsonOutput`/`jsonSummary`/`LlmComment`/`AgentWarning` 字段名与类型 | 读 `output.go` L288-L356、`review.go` L6-L21、`pool.go` L28-L32                                                                       | ✅                                      |
| 状态语义（manifest terminal_state / warnings / budget_exceeded）    | 读 `output.go` L379-L431、`manifest.go` L159-L170、`cli-reference.md` L302-L313                                                       | ✅                                      |
| SARIF 结构、level 映射、指纹规则、invocation 语义                   | 读 `sarif.go` L19-L347                                                                                                                | ✅                                      |
| 证据链路字段/上限/`append_unique` 语义                              | 读 `evidence.py`、`spec_service.py`、`tools.py`、schema                                                                               | ✅                                      |
| 基线 59/59 Python 与 11/11 Node                                     | 本批开工实跑（E1）                                                                                                                    | ✅                                      |
| 真实 OCR 产物字段                                                   | 2027-01-02 真实 JSON 产物（v1.15.7 / A 站 Qwen）导入核对；真实 SARIF 产物（空 results + 2 findings + partial）已导入核对（§7.3/§7.5） | ✅（JSON + SARIF，含 partial；E5 关闭） |

### 5.2 技术声明验证

| 声明                                                  | 验证状态                                      |
| ----------------------------------------------------- | --------------------------------------------- |
| `append_unique` 可按任意 `runId` 跨 kind 判重         | ✅ 读码 + 既有测试 + 本批 service 测试        |
| `evidence._prepare` 透传任意附加字段（schema 需列名） | ✅ 读码 + P-005 证据行                        |
| 记录 64KB 上限可容纳 20 findings + 10 warnings        | ✅ 读码估算 + 合成证据行（3 行均远小于 64KB） |

### 5.3 待修正项

- [x] 无阻塞项；SARIF partial 限制已在 §3.2.2/§3.2.3/§4.3 显式登记，真实样本核对见 ACCEPTANCE §7/§7.5（E5 已关闭）。

---

## 6. 对设计的输入

### 6.1 可用技术方案

采用方案 A（§4.2）：新增 `ocr_evidence.py`（`discover_outputs/read_output/map_output`），`spec_service.import_ocr_evidence` 编排并复用 `evidence.append_unique`，`tools.py` 新增第 8 工具 `spec_import_ocr_evidence`，`__main__.py` 新增 `import-ocr-evidence`，`EVIDENCE_KINDS` 加 `ocr.review`，schema 增 OCR 可选字段。

### 6.2 关键约束

1. 仅 stdlib + 既有 `filelock`；Python ≥3.10；`pathlib` + `utf-8-sig`；无平台分支。
2. 不修改 Orca 核心 `src/` 与 `D:\open-code-review-main`；变更限定 `examples/plugins/spec-workflow/**`。
3. 诚实降级：缺失字段写 `unknown`；`disposition` 写 `unrecorded`；未知状态 fail-closed；坏文件进 `errors` 且 `ok=false`。
4. 幂等：同一 `runId` 至多一条 `ocr.review`；复用 `append_unique` 锁内判重。
5. 兼容：`evidence.append` 既有行为不变（仅把 `_redact` 公开为 `redact` 供 findings 复用）；旧记录无需迁移。
6. 测试节制：只补映射/状态/去重/工具/协议的必要用例，放既有 `tests/` discover 面。

### 6.3 风险

| 风险                                | 缓解                                                                                                                                                        |
| ----------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 真实 OCR 产物字段与源码/文档有差异  | 只依赖 `status`/`comments`（JSON）与 `version/runs`（SARIF）必需面；其余容错读取；真实 JSON 与 SARIF 样本已复核（2027-01-02），SARIF partial 真实场景留 U-1 |
| findings 过多导致记录超 64KB        | `findings` 截 20 条、`message` 截 200、`warnings` 截 10 条；`findingCount` 记总数                                                                           |
| SARIF partial 被误报为 ok           | 文档显式登记限制，建议状态敏感场景用 JSON；`warnings` 保留 notification                                                                                     |
| 同 `trace_id` 多份文件（重试/重跑） | `append_unique` 按 `runId` 只留首条，汇总 `skipped` 明示                                                                                                    |
| 敏感信息随 finding message 落盘     | `message`/`warnings` 复用 `evidence.redact` 脱敏                                                                                                            |

### 6.4 未决项登记（四元块）

- **U-1 真实 OCR 产物复核（P-006 U-1 剩余部分）**
  - **判据**：取得 ≥1 份真实 `ocr review --format json`（或 `--format sarif`）产物，导入产出 `ocr.review` 证据且字段/状态与源码预期一致；对 SARIF partial 行为复核
  - **触发条件**：OCR 审查臂 pilot 启动或首次拿到真实 `result.json`
  - **当前倾向**：转换器已按源码结构体与官方示例实现；2027-01-02 已取得真实 JSON 产物（`complete`/5 findings）与真实 SARIF 产物（空 results、2 findings、partial）导入验证并修复其暴露的 2 个 medium 与 4 个 low（ACCEPTANCE §7/§7.4/§7.5）；SARIF `partial` 真实行为已验证与登记一致（`ok`+warnings）；已知限制（SARIF partial/skipped 与 critical/high 有损）见 §4.3；U-1 判据全部满足
  - **证据等级**：E1（源码/官方文档锚点 + 合成 fixture 测试 + 2027-01-02 真实 JSON 与 SARIF（含 partial）产物导入）；真实样本 E5 关闭

---

## 7. 来源清单

- [`impl/mcp/spec_workflow_mcp/evidence.py`](../../impl/mcp/spec_workflow_mcp/evidence.py)
- [`impl/mcp/spec_workflow_mcp/ocr_evidence.py`](../../impl/mcp/spec_workflow_mcp/ocr_evidence.py)
- [`impl/mcp/spec_workflow_mcp/spec_service.py`](../../impl/mcp/spec_workflow_mcp/spec_service.py)
- [`impl/mcp/spec_workflow_mcp/tools.py`](../../impl/mcp/spec_workflow_mcp/tools.py)
- [`impl/mcp/spec_workflow_mcp/__main__.py`](../../impl/mcp/spec_workflow_mcp/__main__.py)
- [`impl/schemas/evidence-record.schema.json`](../../impl/schemas/evidence-record.schema.json)
- [`spec/p006-unresolved-research/RESEARCH.md`](../p006-unresolved-research/RESEARCH.md) §4.2.1/§6.2
- [`spec/p005-evidence-mapper/RESEARCH.md`](../p005-evidence-mapper/RESEARCH.md) §3.1/§4.1
- `D:\open-code-review-main\cmd\opencodereview\output.go` L288-L435
- `D:\open-code-review-main\cmd\opencodereview\sarif.go` L19-L347
- `D:\open-code-review-main\cmd\opencodereview\shared_flags.go` L34-L39/L116-L124
- `D:\open-code-review-main\internal\model\review.go` L6-L21
- `D:\open-code-review-main\internal\llmloop\pool.go` L28-L32
- `D:\open-code-review-main\internal\session\manifest.go` L159-L170
- `D:\open-code-review-main\pages\src\content\docs\zh\cli-reference.md` L256-L338

---

**Review 签字**: _________ 日期: _________

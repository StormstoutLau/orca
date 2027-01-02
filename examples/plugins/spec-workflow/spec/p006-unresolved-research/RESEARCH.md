---
id: p006-unresolved-research-RESEARCH
type: design
version: 1.0
status: verified
date: 2027-01-01
depends: 'SPEC-PROCESS v1.8.2, p005-evidence-mapper-RESEARCH v1.0, p003-task-collaboration-RESEARCH v2.4'
upstream: null
---

# P-006 调研：剩余未决事项的调研支撑评估与外部锚点补充

> **Feature**: P-005 U-1/U-2 与 P-003 §9 剩余未决事项
> **创建日期**: 2027-01-01
> **状态**: verified（Step 1-2 调研与 Review；RULE-5 四轮复审最终 PASS，P1=P2=P3=0，见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)）
> **补登记（2027-01-02）**: §6.1 更新 U-3/U-4/U-5/U-6 当前倾向并新增 U-7（RPC 归属注入）/U-8（OCR `disposition`）；§6.2 改为候选批次登记表（B-01～B-10）；`p008-wave-scheduler` 已立项（[RESEARCH](../p008-wave-scheduler/RESEARCH.md) / [PROGRESS](../p008-wave-scheduler/PROGRESS.md)）
> **Spec 步骤**: Step 1-2
> **批次判档**: **T3 轻批**（Layer-0 纯调研文档；零代码/零接口/零门禁/零真值源改动；裁剪理由：只做支撑评估与外部锚点补充，产出 1 份 RESEARCH.md + 评审记录，不产四文档）
> **规范权威**: `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2 + `D:\orca-main\AGENTS.md` + [`ENGINEERING_STANDARDS.md`](../../ENGINEERING_STANDARDS.md)
> **回退点**: 删除 `spec/p006-unresolved-research/`，还原 `p003-task-collaboration/RESEARCH.md` 与 `p001-orca-spec-workflow/DEVLOG.md` 两处回写即可；无代码/配置/真值源残留

---

## 0. 批前定义

| 项       | 内容                                                                                                                                          |
| -------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| 批次对象 | P-005 §6.4 的 U-1/U-2 与 P-003 §9 待办/风险表中的剩余未决事项（合并为 9 行评估、底层 12 项；见 §3.1 说明）                                    |
| 核心目标 | 逐项判断是否已有充足调研支撑；对不足项补充外部社区案例、学术资料、标准/官方文档锚点；输出未决项更新与后续批次输入                             |
| 非目标   | 不实现 OCR 转换器、分波调度器、三站切换；不改 `impl/` 代码、接口、门禁、真值源；不替用户裁决 O-184 的 S1/S2 语义                              |
| 真值源   | 仓内 P-003/P-005 文档与 `impl/` 代码；`D:\RPC`（HEAD `161cc046`）research/spec/agent-cli.ps1；`D:\open-code-review-main`；外部标准/论文（§7） |
| 回退点   | 见文首（纯文档批次）                                                                                                                          |

---

## 1. 调研目标

**核心问题**：

1. P-005 与 P-003 登记的剩余未决事项中，哪些已有充足调研支撑、哪些是「只有断言/待办、缺来源与锚点」？
2. 对不足项，外部社区案例、学术资料、标准/官方文档分别能提供什么锚点；哪些可迁移、哪些不能照搬？
3. 这些锚点如何改写未决项的判据/触发条件/当前倾向，并给出后续 T1 批次的输入与优先级？

---

## 2. 调研方法

### 2.1 使用的工具与来源

| 通道                         | 用途                              | 路径 / 查询                                                                                                                                             | 结果                                                         |
| ---------------------------- | --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| Read / Grep（T1 仓内）       | 读取 P-003/P-005 未决项与既有锚点 | `spec/p003-task-collaboration/RESEARCH.md` §9/§10.4/§16、`spec/p005-evidence-mapper/RESEARCH.md` §3.2/§6.4                                              | 列出 9 行（底层 12 项）剩余未决事项与现有支撑（§3.1）        |
| Read（T1 本机外部仓）        | OCR 产物/输出格式源码锚点         | `D:\open-code-review-main\internal\model\review.go`、`cmd\opencodereview\output.go`、`sarif.go`、`shared_flags.go`、`examples\github_actions\README.md` | JSON/SARIF 字段与格式能力（§3.2.1）                          |
| Read（T1 本机外部仓）        | RPC `needs=` 与 station 事实      | `D:\RPC\docs\research\2026-10-31_片间依赖边从观测到执行_调研.md`、`spec\graph-shard-dependency\*`、`ops\station-bin\agent-cli.ps1`                      | 10 系统官方文档调研 + S1/S2 结论 + 未实测项（§3.2.2/§3.2.3） |
| WebSearch                    | 外部资料发现                      | SARIF/SLSA/OTel/RouteLLM/FrugalGPT/HEFT/CodeReviewer/AI code review 基准                                                                                | 命中官方页与 arXiv 页（逐条 WebFetch 复核）                  |
| WebFetch                     | 官方文档/标准/arXiv abs 核验      | OASIS、SLSA、OpenTelemetry、W3C、GitHub Docs、Airflow、Argo、Slurm、Kubernetes、arXiv abs                                                               | 读取正文与元数据（§5.1）                                     |
| arXiv / Semantic Scholar API | 论文元数据与 DOI 核验             | `mcp_paper-search_search_arxiv`、`arxiv.org/abs/*`、`api.semanticscholar.org`                                                                           | 标题/作者/日期/摘要核对（§5.1）                              |

**降级链（F3）**：`mcp_english-search_search_web`（HTTP 522，3 次查询全部失败）→ `WebSearch` + `WebFetch` + `mcp_paper-search_search_arxiv` + Semantic Scholar API → 读到官方标准页/官方文档/arXiv abs/DOI 元数据；未取证项：`raw.githubusercontent.com` 的 GenAI metrics Markdown（本地抓取返回空）→ 改用 `github.com/open-telemetry/semantic-conventions-genai` 仓库页 + `model/gen-ai/spans.yaml` + release `v0.1.0` 页；未取证：OCR 真实 `result.json` 样本（未运行 `ocr review`，仅取源码结构体 T1 锚点，登记为 U-1 待实测）。

### 2.2 调研范围

- **时间范围**：工作树 `d3cc6551`（P-005 提交后）；外部来源读取日 2027-01-01。
- **领域**：AI 代码审查证据与质量度量、分布式/异构 LLM 调度与可观测性、DAG 工作流编排、多智能体协作、LLM 成本治理。
- **排除**：不运行 OCR 审查、不改 `D:\RPC` 与 `D:\open-code-review-main`、不实测跨站搬运/三站切换。

---

## 3. 调研发现

### 3.1 剩余未决事项清单与支撑评估

| 编号 | 事项（来源）                                                             | 现有支撑                                                                                                                                                                                              | 评估                                                                                     | 处置                        |
| ---- | ------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- | --------------------------- |
| R-1  | **U-1** OCR JSON → Spec evidence 转换器（P-005 §6.4）                    | 本地：P-003 §10.4 仅记命令与 `kind: ocr.review` 设想；OCR 仓有源码但 P-005 未记录字段/schema；外部：无                                                                                                | **不足**：缺 JSON/SARIF 字段锚点、映射规则、外部标准与质量度量锚点                       | §4.2.1 补充                 |
| R-2  | **U-2** 三站 station 全量覆盖（P-005 §6.4）                              | 本地：P-005 §3.2（7 样本 3/7 `station=A`、4/7 无）、`agent-cli.ps1` 写点；外部：无                                                                                                                    | **部分不足**：缺 host/instance/trace 归属标准与异构调度/路由学术锚点                     | §4.2.2 补充                 |
| R-3  | P3 第 1 项 `needs=` 分波调度器（P-003 §7/§9）                            | 本地：`D:\RPC` 2026-10-31 调研（10 系统官方文档 + S1/S2）、`spec/graph-shard-dependency` DESIGN/IMPLEMENTATION/CHECKLIST、`agent-cli.ps1` 解析/校验；外部官方文档已有；缺学术调度锚点；未实测项已登记 | **设计调研充足**；补学术锚点；未决在用户语义裁定（S1/S2）+ 实施 + 真站实测（非调研缺口） | §4.2.3 补 HEFT/MAST/AFlow   |
| R-4  | OCR recall 偏低（P-003 §9/§10.4）                                        | 本地：仅一句断言，无引用；外部：无                                                                                                                                                                    | **不足**：无量化证据与来源，无法判定 OCR 实际 precision/recall/actionability             | §4.2.4 补充并改写为可测假设 |
| R-5  | 多 Bot 群聊协作未验证（P-003 §9）                                        | 本地：P-003 §12/§13 分析；外部：无                                                                                                                                                                    | **部分不足**：缺多智能体框架与失败分类锚点                                               | §4.2.5 补充                 |
| R-6  | CodeBuddy 额度硬限制/成本治理（P-003 §9）                                | 本地：P-003 §10.2（Delegent/TokenArb/Claude Cookbook/Aider）+ §10.7 护栏；外部：缺 token 计量标准与级联成本锚点                                                                                       | **基本充足**；补标准/学术锚点                                                            | §4.2.6 补充                 |
| R-7  | 前沿模型被「跑腿」风险（P-003 §9）                                       | 本地：P-003 §10.2/§10.7 已有外部锚点（Delegent/TokenArb）                                                                                                                                             | **充足**（本批复核 Delegent/TokenArb 原文存在）                                          | 无需新增；§4.2.6 交叉引用   |
| R-8  | macOS CI 仍待补（P-003 §9）                                              | 本地：P-004 COMPAT-2/3 已按 E3 读码降级结案、fork workflow `disabled_manually`                                                                                                                        | **非调研缺口**：运维/额度限制                                                            | 维持现状，不补外部调研      |
| R-9  | 三站异构未登记 / 停 pair 影响主会话 / mistral-5-nano Preview（P-003 §9） | 本地：P-003 §11.1-11.2 的 `models.yaml`/`ports.yaml`/`agent-cli.ps1` 读码                                                                                                                             | **本地 T1 充足**；属用户裁决/运维操作                                                    | 不改；待用户裁决            |

> **计数口径**：上表 9 行为合并口径——R-1 并入 P-003 §9「证据映射工具缺失」与 P-005 U-1；R-9 并入 P-003 §9「三站异构未登记」「停 pair 影响主会话」「mistral-5-nano Preview」3 行；底层共 12 项（P-003 §9 剩余 10 行 + P-005 §6.4 U-1/U-2）。

**结论**：9 项中 2 项明显不足（R-1、R-4），1 项部分不足（R-2），1 项部分不足（R-5），1 项设计调研充足补学术锚点（R-3）、1 项基本充足补标准/学术锚点（R-6），2 项充足/非调研缺口（R-7、R-8），1 项本地充足待裁决（R-9）。

### 3.2 本地 T1 现状锚点

#### 3.2.1 OCR 产物与输出格式（`D:\open-code-review-main`，本地快照无 `.git`）

| 事实                                                                                                                                                                                                                                                 | 锚点（文件 + 行）                                                                       |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| `--format` 合法值为 `text`/`json`/`sarif`；`shared.go` 的 `isMachineReadable` 另列 `html`（L379-L381，非 CLI `--format` 合法值）                                                                                                                     | `cmd\opencodereview\shared_flags.go` L37/L119；`cmd\opencodereview\shared.go` L379-L381 |
| 审查评论结构 `LlmComment`：`path/content/suggestion_code/existing_code/start_line/end_line/thinking/category/severity`；category 词表 `bug/security/performance/maintainability/test/style/documentation/other`；severity `critical/high/medium/low` | `internal\model\review.go` L6-L21                                                       |
| JSON 顶层 `jsonOutput`：`status/llm{provider,model}/trace_id/message/summary/tool_calls/comments[]/groups/warnings/project_summary/resume/session_id/manifest/retry_report`                                                                          | `cmd\opencodereview\output.go` L332-L356                                                |
| `summary` 字段：`files_reviewed/comments/total_tokens/input_tokens/output_tokens/cache_read_tokens/cache_write_tokens/elapsed/budget_exceeded`                                                                                                       | `cmd\opencodereview\output.go` L384-L394                                                |
| `status` 终态：`success` / `completed_with_warnings` / `completed_with_errors` / `partial`（由 `manifest.terminal_state` 或 warnings 推导）                                                                                                          | `cmd\opencodereview\output.go` L379-L423                                                |
| SARIF v2.1.0 输出：`$schema`/`version`/`runs[].tool.driver.rules/results[]`（`ruleId/level/message/locations[].physicalLocation.region/fixes/partialFingerprints`）；指纹键 `ocrFinding/v1`；`invocations` 带执行状态与通知                          | `cmd\opencodereview\sarif.go` L19-L32、L34-L130                                         |
| GitHub Action 流程：`ocr review --from <merge-base> --to <head> --format json` → 解析 JSON 发 PR 评论；artifact 上传 `ocr-result.json`                                                                                                               | `examples\github_actions\README.md` L65-L66、L621                                       |
| README 推荐：`ocr review --format json --output result.json`                                                                                                                                                                                         | `README.md` L162                                                                        |

#### 3.2.2 RPC run 记录与 station 事实（`D:\RPC` HEAD `161cc046`；样本来自 P-005）

| 事实                                                                                                                                                                                                                                                           | 锚点                                                                         |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `.agent-run.json` 顶层无 `station`；`loaded_snapshot.station` 仅 3/7 样本为 `A`；`exec_host`/`arbiter_host` 全部样本有                                                                                                                                         | P-005 RESEARCH v1.0 §3.2（7 样本摘要）                                       |
| `agent-cli.ps1` 写 `$run`：`proj/task_id/cli/model/.../status/boundary/content_digest/usage/queue_s/run_s/.../accept/collect`；`exec_host`/`arbiter_host` 来自 `Resolve-D7Hosts`；`loaded_snapshot` 可选；`egress_pick.route_station` 仅在默认出网档选站时注入 | `ops\station-bin\agent-cli.ps1` L3754-L3871、L3793、L3838-L3839、L5468-L5492 |
| `judgment-record.txt` 仅 `TASK_ID/QUEUE_S/RUN_S/TASK_RC/RC_DOMAIN/ACCEPT_OK/ACCEPT_GOLDEN_OK/REVIEW_NEEDED/LOOP_DETECTED/RESUME_ATTEMPTS`，无 station                                                                                                          | P-005 RESEARCH v1.0 §3.2                                                     |

#### 3.2.3 `needs=` 分波调度（`D:\RPC` HEAD `161cc046`）

| 事实                                                                                                                                                                                                                                                                                                                               | 锚点                                                             |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| 卡面 `subject=`/`needs=` 可解析；`Resolve-SplitNeeds` 校验悬空/歧义/自指/环（exit 2），但派发循环不读 `needs`、不排波次、不传片产物                                                                                                                                                                                                | `ops\station-bin\agent-cli.ps1` L4055-L4220；调研 §1.1-§1.5      |
| 外部 10 系统官方文档调研（RPC 调研 §2 表列 10 个；标题沿称「九系统」，本批按表实数记为 10）：Airflow/Temporal/Prefect/Dask/Argo/GitHub Actions/GNU Make/Ninja/Bazel/Slurm；结论：容量是闸门不是准入（不因图大拒绝）；默认 `all_success`/failFast；「跳过」与「失败」必须分开；数据边与仅排序边在外部是一等公民，但本仓只落数据依赖 | 调研 §2/§7/§8/§9                                                 |
| 建议顺序：乙（fail-closed 拒执行）→ 甲1（Kahn 波次 + 单层最大宽度 + 失败跳过）→ 甲2（片产物回收/注入 + digest 校验）；甲1 单独不是「依赖可执行」                                                                                                                                                                                   | 调研 §0/§4/§5；spec DESIGN v1.0 §1.1/§1.3                        |
| 未实测项：跨站搬运成本/失败形态、波次墙钟收益、`needs` 语义边界（S1）、失败传播策略（S2）、层宽上界、`_validate_graph` 复用、`after=`、可配置 `all_done`                                                                                                                                                                           | 调研 §6；spec DESIGN v1.0 §1.3（S1/S2 待用户确认，status draft） |

### 3.3 缺口汇总

- **无外部来源的断言**：R-4「OCR recall 偏低」；R-1 的 OCR JSON 字段/标准映射；R-2 的 host/instance/trace 归属规范；R-5 的多智能体协作锚点。
- **有本地强调研但缺学术锚点**：R-3（`needs=` 已有 10 系统官方文档 + 本地源码/规范，缺调度算法/多智能体失败分类学术锚点）。
- **已有充分锚点**：R-7（Delegent/TokenArb 原文已复核）；R-9（本地 T1 事实）；R-8（运维限制，非调研问题）。

---

## 4. 综合分析

### 4.1 关键发现总结

1. **R-1 可落地**：OCR 的 JSON/SARIF 源码结构体（T1）与 SARIF v2.1.0、SLSA Provenance、OTel GenAI 语义约定可对齐成一套 `ocr.review` 证据字段（位置/规则/指纹/模型/token/trace/digest）；此前缺的正是字段映射与外部标准锚点 [置信度 ★★★★★，E1 本地源码 + 标准页]。
2. **R-2 的 station 归属有成熟外部模式**：OTel `service.instance.id`/`host.name`、W3C Trace Context、SLSA `builder.id`、Kubernetes Downward API `spec.nodeName` 都把「实例/来源/追踪」作为一等元数据；本仓应记录 station + host/instance + 路由来源 + trace，缺失保持 `unknown` [置信度 ★★★★☆，E1 标准/官方文档]。
3. **R-3 不缺调研，缺裁决与实施**：`D:\RPC` 2026-10-31 调研已覆盖 10 系统官方文档、S1/S2 结论与未实测项；HEFT/MAST/AFlow 只补学术锚点（异构 DAG 调度、失败分类、图工作流），不改变既有结论 [置信度 ★★★★★，E1]。
4. **R-4 应改写为可测假设**：外部证据显示 AI 代码审查工具的 precision/recall/actionability 差异大（CodeReviewBench 18 工具/500K+ PR；ICSE 2027 行动率 32.8–52.2%；Roblox 73% 采纳/91% clean sign-off 成立）；且不同家族 LLM 仍共享误差（最多 8 个不同家族 reviewer 漏掉 33–47% 人类提出的弱点、误差相关 2–4×）。异构 reviewer 必要但不充分，须配独立门禁/人工确认/度量 [置信度 ★★★★☆，E1 论文摘要]。
5. **R-6 成本治理有现成标准与学术锚点**：OTel GenAI token/用量指标、FrugalGPT（最高 98% 成本下降）、RouteLLM（>2× 成本下降）、AFlow（小模型以 4.55% 成本超 GPT-4o 于特定任务）、cost-of-a-bug（评论上限 + 每个确认严重 bug 成本）可直接映射到 `cost_policy` 字段与度量 [置信度 ★★★★☆，E1]。
6. **R-5 多 Bot 群聊有成熟框架与失败分类**：AutoGen/ChatDev/MetaGPT 的对话/角色/SOP 模式与 MAST 14 失败模式/3 类别支持 P-003「1 常驻指挥 + 临时工人」的倾向；若试点多 Bot 群聊，须先定结构化消息/SOP/验证角色与失败分类检查 [置信度 ★★★★☆，E1]。
7. **外部数字不是本仓基线**：Roblox/CodeReviewBench/ICSE 等数字只作锚点与度量设计参考，不能当作本仓 OCR 或审查臂的已验证结论；本仓仍需 pilot 实测（E5）[置信度 ★★★★★]。

### 4.2 外部锚点与可迁移机制

#### 4.2.1 R-1：OCR JSON → Spec evidence（U-1）

**本地字段锚点（T1）**：

| OCR 输出字段                                                                                                                            | 证据映射建议（供后续 T1 设计）                                                                                                                                                                      |
| --------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `status` / `manifest.terminal_state`                                                                                                    | 归一化 `status`：`success` → `ok`；`partial` / `completed_with_errors` → `failed`（fail-closed，避免把部分覆盖报成全量通过）；`completed_with_warnings` → `ok` + 告警字段；同时保留原始 `ocrStatus` |
| `llm{provider,model}`、`trace_id`、`session_id`                                                                                         | `model` / `provider` / `traceId` / `sessionId`；与 P-005 `cluster.task` 字段命名对齐                                                                                                                |
| `summary{files_reviewed,comments,total_tokens,input_tokens,output_tokens,cache_read_tokens,cache_write_tokens,elapsed,budget_exceeded}` | `usage` 子对象 + `budgetExceeded`；用于成本度量（§4.2.6）                                                                                                                                           |
| `comments[]`（`path/start_line/end_line/category/severity/content/suggestion_code/existing_code/thinking`）                             | `files` 去重路径 + `findings[]`（路径/行区间/类别/严重度/摘要）；`summary` 记总数与最高严重度；`files` 上限沿用 50                                                                                  |
| `manifest` / `groups` / `warnings` / `retry_report`                                                                                     | 覆盖度与告警字段；`warnings` 非空时在 `summary` 明示；`truncated` 语义与 P-005 对齐                                                                                                                 |
| SARIF `partialFingerprints["ocrFinding/v1"]`（`--format sarif`）                                                                        | 稳定指纹/去重键候选；JSON `comments[]` 本身无指纹，若用 JSON 需按 `path+start_line+end_line+category+content` 计算稳定哈希或改用 SARIF                                                              |
| 原始 JSON 文件                                                                                                                          | `digest`（sha256）+ `tool`（如 `ocr.review`）+ `runId`（`trace_id` 或 digest 截断）；`evidence.append_unique` 按 `runId` 去重                                                                       |

**外部标准锚点（T1）**：

| 标准/官方文档                                                                                                                       | 关键内容                                                                                                                                                                                                                                                                                                                                                           | 对 U-1 的可迁移点                                                                                                                               |
| ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| OASIS SARIF v2.1.0 Plus Errata 01（OASIS Standard，2023-08-28）                                                                     | 静态分析结果交换格式：`runs[].tool.driver.rules`、`results[]`（`ruleId/level/message/locations/fixes/partialFingerprints`）、`invocations`/通知                                                                                                                                                                                                                    | OCR 已支持 `--format sarif`（`sarif.go`）；转换器应接受 SARIF 与 JSON 两种输入，SARIF 提供标准位置/规则/指纹，JSON 提供 summary/manifest/tokens |
| SLSA Build Provenance v1.2（Approved）                                                                                              | `predicateType: https://slsa.dev/provenance/v1`；`builder.id` 标识可信构建平台；`buildDefinition`/`resolvedDependencies`/`subject` 与 digest 描述「何处/何时/如何产生」                                                                                                                                                                                            | 证据记录应绑定工具版本、仓库 commit/diff 范围（`from`/`to`）、原始 JSON 摘要；「谁产出、基于什么输入」可核                                      |
| OpenTelemetry GenAI Semantic Conventions（`semantic-conventions-genai` 仓库，schema `semconv-genai-dev/X.Y.Z-dev`；release v0.1.0） | span 属性：`gen_ai.operation.name`、`gen_ai.request.model`、`gen_ai.provider.name`、`gen_ai.response.model`、`gen_ai.usage.input_tokens`/`output_tokens`/`cache_read.input_tokens`、`gen_ai.conversation.id`；metrics：`gen_ai.client.inference.usage.input_tokens`/`output_tokens`/`cache_read.input_tokens`/`cache_write.input_tokens`/`reasoning.output_tokens` | 与 OCR `llm`/`summary` token/`session_id`/`trace_id` 字段对齐；为后续跨 Orca/RPC/OCR 的用量与成本归因提供命名参考                               |
| W3C Trace Context（W3C Recommendation，2021-11-23）                                                                                 | `traceparent` 头：`version-trace-id-parent-id-trace-flags`；跨服务传播上下文                                                                                                                                                                                                                                                                                       | OCR `trace_id` 与 Orca/RPC run 的 trace 关联；证据可沿链路回查（Orca 会话 → RPC run → OCR 审查）                                                |

**学术/行业锚点（T1）**：

| 来源                                                                            | 关键读数（来源摘要/原文要点）                                                                                                                                                                      | 对 U-1 的可迁移点                                                                                              |
| ------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| CodeReviewBench（arXiv:2611.26942，2026-11-20）                                 | 500K+ judged PRs、18 tools；以「开发者是否采纳（acted/ignored）」为 revealed preference；precision 排名与离线基准一致；随工具更新持续刷新                                                          | `ocr.review` 证据应记录每条 finding 的处置信号（采纳/忽略）与工具版本，才能跨版本比较；不能只看评论数          |
| ICSE 2027 SEIP 经验报告（arXiv:2612.24188，2026-12-15）                         | 10,000 OSS + 12,000 Atlassian 评论；32.8%–52.2% 有定论的评论被采纳；actionability 网关在 95% validation-recall 策略下保留 95.2% 被采纳评论、过滤 22.3% 未被采纳评论                                | 证据 schema 需含 `disposition`/`actioned` 与过滤原因；可用「行动率」而非仅「发现数」评估审查臂                 |
| Roblox AI 代码审查（arXiv:2612.17494，2026-12-09）                              | 400,000+ PR、350M+ 行、30,000+ 次/周；工程师采纳 73% findings；91% clean sign-off 成立；15,000+ PR 在护栏下自动合入；平均审查成本降 >86%、中位延迟 3× 改善                                         | 生产级审查臂需记录 per-finding 处置、clean sign-off 可靠性、成本/延迟；「干净通过」本身也要可验证              |
| 系统性综述（arXiv:2508.18003，2025-08-25）                                      | 691 篇筛选 → 24 篇研究（2015-05 至 2024-04）；任务定义、数据集、评价指标高度不一致                                                                                                                 | 先定统一 evidence schema/字段词表，再谈跨工具对比；否则读数不可比                                              |
| Second Opinions or Echoes?（arXiv:2612.05742，2026-12-03）                      | 1,404 篇投稿/6 会议；最多 8 个不同家族 LLM reviewer 仅相当于 2.4–3.0 个人类 reviewer；漏掉 33–47% 人类提出的弱点；错误相关性是人类 2–4 倍，且讨论后仍持续；测试 6 种补救                           | 异构 reviewer 必要但不充分：证据需记录 reviewer 家族/独立性与分歧；不能把单一 OCR 或单一 reviewer 通过当作完备 |
| When AI Reviews Its Own Code（arXiv:2606.28438，2026-06-26；v2 2026-10-12）     | 递归微调三 regime：无审查、模型无关外生门（编译/静态检查）、AI 自门（困惑度/自评分）；AI 自门会退化到「橡皮图章」（接受分升高而正确率下降）；外生验证可保留可执行性                                | 审查门必须是外生/独立信号（编译、测试、静态检查、异构 reviewer），不能只信模型自评；证据应区分 gate 类型       |
| Review Beats Planning（arXiv:2603.03406，2026-03-03）                           | 代码专家生成 + 推理模型审查：90.2% pass@1，高于 GPT-4o 87.2%/O1 Preview 89.0%；规格丰富问题增益 +9.8pp vs 精简 +2.3pp（542 题）                                                                    | 审查臂与生成臂分离；证据记录规则/规格上下文（`rule.json`/diff 范围）与审查效果相关                             |
| FlashCodeReview（arXiv:2612.45092，2026-12-28）                                 | 广度优先证据收集 + General/Scenario 双 agent 并行检查 + PR 级综合验证/同根因合并；比 SOTA 基线 7.3× 加速、每 PR token 少 97.1%                                                                     | 审查证据应保留证据/依赖引用与同根因合并；多臂并行审查可降成本                                                  |
| What does it cost an AI reviewer to find a bug?（arXiv:2612.25690，2026-12-16） | 7 模型/150 基准 PR + 160 历史 + 20 新 PR；无评论上限时高 effort 多找 bug 但评论也更多；设 2 条评论上限后高 effort 每匹配 bug 成本上升；建议审查前设评论上限并按「每个人类确认的严重 bug 成本」度量 | 证据应记录评论上限、token/成本、确认 bug 数；评估指标应为 cost per confirmed serious bug，而非评论数           |
| CodeReviewer（arXiv:2203.09095，2022）                                          | 预训练模型覆盖代码变更质量估计、审查评论生成、代码改进三任务；9 语言真实数据                                                                                                                       | 自动化审查的经典任务切分；OCR 评论可对应「评论生成/改进建议」字段                                              |

**可迁移 / 不可照搬**：

- 可迁移：JSON + SARIF 双格式输入；字段对齐（trace/model/tokens/digest/位置/指纹）；把「采纳/忽略」处置与成本指标纳入证据；外生门 + 异构 reviewer；同根因合并。
- 不可照搬：Roblox/CodeReviewBench/ICSE 的数字不是本仓基线；OCR JSON `comments[]` 无 SARIF 指纹（需 SARIF 或自算）；不把「异构 reviewer」当作完备解（共享误差仍存在）；不把单一 OCR 通过当作充分审查。

#### 4.2.2 R-2：三站 station 归属（U-2）

**外部标准锚点（T1）**：

| 标准/官方文档                                             | 关键内容                                                                                                                                 | 对 U-2 的可迁移点                                                                                                |
| --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| OpenTelemetry Resource Service 语义约定（semconv 1.46.0） | `service.instance.id` 对 `service.instance` 为 Required，用于区分水平扩展的同一服务实例；`service.name`/`service.namespace` 标识逻辑服务 | 区分「逻辑 station（A/B/C）」与「具体实例/host」；证据记录应同时有 station 与 host/instance，缺失记 `unknown`    |
| OpenTelemetry Resource Host 语义约定（semconv 1.46.0）    | `host.name`/`host.id`/`host.arch`；`host.id` 要求唯一、可重复、持久（优先云实例 ID → VM ID → OS machine ID）                             | `exec_host`/`arbiter_host` 已有；可补 `host.id` 或等价稳定标识；避免把显示名当唯一 ID                            |
| W3C Trace Context（REC 2021-11-23）                       | `traceparent` 跨服务传播 `trace-id`/`parent-id`/`trace-flags`                                                                            | 让 Orca 任务 → RPC `agent-cli` → 站上 worker → OCR → evidence 可沿 trace 关联；解决「同任务跨跳」归因            |
| SLSA Build Provenance v1.2（Approved）                    | `builder.id` 标识执行平台；`subject` + digest 绑定产物                                                                                   | 将 `exec_host`/`arbiter_host`/station 视为 builder 身份的一部分；记录 `digest` 与来源，不靠事后猜测              |
| Kubernetes Downward API（官方文档，读取 2027-01-01）      | Pod 可通过 env/volume 读取 `spec.nodeName`（所在节点）、`metadata.name`/`metadata.namespace` 等字段                                      | 平台在运行时向工作负载注入节点/实例身份是成熟模式；RPC 应在 run 记录写盘时注入 station/host 事实（而非事后推断） |

**学术锚点（T1）**：

| 来源                                          | 关键读数（来源摘要/原文要点）                                                                   | 对 U-2 的可迁移点                                                         |
| --------------------------------------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| RouteLLM（arXiv:2406.18665，ICLR 2025）       | 用偏好数据训练路由器在强/弱 LLM 间动态选择；某些场景成本降 >2× 而不损质量；模型替换后仍具迁移性 | 路由决策（选了哪站/哪模型）应记录；否则无法按路由归因成本与质量           |
| FrugalGPT（arXiv:2305.05176，2023-05-09）     | LLM cascade：以组合模型按查询分流；匹配最佳单模型性能的同时成本降最高 98%，或同成本准确率 +4%   | 站/模型分层（强/弱）与 cascade 需要记录命中层级/站；与 `cost_policy` 对应 |
| Orca（USENIX OSDI 2022，pp.521–538）          | iteration-level scheduling + selective batching；GPT-3 175B 上同延迟吞吐提升 36.9×              | 不同站/引擎的调度与吞吐特性不同；station/model 是性能归因与调度的必要维度 |
| HEFT（IEEE TPDS 2002，DOI 10.1109/71.993206） | 面向异构处理器的 HEFT/CPOP 列表调度：按 upward rank 选任务并分配到最早完成时间的处理器          | 异构站/模型应作为调度输入；station 归属数据为后续分波调度提供反馈         |

**可迁移 / 不可照搬**：

- 可迁移：station + host/instance + route source + trace 四元归属；缺失写 `unknown`；记录路由决策与 digest；`--station` 仅作显式兜底。
- 不可照搬：不引入 OTel/K8s/SLSA 全套栈（本仓外部复用 N/A，仅借字段语义）；不把 `loaded_snapshot` 当唯一 station 来源（样本仅 3/7）；不从 `exec_host` 猜站（`exec_host` 是执行机，station 是路由站，语义不同）。

#### 4.2.3 R-3：`needs=` 分波调度器（P3 第 1 项）

**已有本地调研结论（T1，`D:\RPC` HEAD `161cc046`）**：

- 现状：`needs=` 已解析并做完整性校验（悬空/歧义/自指/环），但派发循环不读 `needs`；`merged-output.txt` 是子进程日志拼接而非片产物归并；分片卡不继承 `evidence-manifest`；容量判据是总片数而非单层最大宽度（调研 §1）。
- 外部 10 系统官方文档结论：容量是闸门不是准入（Airflow pool / Argo parallelism / Slurm `%` / GHA max-parallel / Make `-j` / Ninja `-j` / Bazel `--jobs` 均排队，不因图大拒绝）；默认失败传播压倒性 `all_success`/failFast；`Skipped` 与 `Failed` 分开表示；Make 环依赖丢边继续是反面教材（调研 §2/§8/§9）。
- 分期建议：乙（fail-closed 拒执行）→ 甲1（Kahn 波次 + 单层最大宽度 + 上游失败下游 `SPLIT_SKIPPED`）→ 甲2（片产物回收/注入 + digest 校验）；甲1 单独不是「依赖可执行」（调研 §4/§5）。
- 待用户裁定：S1 `needs=` = 数据依赖（撤销 2026-10-16「零影响」口径）；S2 固定 `all_success`；未确认前不实施（`spec/graph-shard-dependency/DESIGN.md` §1.3，status draft）。

**外部官方文档核验（T1，读取 2027-01-01）**：

| 官方文档                              | 核验到的关键语义                                                                                              |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| GitHub Docs：Using jobs in a workflow | `jobs.<job_id>.needs` 指定前置 job；前置失败/跳过 → 依赖链全部跳过（除非 `if: always()` 等条件表达式）        |
| Apache Airflow Docs：Dags             | 任务依赖/触发规则；DAG 定义任务执行顺序与条件                                                                 |
| Argo Workflows Docs：DAG              | `dependencies` 声明 DAG；默认 failFast（一个任务失败后不再调度新任务）；可 `failFast:false`                   |
| Slurm `sbatch` man page               | 依赖/队列语义；「Other than the batch script itself, Slurm does no movement of user files」（产物搬运需自建） |

> 其余 6 系统（Make/Ninja/Bazel/Dask/Temporal/Prefect）的官方文档 URL 已在 `D:\RPC` 调研 §7/§10 列出，本批抽检一致，不重复列全表。

**学术锚点（T1）**：

| 来源                                                 | 关键读数（来源摘要/原文要点）                                                                                         | 对 R-3 的可迁移点                                                                              |
| ---------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| HEFT（IEEE TPDS 2002，DOI 10.1109/71.993206）        | 异构处理器有界任务调度：HEFT 按 upward rank 选任务并分配给最早完成时间处理器；CPOP 用上下行秩和选关键任务             | 波次/层宽判据与异构站调度可参考列表调度优先级；支持「单层最大宽度 + 站能力」而非总片数         |
| MAST（arXiv:2503.13657，2025-03-17；v3 2025-10-26）  | 1600+ traces / 7 MAS 框架；14 个失败模式，3 大类（系统设计、代理间失配、任务验证）；kappa=0.88                        | 支持显式验证门与失败传播：上游失败必须阻断下游、下游不能拿空输入硬跑；把「验证」作为独立类别   |
| AFlow（arXiv:2410.10762，2024-10-14；v4 2025-04-15） | 把 agentic workflow 表示为代码图（LLM 节点 + 边），用 MCTS 搜索；平均 +5.7%；小模型在特定任务以 4.55% 成本超过 GPT-4o | 图工作流/波次编排是有效方向；节点-边模型与成本路由可结合；但本仓仍按 ADR-0004 不引入常驻调度器 |

**可迁移 / 不可照搬**：

- 可迁移：`needs=` 作为数据依赖（S1）；先 fail-closed 拒绝再波次调度；单层最大宽度判据；固定 `all_success` 且 `Skipped ≠ Failed`；主控显式搬运产物并校验 digest。
- 不可照搬：中心调度器/共享产物仓库（违反 ADR-0004 零 daemon）；Make 环依赖丢边；Argo 分支 Skipped 放行（本仓 `SPLIT_SKIPPED` 只由上游失败引起，不得放行下游）。
- 评估：**调研支撑充足**；剩余是用户裁定 S1/S2、实施（乙→甲1→甲2）与真站实测（调研 §6 未实测项），不是调研缺口。

#### 4.2.4 R-4：OCR recall / 审查质量（改写为可测假设）

**结论**：原 P-003「OCR precision 高但 recall 低」无来源，应改写为可测假设：**「在本仓真实 diff 上，OCR 的 precision/recall/actionability 与成本尚未测量；需用 pilot 取得基线，并与异构 reviewer/人工确认对比」**（2027-01-02 首轮 pilot 基线见 [U4-QUALITY-PILOT.md](./U4-QUALITY-PILOT.md)）。

外部证据支持：

1. **工具间差异大且需持续度量**：CodeReviewBench（arXiv:2611.26942）用 500K+ judged PR / 18 tools 的开发者采纳信号做基准，并随工具更新持续刷新；说明「某工具 precision/recall 高低」是版本/仓库相关的实测结论，不是固定属性。
2. **行动率而非评论数是核心指标**：ICSE 2027 经验报告（arXiv:2612.24188）32.8–52.2% 有定论评论被采纳；actionability 网关可保留 95.2% 被采纳评论、过滤 22.3% 未采纳评论。Roblox（arXiv:2612.17494）73% findings 被采纳、91% clean sign-off 成立。
3. **异构 reviewer 必要但不充分**：Second Opinions（arXiv:2612.05742）最多 8 个不同家族 LLM reviewer 仍漏 33–47% 人类提出的弱点，错误相关性 2–4×；When AI Reviews Its Own Code（arXiv:2606.28438）显示 AI 自门会退化为橡皮图章 → 需外生门/独立证据/人工确认。
4. **成本与评论上限**：cost-of-a-bug（arXiv:2612.25690）建议审查前设评论上限，按「每个人类确认严重 bug 的成本」度量；高 effort 未必更省。
5. **审查臂设计参考**：FlashCodeReview（arXiv:2612.45092）General/Scenario 双 agent + PR 级综合验证/同根因合并，7.3× 加速、token 少 97.1%；Review Beats Planning（arXiv:2603.03406）代码专家生成 + 推理模型审查在规格丰富问题上增益更大（+9.8pp vs +2.3pp）。
6. **任务/指标标准化不足**：系统性综述（arXiv:2508.18003）691 篇筛出 24 篇，任务/数据集/指标高度不一致 → 先统一 evidence schema。

**对审查臂/证据的输入**：记录 `disposition`（acted/ignored/unknown）、`reviewerFamily`、`gateType`（外生门/自评/人工）、`commentLimit`、`tokens`/`cost`、`confirmedBugs`；用 precision/recall/actionability/cost per confirmed bug 评估；不把单一 OCR 或单一 LLM reviewer 当完备。

#### 4.2.5 R-5：多 Bot 群聊协作

| 来源                                | 关键内容                                                                                                                                | 对 R-5 的启示                                                             |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| AutoGen（arXiv:2308.08155）         | 多 agent 可对话、可定制，支持人类参与与多种对话模式；把复杂 LLM 工作流统一为 agent 对话                                                 | 群聊需明确对话协议/角色/人类入口，不是简单多开 Bot                        |
| ChatDev（arXiv:2307.07924）         | 虚拟软件公司：设计/编码/测试/文档四阶段，角色含程序员、代码审查者、测试工程师；chat chain 拆分原子子任务；communicative dehallucination | 角色分工 + 分阶段对话可降低幻觉；需有审查/测试角色                        |
| MetaGPT（arXiv:2308.00352）         | 把 SOP 编码进提示；共享消息池 + 订阅机制 + 结构化输出；模块化输出校验减少复合错误                                                       | 结构化消息/SOP/共享池是群聊可扩展的关键；对应 P-003「常驻只留指挥」的边界 |
| MAST（arXiv:2503.13657）            | 14 失败模式/3 类别（系统设计、代理间失配、任务验证）；1600+ traces                                                                      | 群聊试点前先定义失败分类检查与验证角色                                    |
| Second Opinions（arXiv:2612.05742） | 最多 8 个不同家族 LLM 仍有共享误差（漏 33–47% 人类弱点）                                                                                | 多 Bot 投票/群聊不等于独立验证；需异构 + 独立证据 + 人工                  |

**结论**：外部框架支持「有协议/SOP/验证角色的多 agent 协作」，但不支持「多常驻 Bot 群聊自动更好」；P-003 倾向（1 常驻指挥 + 临时任务卡工人）保持；若做群聊试点，按 T1/T3 批次先定义结构化消息与失败检查（本仓实测仍 E5）。

#### 4.2.6 R-6/R-7：成本治理与「前沿被跑腿」

- **已有锚点复核（T1）**：Delegent（arXiv:2611.33098，2026-11-24）前沿模型保持控制、把简单子任务委派给本地 SLM，27B FP8 使长程编码前沿成本降 67%、agentic search 降 59%，2B SLM 降 66%；TokenArb（arXiv:2612.48596，2026-12-30）前沿/小模型非对称测试时扩展，每任务便宜 34–65%、每美元解决任务数 1.4–2.9×。
- **新增标准锚点（T1）**：OpenTelemetry GenAI 语义约定提供 token/用量指标命名（`gen_ai.usage.input_tokens`/`output_tokens`/`cache_read.input_tokens`；metrics `gen_ai.client.inference.usage.input_tokens` 等），可作为 `cost_policy`/用量台账字段参考。
- **新增学术锚点（T1）**：FrugalGPT（最高 98% 成本下降匹配最佳模型或 +4% 准确率同成本）；RouteLLM（>2× 成本下降不损质量）；AFlow（小模型以 4.55% 成本在特定任务超 GPT-4o）；cost-of-a-bug（评论上限、每个确认严重 bug 成本）。
- **结论**：R-6 基本充足并已补锚点；R-7 已有外部锚点，无需新增。`cost_policy` 落地时建议记录 `routeDecision`（alias/station/model）、`usage`（tokens/cost）、`budgetExceeded`、`commentLimit`、`confirmedBugs`，按任务/模型/站聚合。

### 4.3 研究空白

1. **本仓实测空白（E5）**：OCR 在本仓 diff 上的 precision/recall/actionability/成本；多 Bot 群聊真实交互（peer request/审批 dock）；三站 B/C 站 station 覆盖。
2. **实施/实测空白（非调研）**：`needs=` 的 S1/S2 用户裁定、乙→甲1→甲2 实现、跨站产物搬运成本与波次墙钟收益（`D:\RPC` 调研 §6）。
3. **外部数字不可直接迁移**：Roblox/CodeReviewBench/ICSE 等为外部基线；本仓需自己的 pilot 读数。

---

## 5. 幻觉抑制审查（Step 2 Review）

### 5.1 引用验证表（F4）

| 引用                                            | ID                                                                                                        | 验证方式                     | 状态      | 命中或差异                                                                             |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ---------------------------- | --------- | -------------------------------------------------------------------------------------- |
| OASIS SARIF v2.1.0 Plus Errata 01               | https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html                                          | WebFetch 官方页              | ✅ 已验证 | 标题/日期（2023-08-28）命中；OCR `sarif.go` 声明对齐该 schema                          |
| SLSA Build Provenance v1.2                      | https://slsa.dev/spec/v1.2/build-provenance                                                               | WebFetch 官方页              | ✅ 已验证 | Status Approved；`builder.id`/`buildDefinition`/`resolvedDependencies` 命中            |
| OpenTelemetry Resource Service                  | https://opentelemetry.io/docs/specs/semconv/resource/service/                                             | WebFetch 官方页              | ✅ 已验证 | `service.instance.id` Required；`service.name`/`service.namespace` 命中                |
| OpenTelemetry Resource Host                     | https://opentelemetry.io/docs/specs/semconv/resource/host/                                                | WebFetch 官方页              | ✅ 已验证 | `host.name`/`host.id`/`host.arch` 命中                                                 |
| OpenTelemetry GenAI semconv                     | https://github.com/open-telemetry/semantic-conventions-genai + `model/gen-ai/spans.yaml` + release v0.1.0 | WebFetch 仓库/raw/release 页 | ✅ 已验证 | 属性名与 release metrics 名命中；文档 raw Markdown 抓取为空（改用仓库页/YAML/release） |
| W3C Trace Context                               | https://www.w3.org/TR/trace-context/                                                                      | WebFetch 官方页              | ✅ 已验证 | W3C Recommendation 2021-11-23；`traceparent`/`trace-id`/`trace-flags` 命中             |
| GitHub Actions `needs`                          | https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-jobs              | WebFetch 官方页              | ✅ 已验证 | `jobs.<job_id>.needs`、失败/跳过传播、`always()` 命中                                  |
| Apache Airflow Dags                             | https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html                             | WebFetch 官方页              | ✅ 已验证 | Task Dependencies / 触发规则命中                                                       |
| Argo Workflows DAG                              | https://argo-workflows.readthedocs.io/en/latest/walk-through/dag/                                         | WebFetch 官方页              | ✅ 已验证 | `dependencies`/failFast 命中                                                           |
| Slurm `sbatch`                                  | https://slurm.schedmd.com/sbatch.html                                                                     | WebFetch 官方页              | ✅ 已验证 | 依赖/队列与「不移动用户文件」命中                                                      |
| Kubernetes Downward API                         | https://kubernetes.io/docs/concepts/workloads/pods/downward-api/                                          | WebSearch + WebFetch 任务页  | ✅ 已验证 | `spec.nodeName`/`metadata.name`/`metadata.namespace` 命中                              |
| CodeReviewBench                                 | arXiv:2611.26942（v1，2026-11-20）                                                                        | WebFetch abs 页              | ✅ 已验证 | 标题/日期/摘要数字（500K+ PRs、18 tools）命中                                          |
| ICSE 2027 actionability 经验报告                | arXiv:2612.24188（v1，2026-12-15）                                                                        | WebFetch abs 页              | ✅ 已验证 | 32.8%–52.2% actioned；95.2%/22.3% 命中                                                 |
| Roblox AI code review                           | arXiv:2612.17494（v1，2026-12-09）                                                                        | WebFetch abs 页              | ✅ 已验证 | 400,000+ PR、73%、91%、15,000+、成本 -86%、延迟 3× 命中                                |
| 系统性综述（MCR automation）                    | arXiv:2508.18003（v1，2025-08-25）                                                                        | WebFetch abs 页              | ✅ 已验证 | 691 篇筛选/24 篇研究（2015-05 至 2024-04）命中                                         |
| Second Opinions or Echoes?                      | arXiv:2612.05742（v2，2026-12-03）                                                                        | WebFetch abs 页              | ✅ 已验证 | 1,404 投稿/6 会议；漏 33–47%；误差相关 2–4× 命中                                       |
| When AI Reviews Its Own Code                    | arXiv:2606.28438（v2，2026-10-12）                                                                        | WebFetch abs 页              | ✅ 已验证 | 三 regime；AI self-gate 退化/橡皮图章命中                                              |
| Review Beats Planning                           | arXiv:2603.03406（v1，2026-03-03）                                                                        | WebFetch abs 页              | ✅ 已验证 | 90.2% pass@1；+9.8pp vs +2.3pp；542 题命中                                             |
| FlashCodeReview                                 | arXiv:2612.45092（v1，2026-12-28）                                                                        | WebFetch abs 页              | ✅ 已验证 | General/Scenario 双 agent；7.3×；97.1% token 减少命中                                  |
| What does it cost an AI reviewer to find a bug? | arXiv:2612.25690（v1，2026-12-16）                                                                        | WebFetch abs 页              | ✅ 已验证 | 7 模型；150+160+20 PR；评论上限与 cost per bug 建议命中                                |
| CodeReviewer                                    | arXiv:2203.09095（v1/v2，2022）                                                                           | WebSearch + arXiv 页         | ✅ 已验证 | 三任务（质量估计/评论生成/代码改进）；9 语言命中                                       |
| RouteLLM                                        | arXiv:2406.18665（v4，2025-02-23）                                                                        | WebFetch abs 页              | ✅ 已验证 | 路由器/偏好数据；成本降 >2× 命中                                                       |
| FrugalGPT                                       | arXiv:2305.05176（v1，2023-05-09）                                                                        | WebFetch abs 页              | ✅ 已验证 | cascade；最高 98% 成本下降或 +4% 准确率命中                                            |
| Orca（OSDI 2022）                               | https://www.usenix.org/conference/osdi22/presentation/yu                                                  | WebFetch USENIX 页           | ✅ 已验证 | pp.521–538；iteration-level scheduling；36.9× 吞吐命中                                 |
| HEFT                                            | DOI:10.1109/71.993206                                                                                     | Semantic Scholar API         | ✅ 已验证 | 标题/作者（Topcuoglu/Hariri/Wu）/TPDS 2002 命中                                        |
| MAST                                            | arXiv:2503.13657（v3，2025-10-26）                                                                        | WebFetch abs 页              | ✅ 已验证 | 1600+ traces；14 modes/3 categories；kappa 0.88 命中                                   |
| AFlow                                           | arXiv:2410.10762（v4，2025-04-15）                                                                        | WebFetch abs 页              | ✅ 已验证 | 代码图 + MCTS；+5.7%；4.55% 成本命中                                                   |
| AutoGen                                         | arXiv:2308.08155（v1）                                                                                    | WebSearch + arXiv 页         | ✅ 已验证 | 多 agent 对话/人类参与命中                                                             |
| ChatDev                                         | arXiv:2307.07924（v3）                                                                                    | WebSearch + arXiv 页         | ✅ 已验证 | 四阶段/角色/chat chain 命中                                                            |
| MetaGPT                                         | arXiv:2308.00352（v6）                                                                                    | WebSearch + arXiv 页         | ✅ 已验证 | SOP/共享消息池/结构化消息命中                                                          |
| Delegent                                        | arXiv:2611.33098（v1，2026-11-24）                                                                        | WebFetch abs 页              | ✅ 已验证 | 前沿保持控制 + SLM 子代理；成本 -67%/-59%/-66% 命中                                    |
| TokenArb                                        | arXiv:2612.48596（v1，2026-12-30）                                                                        | WebFetch abs 页              | ✅ 已验证 | 非对称 TTS；便宜 34–65%；每美元任务数 1.4–2.9× 命中                                    |

> 说明：上述外部引用均给出可解析 ID；其中 4 条（CodeReviewer/AutoGen/ChatDev/MetaGPT）经 WebSearch 命中 arXiv 页核对，其余经 WebFetch/API 直接解析；未取证项（OCR 真实 `result.json` 样本）已在 §2.1 降级链与 §4.3 登记为 E5；2027-01-02 后续已取得真实 JSON 与 3 份真实 SARIF（含 partial）产物并导入 P-007 evidence（`ev-90d109115c3e`/`ev-b75da6b55330`/`ev-f0ecc59f7fe8`/`ev-3ea8857d28b9`，见 P-007 ACCEPTANCE §7/§7.5），真实样本 E5 关闭；质量度量（U-4）仍 E5。

### 5.2 技术声明验证

| 声明                                                | 依据                                                                                                                                                                                                                                                                      | 状态                                       |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| OCR 支持 json/sarif 输出且结构体字段如 §3.2.1       | 本地源码 + 官方 README                                                                                                                                                                                                                                                    | ✅ E1                                      |
| `needs=` 现有 10 系统官方文档与 S1/S2 结论          | `D:\RPC` 调研 §7/§8/§9/§10 + 本批抽检 4 份官方页                                                                                                                                                                                                                          | ✅ E1                                      |
| 本仓 7 样本 station 3/7 A、4/7 无                   | P-005 RESEARCH §3.2 + P-005 evidence                                                                                                                                                                                                                                      | ✅ E1                                      |
| 外部数字（Roblox/ICSE/CodeReviewBench 等）仅作锚点  | 各论文摘要原文                                                                                                                                                                                                                                                            | ✅ E1（外部基线，非本仓实测）              |
| OCR 在本仓 diff 上的 precision/recall/actionability | 2027-01-02 首轮 pilot（1 diff/3 runs + 1 复跑）：JSON 全量 precision 5/5、serious 2/2、actionability 5/5、cost 516,458 tokens/303.3s per confirmed serious bug；并集 5/6（serious 2/3）；单跑 recall 相对并集 0–100% 波动（[U4-QUALITY-PILOT.md](./U4-QUALITY-PILOT.md)） | E1（首轮基线）；真 recall 与异构对比 ⚠️ E5 |

### 5.3 待修正项

- [x] P-003 §9「OCR recall 偏低」无来源 → 本批改写为可测假设（§4.2.4），并在 P-003 §9 回写指向 P-006。
- [x] P-003 §9「证据映射工具缺失」OCR 部分无字段/标准锚点 → §3.2.1/§4.2.1 补齐。
- [x] P-003 §9「`needs=` 依赖执行未实现」缺学术锚点 → §4.2.3 补 HEFT/MAST/AFlow，并注明本地调研已充足。
- [x] P-003 §9「多 Bot 群聊/成本治理」补外部锚点 → §4.2.5/§4.2.6。

**RULE-4 声明**：本调研由 DeepSeek-V4.1-Flash 同一会话编写与自查（单 Agent 自查）。**RULE-5 异基座复审**：由 Qwen 3.8 Flash Next 四轮完成，最终 **PASS（P1=P2=P3=0）**，见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。**F5（先失败记录）**：N/A（本批为 T3 纯文档调研，无代码/fixture 改动）。

---

## 6. 对后续批次的输入

### 6.1 未决项更新（四元块）

- **U-1 OCR JSON → Spec evidence 转换器**（P-005 U-1 更新）
  - **判据**：取得 ≥1 份真实 `ocr review --format json`（或 `--format sarif`）产物，产出 `kind: ocr.review` 证据（含 `tool`/`model`/`traceId`/`digest`/`files`/`findings`/`disposition`），`spec_evidence` 可读，重复导入按 `runId` 去重
  - **触发条件**：P4 OCR 审查臂试点启动，或首次拿到真实 `result.json`
  - **当前倾向**：P-007（T1）已实现 JSON/SARIF 转换器与导入工具；2027-01-02 经 A 站 halogen Qwen（OCR v1.15.7）真实运行取得 `status=complete` JSON 产物并导入 `ev-90d109115c3e`，同步修复其 findings 指出的 2 个 medium 与 4 个 low；另取得 3 份真实 SARIF 产物（空 results、2 findings、partial）并导入 `ev-b75da6b55330`/`ev-f0ecc59f7fe8`/`ev-3ea8857d28b9`；真实样本 E5 关闭，U-1 判据全部满足
  - **证据等级**：E1（本地源码/标准锚点 + P-007 实现 + 2027-01-02 真实 JSON 与 SARIF（含 partial）产物导入）；真实样本 E5 关闭

- **U-2 三站 station 覆盖**（P-005 U-2 更新）
  - **判据**：B/C 站派发的 `.agent-run.json` 带可提取 station（`loaded_snapshot` 或 `egress_pick`）≥1 例；或记录 `stationSource` + `host`/`instance` + `traceId`；缺失仍诚实 `unknown`
  - **触发条件**：三站异构切换完成或下一次多站派发
  - **当前倾向**：P-009（T1）已实现第二分支：`cluster.task` 记录补 `stationSource`（`loaded_snapshot`/`egress_pick`/`explicit`/`unknown`）+ `host`（`exec_host`）+ `instance`（`instance_id`→`session_id`→`unknown`）+ `traceId`（`trace_id`→`unknown`），缺失诚实 `unknown`；`egress_pick` 取实际派发站 `chosen`（回退 `route_station`）；`--station` 仅显式兜底且重复导入不改写既有归属；2027-01-02 导入 10 行证据（7 真实 A 站样本：host 7/7=`scott-lau-NEX.local`、instance/traceId 7/7=`unknown`、stationSource loaded_snapshot 3/unknown 4；3 行合成 fixture：egress_pick→C、explicit C、instance_id/trace_id，**非真实 B/C 站派发**）；真实 B/C 站覆盖仍待派发（E5）；RPC 侧注入 `trace_id`/`instance_id` 属后续 RPC 批次（已登记为 U-7）
  - **证据等级**：E1（本地源码锚点 + 7 真实 A 站样本 + 合成 fixture + 单测）；三站真实 B/C 覆盖 E5

- **U-3 `needs=` 分波调度器**（P3 第 1 项更新）
  - **判据**：用户确认 S1/S2；按 `D:\RPC` 调研「乙→甲1→甲2」实施且每期门禁绿；真站验证依赖片读到上游产物且摘要校验生效
  - **触发条件**：用户在 `O-184` 批复 `spec/graph-shard-dependency/DESIGN.md` §1.3 两条语义裁定
  - **当前倾向**：**P-008 已立项**（2027-01-02，[RESEARCH](../p008-wave-scheduler/RESEARCH.md) / [PROGRESS](../p008-wave-scheduler/PROGRESS.md)）：整合 `D:\RPC` 2026-10-31 调研与 §4.2.3 锚点，按「乙（fail-closed 拒执行）→甲1（Kahn 波次+层宽+失败跳过）→甲2（片产物回收/注入+digest 校验）」分期；**2027-01-02 用户批复 S1/S2 与边界**（`needs=` = 数据依赖、固定 `all_success`、实施边界优先 `D:\RPC` 侧）；DESIGN 见 [DESIGN](../p008-wave-scheduler/DESIGN.md) v1.0（Step 3-4）；**实施已落（四提交已推送 origin/main，`5bd3d009..b32157f5`）**（`D:\RPC` 提交 `8aee7616` 乙 / `1c848948` 甲1 / `74eb5726` 甲2 / `b32157f5` 收尾（T9+ERR-7）；夹具 `FM_GOLDEN_TEST pass=863 fail=0`；`rpc_check --quick` PASS；CHECKLIST 41 项 = 40 通过 + 0 失败 + 1 待办）；待办：真站实测（U-3-T，E5）（T9 台账回写与 `SPLIT_TRANSFER_FAIL` 补测已于 `b32157f5` 关闭）
  - **证据等级**：E1（本地调研 + 官方文档 + 学术锚点）；实施/真站实测 E5

- **U-4 OCR 审查质量度量**（原「OCR recall 偏低」更新）
  - **判据**：在真实 PR/diff 上测出 OCR 的 precision/recall/actionability 与 cost per confirmed serious bug，并与异构 reviewer/人工确认对比
  - **触发条件**：OCR 审查臂 pilot（可与 U-1 同批或紧随）
  - **当前倾向**：首轮 pilot 已执行（2027-01-02，[U4-QUALITY-PILOT.md](./U4-QUALITY-PILOT.md)）：1 diff（`fe1312f4`，6 文件）+ R1/R2/R3 + R4；JSON 全量 precision 5/5、serious 2/2、actionability 5/5、cost 516,458 tokens/303.3s per confirmed serious bug；跨运行并集 precision 5/6（serious 2/3，唯一未确认项 U6 为刻意 fail-closed）、cost 1,210,739 tokens/666.9s；单跑 recall 相对并集 0–100% 波动（R1 5/5、R2 2/5、R3 2/5、R4 0/3）；异构 reviewer 对比与独立人工真值 recall 未做（E5）；工具化：`spec_workflow_mcp ocr-quality` 可复算并输出 `u4-pilot/report.json`（跨运行聚类 + 指标，见 U4-QUALITY-PILOT §7）；续轮 pilot 已登记为候选 B-03（≥3 独立 diff、异构 reviewer、独立人工真值、`commentLimit`/`--analysis`/`--no-filter`）；`disposition` 采集已登记为 U-8
  - **证据等级**：E1（首轮 pilot 实测 + 实施者确认/修复）；真 recall 与异构对比 E5

- **U-5 多 Bot 群聊协作**
  - **判据**：完成一次真实群聊/多 Bot 协作试点并记录 peer request/审批结果；按 MAST 失败分类检查无阻塞项
  - **触发条件**：出现需要多 Bot 群聊的真实需求（当前仅 1 常驻指挥 Bot）
  - **当前倾向**：保持「1 常驻指挥 + 临时任务卡工人」；若试点，先定结构化消息/SOP/验证角色与失败检查；已登记为候选 B-06（触发未到）
  - **证据等级**：E1（外部框架/失败分类锚点）；本仓 E5

- **U-6 成本治理（CodeBuddy 额度硬限制）**
  - **判据**：`cost_policy` 配置生效，记录每任务 `routeDecision`/`usage`/`cost`/`commentLimit`/`confirmedBugs` 并按模型/站聚合
  - **触发条件**：进入 P4 成本治理批次或首次触发额度告警
  - **当前倾向**：沿用 Delegent/TokenArb/FrugalGPT/RouteLLM 结论 + OTel GenAI 用量字段；按 cost per confirmed bug 度量；已登记为候选 B-05
  - **证据等级**：E1（外部锚点）；本仓配置 E5

- **U-7 RPC 侧归属注入（`trace_id`/`instance_id`）**（2027-01-02 补登记）
  - **判据**：`D:\RPC\ops\station-bin\agent-cli.ps1` 写盘 `.agent-run.json` 含 `trace_id` 与 `instance_id`（或等价字段）≥1 例；P-009 映射器导入后 `traceId`/`instance` 非 `unknown`
  - **触发条件**：`D:\RPC` 仓启动归属注入批次并获用户授权
  - **当前倾向**：RPC 侧在 run 写盘时注入（K8s Downward API 模式 + W3C Trace Context）；P-009 映射器已预留读取位（`trace_id`→`traceId`、`instance_id`→`instance`）；本仓不改 `D:\RPC` 直至立项（候选 B-02）
  - **证据等级**：E1（P-009 DESIGN §10.2 + `agent-cli.ps1` grep 0 命中）；真实注入样本 E5

- **U-8 OCR `disposition`/`actioned` 处置信号**（2027-01-02 补登记）
  - **判据**：`kind: ocr.review` 证据的 `disposition` 非恒 `unrecorded`（记录 acted/ignored/unknown 及来源），且有 ≥1 真实处置样本
  - **触发条件**：U-4 续轮 pilot 或成本治理批次启动（首次采集真实采纳/忽略信号）
  - **当前倾向**：P-007 固定 `unrecorded` 不伪造；schema 扩展 `disposition` 来源字段（人工/IDE 反馈/PR 评论），并入候选 B-04
  - **证据等级**：E1（本文件 §4.2.1 建议 + CodeReviewBench/ICSE 2027 锚点）；真实处置样本 E5

### 6.2 候选批次登记表（2027-01-02 补立项登记）

> 状态口径：**已立项** = 有批次目录与 PROGRESS；**已登记未立项** = 有锚点与触发条件、无批次目录（触发驱动，不排队）；**非独立批次** = 随事件/裁决自然关闭；**上游提案** = 属主仓/上游，本 fork 不改核心。
> 批次号：`p008-wave-scheduler` 已占用；其余候选未编号，立项时取下一个可用号（当前下一个为 P-010）。

| 编号 | 候选批次                                                    | 状态                                                                                | 档位         | 目标                                                                                    | 输入/锚点                                             | 触发条件                                                                                                                                                                     |
| ---- | ----------------------------------------------------------- | ----------------------------------------------------------------------------------- | ------------ | --------------------------------------------------------------------------------------- | ----------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| B-01 | [`p008-wave-scheduler`](../p008-wave-scheduler/RESEARCH.md) | **已实施**（`D:\RPC` 四提交已推送 origin/main；离线绿；T9/ERR-7 已关闭；待真站 E5） | T1           | 按 `D:\RPC` 结论落 `needs=` 乙→甲1→甲2，或 Orca 侧分波调度兜底                          | §4.2.3 + `D:\RPC` 调研/spec + P-008 RESEARCH/DESIGN   | 已触发并实施（四提交 `8aee7616`/`1c848948`/`74eb5726`/`b32157f5`，已推送 origin/main）；T9 台账回写与 `SPLIT_TRANSFER_FAIL` 补测已于 `b32157f5` 关闭；待真站实测 E5（U-3-T） |
| B-02 | RPC 归属注入（`trace_id`/`instance_id`，`D:\RPC` 仓）       | 已登记未立项（跨仓）                                                                | T1（RPC 仓） | run 写盘注入 trace/instance，闭合 P-009 映射器读取位                                    | U-7 + P-009 DESIGN §10.2                              | `D:\RPC` 授权立项                                                                                                                                                            |
| B-03 | OCR 质量度量续轮 pilot                                      | 已登记未立项                                                                        | T1/实验      | ≥3 独立 diff、异构 reviewer、独立人工真值、`commentLimit`/`--analysis`/`--no-filter`    | U-4 + [U4-QUALITY-PILOT.md](./U4-QUALITY-PILOT.md) §5 | 异构基座可用 + 独立人工评审                                                                                                                                                  |
| B-04 | OCR `disposition`/`actioned` 记录                           | 已登记未立项（可并入 B-03/B-05）                                                    | T1           | `ocr.review` 记录真实处置信号与来源                                                     | U-8 + §4.2.1                                          | 首次采集真实采纳/忽略信号                                                                                                                                                    |
| B-05 | 成本治理 `cost_policy`                                      | 已登记未立项                                                                        | T1           | 配置 `cost_policy` 并记录 `routeDecision`/`usage`/`cost`/`commentLimit`/`confirmedBugs` | U-6 + §4.2.6                                          | P4 成本治理批次或首次额度告警                                                                                                                                                |
| B-06 | U-5 多 Bot 群聊试点                                         | 已登记未立项（触发未到）                                                            | T1/实验      | 真实群聊/多 Bot 协作试点并记录 peer request/审批结果                                    | U-5 + §4.2.5                                          | 出现多 Bot 群聊真实需求                                                                                                                                                      |
| B-07 | g4/B1 上游提案（structured 会话派发 `agent.tool.after`）    | 已登记未立项（上游提案）                                                            | 上游提案     | 主进程 journal 层派发 hook（B1；B2 已否决）                                             | P-003 §15                                             | 上游受理或本 fork 决定原型                                                                                                                                                   |
| B-08 | U-2 真实 B/C 站覆盖（E5）                                   | 已登记（非独立批次）                                                                | —            | 真实 B/C 派发样本关闭 E5                                                                | U-2 + P-009                                           | 三站异构切换或下一次多站派发                                                                                                                                                 |
| B-09 | 三站异构未登记 / 停 pair / mistral-5-nano Preview           | 已登记（用户裁决/运维）                                                             | —            | `ROUTE_TABLE`/`JUDGE_TABLE` 补条目、三站切换评估                                        | P-003 §9/§11、本文件 §6.3                             | 用户裁决                                                                                                                                                                     |
| B-10 | P-002 §8 可选/上游（MIMALLOC 对比、Rolldown 上游复现）      | 已登记未立项（低优先）                                                              | —            | `MIMALLOC_PURGE_DELAY` 对比；Rolldown panic 最小复现                                    | P-002 §8                                              | 出现回退或复现                                                                                                                                                               |

> **计数口径**：10 项 = 已立项 1（B-01）+ 已登记未立项 6（B-02～B-06、B-10）+ 上游提案 1（B-07）+ 非独立批次 1（B-08）+ 用户裁决/运维 1（B-09）。
> **已完成对照**：原表第 1 项 `p007-ocr-evidence-mapper`（已验收）、第 3 项 `p009-station-attribution`（已验收）、第 4 项 OCR 首轮 pilot（已执行并工具化，续轮见 B-03）；U-1 已关闭。

### 6.3 不改项说明

- **macOS CI 仍待补**：运维/额度限制，P-004 已按 E3 结案；非调研缺口。
- **三站异构未登记 / 停 pair 影响主会话 / mistral-5-nano Preview**：P-003 §11 已有本地 T1 事实与代价分析；属用户裁决与运维操作，本批不改。
- **前沿模型被「跑腿」风险**：P-003 §10.2/§10.7 已有 Delegent/TokenArb 外部锚点（本批复核原文存在），无需新增。

---

## 7. 来源清单（F1/F2）

> 日期格式：`发布 YYYY-MM-DD / 读取 2027-01-01`；无发布日期的官方文档标「发布未标注」；内部文件以版本 + 行号区间标注。所有外部引用均为 T1（一手：标准/官方文档/论文原文/源码）；WebSearch 摘要仅作发现线索，结论均以 WebFetch/API 命中的原文页为准。

### 7.1 仓内 / 本机 T1 来源

| 来源                                                                        | 层  | 日期                              | 版本 / 行号                                                                         |
| --------------------------------------------------------------------------- | --- | --------------------------------- | ----------------------------------------------------------------------------------- |
| `spec/p003-task-collaboration/RESEARCH.md` §9/§10.4/§16                     | T1  | 发布 2027-01-01 / 读取 2027-01-01 | v1.9（本批回写后）                                                                  |
| `spec/p005-evidence-mapper/RESEARCH.md` §3.2/§6.4                           | T1  | 发布 2027-01-01 / 读取 2027-01-01 | v1.0                                                                                |
| `D:\open-code-review-main\internal\model\review.go`                         | T1  | 读取 2027-01-01                   | 本地快照（无 `.git`）L6-L21                                                         |
| `D:\open-code-review-main\cmd\opencodereview\output.go`                     | T1  | 读取 2027-01-01                   | 本地快照 L332-L356、L372-L435                                                       |
| `D:\open-code-review-main\cmd\opencodereview\sarif.go`                      | T1  | 读取 2027-01-01                   | 本地快照 L19-L32、L34-L130                                                          |
| `D:\open-code-review-main\cmd\opencodereview\shared_flags.go` / `shared.go` | T1  | 读取 2027-01-01                   | 本地快照 L37/L119；L379-L381                                                        |
| `D:\open-code-review-main\examples\github_actions\README.md` / `README.md`  | T1  | 读取 2027-01-01                   | 本地快照 L65-L66/L621；L162                                                         |
| `D:\RPC\docs\research\2026-10-31_片间依赖边从观测到执行_调研.md`            | T1  | 发布 2026-10-31 / 读取 2027-01-01 | v1.0，§0-§10                                                                        |
| `D:\RPC\spec\graph-shard-dependency\{DESIGN,IMPLEMENTATION,CHECKLIST}.md`   | T1  | 发布 2026-10-31 / 读取 2027-01-01 | v1.0（draft/pending）                                                               |
| `D:\RPC\ops\station-bin\agent-cli.ps1`                                      | T1  | 读取 2027-01-01                   | `D:\RPC` HEAD `161cc046`；L3754-L3871、L3793、L3838-L3839、L4055-L4220、L5468-L5492 |

### 7.2 外部标准 / 官方文档

| 来源                                           | 层  | 日期                              | 版本 / ID                                                                                                                                             |
| ---------------------------------------------- | --- | --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| OASIS SARIF v2.1.0 Plus Errata 01              | T1  | 发布 2023-08-28 / 读取 2027-01-01 | OASIS Standard incorporating Approved Errata；https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html                                        |
| SLSA Build Provenance                          | T1  | 发布未标注 / 读取 2027-01-01      | SLSA v1.2（Approved）；https://slsa.dev/spec/v1.2/build-provenance                                                                                    |
| OpenTelemetry Resource Service / Host 语义约定 | T1  | 发布未标注 / 读取 2027-01-01      | semconv 1.46.0；https://opentelemetry.io/docs/specs/semconv/resource/service/ 、`/host/`                                                              |
| OpenTelemetry GenAI Semantic Conventions       | T1  | 读取 2027-01-01                   | repo `semantic-conventions-genai`；release v0.1.0；schema `semconv-genai-dev/X.Y.Z-dev`；https://github.com/open-telemetry/semantic-conventions-genai |
| W3C Trace Context                              | T1  | 发布 2021-11-23 / 读取 2027-01-01 | W3C Recommendation；https://www.w3.org/TR/trace-context/                                                                                              |
| GitHub Docs：Using jobs in a workflow          | T1  | 发布未标注 / 读取 2027-01-01      | https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-jobs                                                          |
| Apache Airflow Docs：Dags                      | T1  | 发布未标注 / 读取 2027-01-01      | https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html                                                                         |
| Argo Workflows Docs：DAG                       | T1  | 发布未标注 / 读取 2027-01-01      | https://argo-workflows.readthedocs.io/en/latest/walk-through/dag/                                                                                     |
| Slurm `sbatch` man page                        | T1  | 发布未标注 / 读取 2027-01-01      | https://slurm.schedmd.com/sbatch.html                                                                                                                 |
| Kubernetes Docs：Downward API                  | T1  | 发布未标注 / 读取 2027-01-01      | https://kubernetes.io/docs/concepts/workloads/pods/downward-api/                                                                                      |

### 7.3 学术论文 / 行业报告

| 来源                                                                                         | 层  | 日期                              | 版本 / ID                                                                             |
| -------------------------------------------------------------------------------------------- | --- | --------------------------------- | ------------------------------------------------------------------------------------- |
| CodeReviewBench                                                                              | T1  | 发布 2026-11-20 / 读取 2027-01-01 | arXiv:2611.26942v1                                                                    |
| From Open Source to Industry（ICSE 2027 SEIP）                                               | T1  | 发布 2026-12-15 / 读取 2027-01-01 | arXiv:2612.24188v1                                                                    |
| Scaling Engineering Judgment at Roblox                                                       | T1  | 发布 2026-12-09 / 读取 2027-01-01 | arXiv:2612.17494v1                                                                    |
| Previously on... Automating Code Review                                                      | T1  | 发布 2025-08-25 / 读取 2027-01-01 | arXiv:2508.18003v1                                                                    |
| Second Opinions or Echoes?                                                                   | T1  | 发布 2026-12-03 / 读取 2027-01-01 | arXiv:2612.05742v2                                                                    |
| When AI Reviews Its Own Code                                                                 | T1  | 发布 2026-06-26 / 读取 2027-01-01 | arXiv:2606.28438v2（2026-10-12）                                                      |
| Review Beats Planning                                                                        | T1  | 发布 2026-03-03 / 读取 2027-01-01 | arXiv:2603.03406v1                                                                    |
| FlashCodeReview                                                                              | T1  | 发布 2026-12-28 / 读取 2027-01-01 | arXiv:2612.45092v1                                                                    |
| What does it cost an AI reviewer to find a bug?                                              | T1  | 发布 2026-12-16 / 读取 2027-01-01 | arXiv:2612.25690v1                                                                    |
| CodeReviewer                                                                                 | T1  | 发布 2022 / 读取 2027-01-01       | arXiv:2203.09095                                                                      |
| RouteLLM                                                                                     | T1  | 发布 2024-06-26 / 读取 2027-01-01 | arXiv:2406.18665v4（2025-02-23）                                                      |
| FrugalGPT                                                                                    | T1  | 发布 2023-05-09 / 读取 2027-01-01 | arXiv:2305.05176v1                                                                    |
| Orca: A Distributed Serving System for Transformer-Based Generative Models                   | T1  | 发布 2022-07 / 读取 2027-01-01    | USENIX OSDI 2022 pp.521–538；https://www.usenix.org/conference/osdi22/presentation/yu |
| Performance-Effective and Low-Complexity Task Scheduling for Heterogeneous Computing（HEFT） | T1  | 发布 2002 / 读取 2027-01-01       | DOI:10.1109/71.993206（IEEE TPDS）                                                    |
| Why Do Multi-Agent LLM Systems Fail?（MAST）                                                 | T1  | 发布 2025-03-17 / 读取 2027-01-01 | arXiv:2503.13657v3（2025-10-26）                                                      |
| AFlow                                                                                        | T1  | 发布 2024-10-14 / 读取 2027-01-01 | arXiv:2410.10762v4（2025-04-15）                                                      |
| AutoGen                                                                                      | T1  | 发布 2023-08 / 读取 2027-01-01    | arXiv:2308.08155                                                                      |
| ChatDev                                                                                      | T1  | 发布 2023-07 / 读取 2027-01-01    | arXiv:2307.07924                                                                      |
| MetaGPT                                                                                      | T1  | 发布 2023-08 / 读取 2027-01-01    | arXiv:2308.00352                                                                      |
| Delegent                                                                                     | T1  | 发布 2026-11-24 / 读取 2027-01-01 | arXiv:2611.33098v1                                                                    |
| Token Arbitrage（TokenArb）                                                                  | T1  | 发布 2026-12-30 / 读取 2027-01-01 | arXiv:2612.48596v1                                                                    |

---

**Review 签字**: _________ 日期: _________

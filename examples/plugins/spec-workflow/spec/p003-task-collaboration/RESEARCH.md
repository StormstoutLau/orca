---
id: p003-task-collaboration-RESEARCH
type: design
version: 2.4
status: in-review
date: 2027-01-02
depends: [p001-orca-spec-workflow-DEVLOG, p002-rolldown-oom-RESEARCH]
upstream: null
---

# P-003 Spec Workflow + Orca Agent 协作 + RPC 框架任务派发策略

> **Spec 步骤**: Step 1-2
> 批次：`p003-task-collaboration`（诊断轻批，T3 口径）
> 时间：2026-12-30（v1.1 修正 2026-12-31；v1.2 追加 2026-12-31；v1.3 补档 2026-12-31；v1.4 验证 2026-12-31；v1.6 g4 评估 2027-01-01；v1.7 P2 执行 2027-01-01；v1.8 P3-2/3 执行 2027-01-01；v1.9 P-006 调研支撑评估 2027-01-01；v2.0 P-007 OCR 证据映射 2027-01-01；v2.1 真实 OCR 产物取证 2027-01-02；v2.2 U-4 OCR 质量 pilot 2027-01-02；v2.3 P-009 station 归属增强 2027-01-02；v2.4 补立项与登记 2027-01-02）
> 裁剪说明：纯调研/分析，零运行时与接口变更；四件套合并为本文件，后续若实施去重升级再补 DESIGN/CHECKLIST。
> **v1.1 修正**：§10 替换原“3 类常驻角色 + 任务级临时 agent”提案，改为“前沿闭源指挥 + 开源/本地执行 + 确定性审查臂（OpenCodeReview）+ 异构评审”。§0 第 4 条与 §7 路线图已同步修订。
> **v1.2 追加**：§11 分析如何借本地集群 RPC 框架派发子代理任务，以及把“B+C 加载 dsv41 + A 加载 qwen3.8-flash-next”转换为“三站独立加载 mistral-5-nano / qwen3.8-flash-next / glm-5.3-flash 三个异构基座”的可行性、缺口与落地步骤。
> **v1.3 补档**：§12 补档 New Agent vs New Bot 功能价值分析；§13 补档 RPC 原生派发 vs Orca 编排的优点与不可替代性（此前仅对话分析，未落档）。
> **v1.4 验证**：§14 记录 P1 单 Bot 全流程实测：`Spec Commander` 完成 `spec_status → spec_step → spec_gate → spec_audit → spec_evidence`，门禁记录落盘；同时发现 Bot 结构化会话不触发 `agent.tool.after`（自动 evidence 未新增）与 `spec.status.strict` 硬编码 false 两个缺口。
> **v1.5 关闭（12-31 晚）**：g1 新增 `spec_record_evidence`（MCP 第 6 个工具）、g2 `SpecStatus.strict` 读便携 config `strictGate`、g3 P-002/DEVLOG 标注旧 dev 参数；§14.6 记录 Bot 复跑：evidenceCount 1→2（`ev-5780ca15248d`）、strict=true、gate passed。
> **v1.6 g4 评估（2027-01-01）**：§15 评估 structured/Bot 会话派发 `agent.tool.after`：对比 B1（主进程 journal 层观察 `tool-call` 终态后 `notifyPluginHook`，推荐）与 B2（保留 hook 环境+会话身份，改动面大否决）；结论作为上游提案，不先改核心，插件侧 `spec_record_evidence` 保留为兼容路径。
> **v1.7 P2 执行（2027-01-01）**：§16 记录 P2 第 1-4 项落地：注册 `orca-main`、Step 1 调研卡与 `.agentsync`、单卡冒烟（`agent-out/202701011339241152`）、串行 vs 并行 wall-clock（108.8s vs 48.5s，2.24×）；限制：当前仅 A 站 8080 就绪，并行为 A 站路由双引擎，非 A/B/C 三站扇出。
> **v1.8 P3-2/3 执行（2027-01-01）**：§17 记录 P-005 批次落地 RPC `agent-out/<ts>/.agent-run.json` → Spec evidence 转换器（`kind: cluster.task`，带 `station/model/runId/digest`）：MCP 第 7 工具 `spec_import_rpc_evidence` + CLI `import-rpc-evidence` + 锁内幂等 `append_unique`；7 个真实样本导入 7 条 `cluster.task`（重跑 `skipped=7`），`spec_evidence` 可见并行分片；OCR JSON 转换器留作 P-005 U-1。
> **v1.9 P-006 调研支撑评估（2027-01-01）**：§18 记录 P-006（T3 纯调研）对 §9 剩余未决事项的支撑评估与外部锚点补充：U-1 补 OCR JSON/SARIF 源码字段 + SARIF/SLSA/OTel + 10 篇论文锚点；U-2 补 OTel/W3C/SLSA/K8s + RouteLLM/FrugalGPT/Orca/HEFT；`needs=` 评估为设计调研充足（`D:\RPC` 2026-10-31 调研）并补 HEFT/MAST/AFlow；「OCR recall 偏低」改写为可测假设并补外部证据；多 Bot/成本治理补锚点。
> **v2.0 P-007 OCR 证据映射（2027-01-01）**：§19 记录 P-007（T1 完整管线）落地 OCR `--format json|sarif` → Spec evidence 转换器（`kind: ocr.review`，MCP 第 8 工具 `spec_import_ocr_evidence` + CLI `import-ocr-evidence`，复用 `append_unique` 按 `runId` 幂等）；3 个合成 fixture 导入 3 条 `ocr.review`；真实 OCR 产物复核仍 E5（P-006 U-1 剩余部分）。
>
> **v2.1 真实 OCR 产物取证（2027-01-02）**：P-007 经 A 站 halogen Qwen（OCR v1.15.7）真实运行 `ocr review --format json` 取得 `status=complete` 产物（5 findings）并导入第 4 行 `ev-90d109115c3e`；修复 OCR findings 指出的 2 处 SARIF 映射（`endLine` 缺省回退 `startLine`、多 run 汇总 + 全 run invocation fail-closed）；真实 JSON 与真实 SARIF（3 份：空 results + 2 findings + partial）样本均已导入（evidence 共 7 行），真实样本 E5 关闭（P-006 U-1 关闭）。
>
> **v2.2 U-4 OCR 质量 pilot（2027-01-02）**：P-006 U-4 首轮 pilot 落地（[U4-QUALITY-PILOT.md](../p006-unresolved-research/U4-QUALITY-PILOT.md)）：1 diff（`fe1312f4`，6 文件）+ 3 次运行 + 1 次修复后复跑；JSON 全量 precision 5/5、serious 2/2、actionability 5/5、cost 516,458 tokens/303.3s per confirmed serious bug；跨运行并集 precision 5/6（serious 2/3，U6 为刻意 fail-closed）、cost 1,210,739 tokens/666.9s；单跑 recall 相对并集 0–100% 波动（R1 5/5、R2 2/5、R3 2/5、R4 0/3）；真 recall（独立人工真值）与异构 reviewer 对比仍 E5。
>
> **v2.3 P-009 station 归属增强（2027-01-02）**：§20 记录 P-009（T1 完整管线）为 `cluster.task` 证据补 `stationSource`（四档来源）/`host`/`instance`/`traceId`（缺失诚实 `unknown`），修正 `egress_pick` 取实际派发站 `chosen`（回退 `route_station`），明确 `--station` 仅显式兜底且重复导入不改写既有归属；10 行证据（7 真实 A 站样本 + 3 合成 fixture，**非真实 B/C 站派发**）；真实三站覆盖仍 E5（P-006 U-2 第二分支满足）。
>
> **v2.4 补立项与登记（2027-01-02）**：§21 记录未立项调研补立项与登记：`p008-wave-scheduler` 已立项（RESEARCH / PROGRESS，阻塞 O-184 S1/S2）；P-006 §6.1 新增 U-7（RPC 归属注入）/U-8（OCR `disposition`）四元块并更新 U-3/U-4/U-5/U-6，§6.2 改为候选批次登记表（B-01～B-10：已立项 1 / 已登记未立项 6 / 上游提案 1 / 非独立或裁决 2）。

## 0. 结论摘要

1. **Spec Workflow 插件不自动驱动 Agent** —— 它提供“状态查询 + 门禁校验 + 证据记录 + 可选拦截”，Agent 必须在常驻指令里显式调用 `spec_status/spec_step/spec_gate/spec_audit`。
2. **Orca 协作三层**：Bot（持久身份/多入口） → Structured Agent Session（编排/派发） → Bot Dispatch（树状追踪/身份判定）。
3. **RPC 框架三机集群铁律**：每站 1 并发、跨站 ≤3、readonly 共享锁、实现独占 worktree、分波调度兜底 `needs=`。
4. **成本策略**：默认本地模型（OpenCode/llama.cpp）跑调研/设计/实现/门禁；仅“异构评审/疑难任务” escalation 到 CodeBuddy/Claude Code，设硬性额度上限（如每批次 ≤3 次）。
5. **证据统一**：Orca `agent.tool.after` + RPC `agent-out` + OCR review 三轨回收，映射为 Spec evidence（`kind: cluster.task` / `ocr.review`）。
6. **v1.1 修正（见 §10）**：不做“3 类常驻角色 + 任务级临时 agent”；改为 **前沿闭源模型指挥（规划/裁决/疑难）+ 开源/本地模型执行（任务卡）+ OpenCodeReview 确定性审查臂 + 异构评审**；常驻只保留 1 个指挥/入口 Bot。
7. **v1.2 追加（见 §11）**：本地集群经 `agent-cli` 任务卡派发子代理（`task/split/batch/review`，readonly 锁 + `accept` 判据 + `.agent-run.json`）；当前 B+C 的 StrixFold dsv41 pair 占满两站，改为三站独立加载 mistral-5-nano（Mistral 族）/ qwen3.8-flash-next（Qwen 族）/ glm-5.3-flash（GLM 族）**内存可行、家族异构成立**，但需停 pair、重配隧道/cc-switch、补 `ROUTE_TABLE`/`JUDGE_TABLE` 条目，且 mistral-5-nano 为 Preview 仅宜作执行/初筛。
8. **v1.3 补档（见 §12）**：**Agent 是“你操作的工具”，Bot 是“替你值班的同事”**；Bot 的不可替代价值在持续性、可委派、多入口、团队杠杆、专家协作、权限治理与注意力管理；代价是安全边界变宽、提示注入、运维复杂度、成本噪声与记忆腐化。
9. **v1.3 补档（见 §13）**：RPC 解决“任务送到哪台机器跑”，Orca 编排解决“谁让它跑、谁批准、跑到一半怎么纠偏、结果给谁看、怎么复用”；Orca 的不可替代在**人的决策面、组织身份与多入口、代码生命周期**；Orca 吸收 RPC 应吸收协议与结果，不接管调度器与引擎。
10. **v1.4 验证（见 §14）**：单 Bot（`Spec Commander`）已按 SOUL.md 完成 `spec_status → spec_step → spec_gate → spec_audit → spec_evidence`，门禁记录落盘、strictGate 已开启；但 Bot 结构化会话不触发 `agent.tool.after`（structured child env 删除 `ORCA_PANE_KEY`），自动 evidence 未新增，需补显式证据写入通道。
11. **v1.5 关闭（见 §14.6）**：P1 两处缺口已修——新增 `spec_record_evidence` 显式证据工具（Bot 复跑写入 `ev-5780ca15248d`，evidenceCount 1→2），`SpecStatus.strict` 读便携 config `strictGate`（真机 strict=true）；旧 dev 参数 `ORCA_DEV_BUNDLED=0` 仅适用旧基线，已在 P-002 §7.4 标注。
12. **v1.6 g4 评估（见 §15）**：structured/Bot 会话 `agent.tool.after` 建议走 **B1 主进程 journal 层派发**——在结构化会话事件 sink 提交路径观察 `tool-call` 终态（completed/failed），由 host 用 `AgentSessionRecord.provider/location.workspaceId` 组装 payload 调 `notifyPluginHook('agent.tool.after', ...)`；不改子进程环境、不改 CLI hook 脚本、不依赖 `ORCA_PANE_KEY`。B2（保留 hook 运行时 env + 会话身份）改动面大且污染 pane 状态归属，否决。该评估作为上游提案，当前 fork 不改核心。

## 1. 现象与背景

| 时间  | 事件                                                                                      |
| ----- | ----------------------------------------------------------------------------------------- |
| 12-09 | Spec Workflow 插件 P-001 完成验收（95 = 91 通过 + 4 待办）                                |
| 12-28 | 对齐上游 `v1.4.324`，rolldown 去重至 1.5.1，dev 10 分钟无 OOM                             |
| 12-30 | 用户提问：插件使用时 Agent 是否自动跑完流程？如何结合 RPC 派发任务并控制 CodeBuddy 成本？ |

## 2. Spec Workflow 插件的 Agent 交互模式

### 2.1 机制清单

| 机制                                                       | 自动执行 | 说明                                        |
| ---------------------------------------------------------- | -------- | ------------------------------------------- |
| `spec_status/spec_step/spec_gate/spec_evidence/spec_audit` | ❌       | MCP 工具，Agent 必须主动调用                |
| `agent.tool.after` → 写证据                                | ✅       | 每次工具调用后 worker 自动 append evidence  |
| `strictGate` → 拒绝 prompt                                 | ⚠️ 可选  | 默认关闭；仅对程序化/CLI 写入的 prompt 生效 |
| 面板/状态栏                                                | ❌       | 只读展示                                    |
| 门禁                                                       | ❌       | 仅被命令/面板/Agent 调用时才跑              |

### 2.2 让 Agent “按流程走”的必要条件

在 Agent 常驻指令（SOUL.md / 系统提示）中显式要求：

```text
开始工作前必须：
1. 调用 spec_status、spec_step 确认当前批次与步骤
2. 只执行当前 Step 要求的文档产出，并在文档头写 "> **Spec 步骤**: Step N"
3. 每步结束调用 spec_gate，失败必须修复后才能进入下一步
4. 结束时调用 spec_audit 并检查 spec_evidence
禁止跳过门禁或修改已通过门禁的文档。
```

### 2.3 关键代码入口

| 功能                    | 文件                                                                       |
| ----------------------- | -------------------------------------------------------------------------- |
| MCP 工具定义            | `examples/plugins/spec-workflow/impl/mcp/spec_workflow_mcp/tools.py:34-84` |
| Worker 激活与 hook 注册 | `examples/plugins/spec-workflow/impl/plugin/worker/main.mjs:175-209`       |
| 证据自动记录 hook       | `examples/plugins/spec-workflow/impl/plugin/worker/main.mjs:188-209`       |
| strictGate 拦截         | `examples/plugins/spec-workflow/impl/plugin/worker/main.mjs:175-186`       |

## 3. Orca 当前的 Agent 协作/派发能力

### 3.1 三层架构

```
┌─────────────────────────────────────────────────────────────┐
│ Bot 层：持久身份、多入口（Slack/Linear/GitHub/定时/needs you） │
│ 固定 folder/chatSessionId/skillProjects/projectSecretGrants  │
└────────────────────────────┬────────────────────────────────┘
                             │ RPC / 本地 spawn
                             ▼
┌─────────────────────────────────────────────────────────────┐
│ Structured Agent Session 层：编排与派发核心                   │
│ agentSession.create/send/find/history/subscribe/hold/close   │
│ Host → provider adapter → 本机 agent CLI                     │
└────────────────────────────┬────────────────────────────────┘
                             │ Dispatch 链路追踪
                             ▼
┌─────────────────────────────────────────────────────────────┐
│ Bot Dispatch 层：树状追踪、身份判定                           │
│ BotDispatchPlacement 广度优先走 chats → workers → workers    │
│ dispatchStarterOf 根据 scope/handle/run/stamp 判定“谁的活”   │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 关键 RPC 方法

| 方法                                  | 权限      | 说明                                        |
| ------------------------------------- | --------- | ------------------------------------------- |
| `agentSession.create`                 | workspace | 创建结构化会话                              |
| `agentSession.send`                   | workspace | 发送消息到会话（SHARE_BY_ENVELOPE_SESSION） |
| `agentSession.find/history/subscribe` | workspace | 查询/历史/订阅                              |
| `agentSession.hold/close/rewind`      | workspace | 控制会话生命周期                            |

### 3.3 CLI 级派发入口

```bash
# 插件工具调用
orca plugin dev request local.spec-workflow spec.status --json
orca plugin dev request local.spec-workflow spec.gate --json '{"name":"dc-validator"}'

# 终端发送到 bot
orca terminal send --to bot:<name> --type question "做 Step 1 调研"
```

### 3.4 关键代码入口

| 功能                        | 文件                                                                                                           |
| --------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Structured Session 方法注册 | `src/main/runtime/rpc/methods/structured-sessions/structured-agent-session.ts:79-314`                          |
| 发送兼容层                  | `src/main/runtime/rpc/methods/structured-sessions/conversation/structured-agent-session-send-compatibility.ts` |
| Bot Dispatch 追踪           | `src/main/bots/work/bot-chat-dispatches.ts`                                                                    |
| Dispatch Starter 判定       | `src/main/bots/team-share/dispatch-starter.ts`                                                                 |
| Bot Agent 设置              | `src/renderer/src/components/bots/use-bot-agent-setup.ts`                                                      |

## 4. RPC 框架任务派发能力

### 4.1 三机集群调度 (`D:\RPC\ops\cluster.py`)

```bash
python ops/cluster.py load <alias> --backend unsloth|llama-rpc|llama-single|vllm|ds4 --station A|B|C
python ops/cluster.py agent runs --limit N --station X --json  # 进度/吞吐 + 证据链 + judge 校准
python ops/cluster.py flow <name> --plan|--go  # 声明式流程：步骤 → 判据 → 台账
```

### 4.2 Agent CLI 任务派发 (`D:\RPC\ops\station-bin\agent-cli.ps1`)

```powershell
# 单卡派发
agent-cli.ps1 task --Card <task.md> --Attach <files> --Complexity standard --TaskType code --Cli opencode|claude

# 无依赖扇出
agent-cli.ps1 split <card> --Attach <files>

# 批量派发
agent-cli.ps1 batch <card1,card2...>

# 异构复核
agent-cli.ps1 review --RunId <ts> --Judges 3
```

### 4.3 核心铁律（实测踩出）

| 规则                 | 说明                                                             |
| -------------------- | ---------------------------------------------------------------- |
| **每站最多 1 并发**  | 同站 2 并发约 2.8× 恶化，3 张 readonly 卡曾 3/3 死在 sync        |
| **跨站并发上限 = 3** | A/B/C 三站最多 3 个模型任务并行                                  |
| **读写分离**         | 研究/评审卡 `readonly: true` 共享锁；实现卡独占，放独立 worktree |
| **分波调度**         | `needs=` 依赖执行仍是 draft（未开工），由 Orca 侧“分波调度”兜底  |
| **证据统一**         | `.agent-run.json` + `agent-out` 映射为 Spec evidence             |

### 4.4 D7 三信封/裁决/出网判据 (`ops/station-bin/agent-cli-lib/30-d7.ps1`)

- **Envelope 校验**：P4a/P4b/P5 状态机、红线 1/2、Verdict 登记
- **出网判据**：Egress station candidates、Judge egress、Attach egress reject
- **唯一真值**：`ops/rpc_check.py`，外壳不重写判据

### 4.5 关键代码入口

| 功能               | 文件                                             |
| ------------------ | ------------------------------------------------ |
| Cluster 调度       | `D:\RPC\ops\cluster.py`                          |
| Agent CLI 任务派发 | `D:\RPC\ops\station-bin\agent-cli.ps1`           |
| D7 判据组装        | `D:\RPC\ops\station-bin\agent-cli-lib\30-d7.ps1` |
| 判据本体           | `D:\RPC\ops\rpc_check.py`                        |

## 5. Agent CLI 能力与成本差异

| Agent                            | 模型来源        | 技能前缀 | 成本特征                           | 适用场景                     |
| -------------------------------- | --------------- | -------- | ---------------------------------- | ---------------------------- |
| **Claude Code**                  | Anthropic API   | `/`      | 高额度消耗，支持 Opus/Sonnet/Haiku | 复杂推理、大上下文、代码生成 |
| **CodeBuddy**                    | 腾讯云/前沿模型 | `/`      | **额度消耗大**，技能仅会话开始报告 | 需要前沿模型、可接受高成本   |
| **Codex**                        | OpenAI API      | `$`      | 按 token 付费，支持 GPT-4/4o       | 代码生成、重构               |
| **OpenCode**                     | 本地/自建模型   | `/`      | **边际成本极低**（本地算力）       | 隐私敏感、批量任务、成本控制 |
| **Gemini/Cursor/Goose/Kilo**     | 各自 API        | `/`      | 各异                               | 特定生态任务                 |
| **opencode2/antigravity/pi/aug** | ACP 协议        | `/`      | 依赖后端                           | 统一 ACP 接口                |

### 5.1 CodeBuddy 特征（代码证据）

- `src/shared/native-chat/input/commands/native-chat-agent-profiles.ts:153-157`：
  ```typescript
  codebuddy: {
    skillPrefix: '/',
    skillSourceOwner: 'codebuddy'
    // "CodeBuddy reports skills only once a session starts, so resting chats rely on the scan."
  }
  ```
- `src/shared/bots/core/bot-agents.ts:31`：`BOT_AGENTS` 列表包含 `'codebuddy'`
- `src/shared/skills/installation/skill-install-providers.ts:86-89`：技能安装提供者配置

### 5.2 成本追踪体系

- `src/shared/agent-usage/rate-limits/`：各 provider 的 quota、spent、reset windows
- `src/shared/worktree/branch-auto-rename-failure-reason.ts:47`：`USAGE_LIMIT` 正则识别额度耗尽
- `src/shared/telemetry/schemas/telemetry-native-feature-event-schemas.ts:79`：`usage_limit` 事件

## 6. 任务协作派发策略

### 6.1 架构分层

```
┌─────────────────────────────────────────────────────────────┐
│ Spec Workflow 插件（状态服务）                                 │
│ spec_status/spec_step/spec_gate/spec_evidence/spec_audit     │
│ strictGate 拦截、agent.tool.after 证据自动记录                 │
└────────────────────────────┬────────────────────────────────┘
                             │ MCP 工具调用
                             ▼
┌─────────────────────────────────────────────────────────────┐
│ Orca Bot 编排层                                              │
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐             │
│ │ 研究 Bot    │ │ 设计 Bot    │ │ 实现 Bot    │ ...         │
│ │ (readonly)  │ │ (readonly)  │ │ (独占)      │             │
│ └──────┬──────┘ └──────┬──────┘ └──────┬──────┘             │
│        │               │               │                      │
│        ▼               ▼               ▼                      │
│ StructuredAgentSessionHost.send → provider adapter → agent CLI│
└────────────────────────────┬────────────────────────────────┘
                             │ RPC / 本地 spawn
                             ▼
┌─────────────────────────────────────────────────────────────┐
│ RPC 框架三机集群（算力层）                                     │
│ Station A (llama.cpp)  Station B (llama.cpp)  Station C      │
│ ┌─────────┐          ┌─────────┐          ┌─────────┐        │
│ │ readonly│          │ readonly│          │ 实现独占│        │
│ │ 研究卡  │          │ 评审卡  │          │ 代码卡  │        │
│ └─────────┘          └─────────┘          └─────────┘        │
│ 铁律：每站 1 并发，跨站 ≤3，readonly 共享锁，实现独占         │
└─────────────────────────────────────────────────────────────┘
```

### 6.2 具体派发策略表

| Spec Step                  | 任务类型                   | 派发目标                       | Agent 选择                          | 成本优化                           |
| -------------------------- | -------------------------- | ------------------------------ | ----------------------------------- | ---------------------------------- |
| **Step 1-2 调研/评审**     | 只读、长上下文、多源对比   | RPC Station A/B/C（readonly）  | OpenCode/本地大模型/CodeBuddy(评审) | 优先本地算力，仅评审用 CodeBuddy   |
| **Step 3-4 设计/评审**     | 只读、架构决策、多方案对比 | RPC Station A/B（readonly）    | OpenCode/CodeBuddy(异构评审)        | 评审并行跑三站，综合后主控裁决     |
| **Step 5-6 实施文档/评审** | 读写结合、需代码库上下文   | RPC Station C（独占 worktree） | OpenCode/本地模型                   | 文档生成用本地，评审再派 CodeBuddy |
| **Step 7 Checklist**       | 本地脚本校验、门禁         | 本机直接跑                     | `python dc_validator.py`            | 零模型成本                         |
| **Step 8 一致性**          | 三对一致性对读、统计       | 本机并行进程                   | 无模型                              | 零模型成本                         |
| **Step 9 实现**            | 代码生成、测试、修改       | RPC Station C（独占）或本机    | OpenCode/本地模型/Codex             | 优先本地模型，仅难点用 CodeBuddy   |
| **Step 10 验收**           | 门禁、审计、取证矩阵       | 本机 + RPC（并行门禁）         | 无模型/本地模型                     | 零模型成本                         |

### 6.3 关键协作模式

#### 6.3.1 Bot 绑定 Spec Workflow MCP

```json
// bot 设置
{
  "skillProjects": ["orca-main"],
  "projectSecretGrants": ["SPEC_WORKFLOW_CONFIG"],
  "hostMcpServers": true
}
```

#### 6.3.2 常驻指令驱动流程

Bot 的 `SOUL.md` 或系统提示：

```text
你是 Spec Workflow 执行员。当前批次 P-001。
每次对话开始先调用 spec_status/spec_step。
只产出当前 Step 要求的文档，写入 "> **Spec 步骤**: Step N"。
每步结束必须调用 spec_gate，失败则修复。
最终调用 spec_audit 完成批次。
```

#### 6.3.3 RPC 任务卡模板化

```markdown
# task-card-Step1-research.md

task_type: research
readonly: true
complexity: standard
task_type: concept
attachments:

- F:\Spec_Workflow\spec\p001\RESEARCH.md.template
  needs: [] # 无依赖，可直接扇出
```

派发：`agent-cli.ps1 task --Card task-card-Step1-research.md --Cli opencode`

#### 6.3.4 证据统一回收

- Orca `agent.tool.after` hook 自动写 `evidence/agent-tool.jsonl`
- RPC `agent-out/<ts>/` 产物通过 `cluster.py collect` 回收
- 统一映射为 Spec evidence：`kind: cluster.task`，带 `station/model/runId/digest`；P-009 扩展 `stationSource/host/instance/traceId`（见 §20）

#### 6.3.5 成本控制策略配置

```yaml
# 派发策略配置
cost_policy:
  default_agent: opencode # 本地模型优先
  escalation_agent: codebuddy # 仅评审/难点 escalation
  max_codebuddy_calls_per_batch: 3 # 硬性额度上限
  readonly_tasks:
    - station: A/B/C
      agent: opencode|local-llama
  implementation_tasks:
    - station: C
      agent: opencode
      worktree: isolated
```

## 7. 可落地的实施路线图

| 阶段                             | 目标                                                  | 关键动作                                                                                                                                                                                                                                                      |
| -------------------------------- | ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **P0（已完成）**                 | Spec Workflow 插件可用                                | 插件安装、MCP 注入、面板/状态栏/命令验证                                                                                                                                                                                                                      |
| **P1（核心通过，证据链路待补）** | 单 Bot 执行完整流程                                   | 1. 写 Bot 常驻指令（SOUL.md）✅<br>2. 配置 `skillProjects` + `hostMcpServers` + `strictGate`✅<br>3. 实测 `spec_status → spec_step → spec_gate → spec_audit → spec_evidence`✅，门禁记录落盘；自动 evidence 未新增（§14.3 缺口待补）                          |
| **P2**                           | RPC 并行加速 Step 1/2/4（✅ 2027-01-01 完成，见 §16） | 1. `inventory/projects.yaml` 注册 `orca-main`<br>2. 编写 `task-card-Step1-research.md`<br>3. `cluster.py agent runs` 监控三站<br>4. 对比串行 vs 并行 wall-clock                                                                                               |
| **P3**                           | Step 3/5/9 分波调度 + 证据统一                        | 1. 实现 Orca 侧分波调度器（补 `needs=` 缺口）<br>2. ✅ RPC 产物 → Spec evidence 映射（P-005：`kind: cluster.task`，`spec_import_rpc_evidence`/`import-rpc-evidence`，见 §17）<br>3. ✅ `spec_evidence` 能看到并行分片（P-005 导入 7 样本，`evidenceCount=7`） |
| **P4**                           | 成本治理 + 多 Bot 协作                                | 1. 部署 `cost_policy` 配置（见 §10 修正）<br>2. 1 个前沿指挥/入口 Bot + 临时任务卡工人（非 4 个常驻 Bot）<br>3. OpenCodeReview 审查臂 + 异构 reviewer 接入                                                                                                    |

## 8. 证据索引

| 证据                    | 位置                                                                                                           |
| ----------------------- | -------------------------------------------------------------------------------------------------------------- |
| Spec Workflow MCP 工具  | `examples/plugins/spec-workflow/impl/mcp/spec_workflow_mcp/tools.py:34-84`                                     |
| Spec Workflow Worker    | `examples/plugins/spec-workflow/impl/plugin/worker/main.mjs:175-209`                                           |
| Bot Agent 设置          | `src/renderer/src/components/bots/use-bot-agent-setup.ts`                                                      |
| Structured Session 发送 | `src/main/runtime/rpc/methods/structured-sessions/conversation/structured-agent-session-send-compatibility.ts` |
| Bot Dispatch 追踪       | `src/main/bots/work/bot-chat-dispatches.ts`                                                                    |
| Dispatch Starter 判定   | `src/main/bots/team-share/dispatch-starter.ts`                                                                 |
| RPC Agent CLI 任务派发  | `D:\RPC\ops\station-bin\agent-cli.ps1`                                                                         |
| RPC Cluster 调度        | `D:\RPC\ops\cluster.py`                                                                                        |
| RPC D7 判据             | `D:\RPC\ops\station-bin\agent-cli-lib\30-d7.ps1`                                                               |
| Agent 成本/额度追踪     | `src/shared/agent-usage/rate-limits/`                                                                          |
| OpenCodeReview 仓库     | `D:\open-code-review-main\README.md`                                                                           |
| OpenCodeReview 项目规则 | `D:\open-code-review-main\.opencodereview\rule.json`                                                           |
| `ocr` CLI 位置          | `C:\Users\Peng\AppData\Roaming\npm\ocr.ps1`                                                                    |
| 分布式 agent 调研       | `F:\Spec_Workflow\spec\distributed-agent\DISTRIBUTED_AGENT_RESEARCH.md`                                        |
| Loop 工程调研           | `F:\Spec_Workflow\spec\loop-engineering\RESEARCH.md`                                                           |
| RPC 集群架构            | `D:\RPC\spec\d6-agent-standard\ARCHITECTURE.md`                                                                |
| RPC 模型清单/配方       | `D:\RPC\inventory\models.yaml`、`D:\RPC\ops\cluster_const.py`                                                  |
| RPC 家族判据            | `D:\RPC\inventory\model-families.yaml`                                                                         |
| RPC 端口/隧道           | `D:\RPC\inventory\ports.yaml`                                                                                  |
| RPC 路由/判官表         | `D:\RPC\ops\station-bin\agent-cli-lib\10-tables.ps1`                                                           |
| 三机集群手册            | `D:\RPC\docs\三机推理集群使用手册.md`                                                                          |
| 跨站异构调用调研        | `D:\RPC\docs\research\2026-12-16_主控会话跨站异构调用与D6-D7扇出机制分析.md`                                   |
| 三站 opencode 配置      | `D:\RPC\docs\2026-12-28_三站opencode升级2.6.7与插件配置迁移方案.md`                                            |

## 9. 待办与风险

| 项                                         | 说明                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `needs=` 依赖执行未实现                    | RPC 侧 draft，Orca 侧需分波调度兜底；P-006 §3/§4.2.3 评估：**设计调研充足**（`D:\RPC` 2026-10-31 调研 + 10 系统官方文档 + HEFT/MAST/AFlow 学术锚点），未决在用户 S1/S2 裁定 + 实施 + 真站实测；**P-008 已立项**（2027-01-02，[P-008 RESEARCH](../p008-wave-scheduler/RESEARCH.md)，阻塞 O-184 S1/S2）；**2027-01-02 用户批复** S1（数据依赖）/S2（固定 `all_success`）/边界 `D:\RPC` 侧，设计见 [P-008 DESIGN](../p008-wave-scheduler/DESIGN.md) v1.0                                                                                      |
| 多 Bot 群聊协作未验证                      | peer request、审批 dock 需实测；P-006 §4.2.5 补 AutoGen/ChatDev/MetaGPT/MAST 锚点（支持有协议/SOP/验证角色，不支持多常驻 Bot 自动更好）；已登记候选 B-06（P-006 §6.2）                                                                                                                                                                                                                                                                                                                                                                     |
| CodeBuddy 额度硬限制                       | 需在 `cost_policy` 中配置并监控；P-006 §4.2.6 补 OTel GenAI 用量指标 + FrugalGPT/RouteLLM/AFlow/cost-of-a-bug 锚点；已登记候选 B-05（P-006 §6.2）                                                                                                                                                                                                                                                                                                                                                                                          |
| macOS CI 仍待补                            | GitHub runner 不可用，非测试失败；P-006 评估：非调研缺口（运维/额度限制，P-004 已按 E3 结案）                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| 证据映射工具缺失                           | ✅ RPC `agent-out` 已由 P-005 转换器覆盖（`kind: cluster.task`，7 样本导入，§17）；✅ OCR JSON/SARIF → Spec evidence 已由 P-007 转换器覆盖（`kind: ocr.review`，MCP 第 8 工具 `spec_import_ocr_evidence` + CLI `import-ocr-evidence`，3 合成 fixture + 1 真实 JSON + 3 真实 SARIF（含 partial）产物导入，§19）；真实 JSON/SARIF 样本 E5 关闭（P-006 U-1 关闭）；P-006 §4.2.1 已补 OCR JSON/SARIF 源码字段 + SARIF/SLSA/OTel + 10 篇论文锚点                                                                                                |
| Bot 会话自动证据缺口（A 已关闭，B 已评估） | ✅ A 已实现：第 6 个 MCP 工具 `spec_record_evidence`（只追加、字段白名单），SOUL.md 每步调用；Bot 复跑写入 `ev-5780ca15248d`，evidenceCount 1→2（§14.6）。✅ B 已评估（§15）：推荐 B1（主进程 journal 层派发 `agent.tool.after`），B2 否决；作为上游提案，当前 fork 不改核心                                                                                                                                                                                                                                                               |
| `spec.status.strict` 恒 false              | ✅ 已修正：`SpecStatus.strict` 读便携 config `strictGate`（worker activate/`spec.configure` 写入），真机 `strict=true`；单测覆盖（§14.6）                                                                                                                                                                                                                                                                                                                                                                                                  |
| P-002 dev 参数过期                         | ✅ 已更新：P-002 v1.4 §7.4 与 DEVLOG 标注 `ORCA_DEV_BUNDLED=0` 仅适用旧基线（v1.4.299）；v1.4.324 下渲染器因 `node:crypto` 外部化崩溃，默认 bundled dev 正常（§14.1）                                                                                                                                                                                                                                                                                                                                                                      |
| OCR recall 偏低                            | 必须配异构 reviewer / adversarial critic 补 recall（§10.4）；P-006 §4.2.4：原断言无来源，改写为可测假设并补 CodeReviewBench/ICSE 2027/Roblox/Second Opinions/self-review/FlashCodeReview/cost-of-a-bug/survey 锚点；2027-01-02 U-4 首轮 pilot：JSON 全量 precision 5/5、serious 2/2、actionability 5/5、cost 516,458 tokens/303.3s per confirmed serious bug；并集 5/6（serious 2/3）；单跑 recall 相对并集 0–100% 波动；真 recall/异构对比 E5（P-006 U4-QUALITY-PILOT）；续轮 pilot 已登记候选 B-03、`disposition` 采集 U-8（P-006 §6.2） |
| 前沿模型被“跑腿”风险                       | 任务卡强制 `readonly`/`accept`；指挥只做决策；每批上限（§10.6）；P-006 §4.2.6 复核 Delegent/TokenArb 原文存在，支撑充足                                                                                                                                                                                                                                                                                                                                                                                                                    |
| 三站异构未登记                             | `ROUTE_TABLE`/`JUDGE_TABLE` 缺 mistral/glm 条目；`strixfold/dsv41` station 过期（§11.3）；P-006 评估：本地 T1 充足，属用户裁决/运维操作                                                                                                                                                                                                                                                                                                                                                                                                    |
| 停 pair 影响主会话                         | 三站独立需停 StrixFold dsv41 pair 并重配 cc-switch/隧道（§11.2）；P-006 评估：本地 T1 充足，属用户裁决/运维操作                                                                                                                                                                                                                                                                                                                                                                                                                            |
| mistral-5-nano Preview                     | 不进生产基线，仅宜作执行/初筛；作判官前先补评测（§11.5）；P-006 评估：本地 T1 充足，属用户裁决/运维操作                                                                                                                                                                                                                                                                                                                                                                                                                                    |

## 10. 修正（v1.1）：前沿指挥 + 开源执行 + 确定性审查

> **修正缘起（2026-12-31）**：用户指出“3 类常驻角色 + 任务级临时 agent”未体现“强闭源模型指挥开源模型以节省额度”的既有结论，且 D 盘已有 OpenCodeReview 开源代码审查工具可建代码审查 agent。本节取代原提案。

### 10.1 上一版的问题

| 问题                                    | 说明                                                                                                |
| --------------------------------------- | --------------------------------------------------------------------------------------------------- |
| 按“步骤职责”切，而非按“模型能力/成本”切 | researcher/reviewer/implementer 都可能调用昂贵模型，未体现“强模型指挥、弱模型执行”                  |
| 工人常驻化太早                          | Spec 步骤由文档头推导，常驻工人导致状态漂移、密钥/共享配置膨胀，且工人无“身份/多入口”价值           |
| 缺独立确定性审查臂                      | OpenCodeReview（`ocr`）是“确定性工程 + LLM agent”的审查工具，应作为审查臂单独接入，而非塞进常驻角色 |

**修正原则**：前沿闭源模型只做指挥/裁决/疑难；开源/本地模型做执行工人；确定性工具先于 LLM 审查；异构模型做评审；常驻只保留“指挥 + 对外入口”。

### 10.2 外部锚点（社区案例）

| 模式                                 | 来源                                                  | 关键证据                                                                                                                                        | 对本仓的启示                                                                                                         |
| ------------------------------------ | ----------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| 前沿指挥 + 小模型执行子任务          | Delegent（arXiv 2611.33098）                          | 前沿始终主导，把查代码/跑测试/检索语料委派给本地 SLM；27B FP8 SLM 使长程编码前沿成本 **-67%**、agentic search **-59%**，性能不降；2B SLM 降 66% | 直接对应“强闭源模型指挥开源模型省额度”；路由/级联是“选一个模型跑整任务”，Delegent 是“前沿保持控制、只委派简单子任务” |
| 前沿开局 + 小模型续写                | TokenArb（arXiv 2612.48596）                          | 前沿模型开每轮、不确定时继续写，小模型并行补全；比单前沿便宜 **34–65%**，每美元解决任务数 **1.4–2.9×**                                          | 决策段给前沿，体力段给本地                                                                                           |
| Orchestrator：大模型规划、小模型执行 | Claude Cookbook                                       | 前沿规划与综合，便宜 worker 在各自上下文读原始材料并回报摘要                                                                                    | 调研/评审分片结构                                                                                                    |
| Architect / Editor 双模型            | Aider architect mode                                  | 主模型提方案，editor 模型转文件编辑                                                                                                             | 设计/实现阶段的前沿-本地分工                                                                                         |
| 确定性钩子路由 + 异厂商 reviewer     | Humanize（arXiv 2610.08900）                          | 计划/实现/审查/学习边界由确定性 hook 强制；builder 与 reviewer 不同厂商，reviewer 单独有权宣布完成                                              | 门禁与路由不能交给模型；评审必须异构                                                                                 |
| Reviewer + Critic 对抗审查           | Adversarial Review（arXiv 2608.18167）                | reviewer 评审、critic 审计评审并结构化反对；SWE-PRBench 暴露“虚假共识”失败模式                                                                  | 异构评审要显式要求 disagreement                                                                                      |
| 双视角并行审查                       | FlashCodeReview（arXiv 2612.45092）                   | General Agent 查逻辑/需求，Scenario Agent 查变更前后回归                                                                                        | 审查可拆互补只读视角                                                                                                 |
| 确定性工程 × Agent 混合审查          | OpenCodeReview（arXiv 2608.09290 + GitHub）           | 同模型 SEM-F1 最高 **2.17×**（25.10% vs 11.57%），token 少 **5–15×**；precision 33.9% vs 7.2%，recall 20.0% vs 28.9%                            | 高 precision、低 token 的确定性审查臂；recall 缺口由异构 reviewer 补                                                 |
| LLM 路由/级联                        | FrugalGPT / RouteLLM / CRE-Router（arXiv 2603.04445） | 按任务选模型或先便宜后升级                                                                                                                      | 与“指挥-委派”互补，但整任务路由粒度太粗                                                                              |
| Spec-Driven Development              | GitHub spec-kit、Kiro specs                           | spec-kit：`/speckit.specify → plan → tasks → implement`；Kiro：requirements → design → tasks                                                    | 文档先行 + 分阶段已是社区共识；本仓 10 步更严格                                                                      |

本仓既有调研锚点：

- `F:\Spec_Workflow\spec\distributed-agent\DISTRIBUTED_AGENT_RESEARCH.md`：P-a/P-b/P-c 裁定、MAST 失败分类（规范问题 41.77%）、复利误差、gate 必须留在编排层、RULE-5 异构验证。
- `F:\Spec_Workflow\spec\loop-engineering\RESEARCH.md`：Council Mode 异构共识（4.2× token 成本）、四重硬约束。
- `D:\RPC\spec\d6-agent-standard\ARCHITECTURE.md`：三站每站 1 并发、readonly 共享锁、`accept` 可执行判据。

### 10.3 修正后的架构：1 个指挥 + 执行池 + 审查臂

```text
┌─────────────────────────────────────────────────────────────┐
│ L0 确定性层（零模型 / 零 token）                              │
│  spec 门禁脚本 · dc_validator · repo_stats · accept 判据     │
│  OpenCodeReview 确定性管线（文件选择/规则匹配/定位/反思）      │
└──────────────────────────┬──────────────────────────────────┘
                           │ 先跑；失败不进 LLM
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ L1 指挥层（前沿闭源：CodeBuddy / Claude）                     │
│  拆任务 · 定 accept 判据 · 架构决策 · 合并裁决 · 疑难升级      │
│  ——只做“判断”，不做跑腿                                      │
└──────────────────────────┬──────────────────────────────────┘
                           │ 任务卡（含 readonly / accept / 工具白名单）
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ L2 执行层（开源/本地：RPC 三站 llama.cpp / OpenCode）          │
│  调研分片 · 读代码 · 跑测试 · 语料检索 · 草稿 · 实现          │
│  铁律：每站 1 并发，跨站 ≤3，readonly 共享锁                 │
└──────────────────────────┬──────────────────────────────────┘
                           │ 产物 agent-out + diff
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ L3 审查层（异构、只读）                                       │
│  ① OpenCodeReview：高 precision、低 token、行级定位           │
│  ② 异构前沿 reviewer（另一厂商）：补 recall / 需求对齐         │
│  ③ Adversarial critic：审计评审结论，显式要求 disagreement    │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ L4 证据层：spec evidence + agent-out + OCR JSON + 门禁读数    │
└─────────────────────────────────────────────────────────────┘
```

关键变化：

- **指挥是前沿模型**；可做成 1 个常驻 Bot（对外入口 + 流程指令），但职责是“派发与裁决”，不是执行。
- **工人全部临时化**：RPC 任务卡派发，不建常驻 Bot；开源/本地模型默认执行者。
- **代码审查 agent = `ocr` CLI + 任务卡**，不是常驻 Bot。

### 10.4 代码审查 Agent：OpenCodeReview 接入

本机已安装 `ocr` CLI（`C:\Users\Peng\AppData\Roaming\npm\ocr.ps1`），仓库在 `D:\open-code-review-main`。

| 方式                   | 命令                                                                       | 适用                                                                            |
| ---------------------- | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| OCR 自己调模型         | `ocr review --from main --to feature --format json --output result.json`   | CI/批量审查，配便宜模型                                                         |
| 委托模式（Delegation） | `ocr delegate preview` / `ocr delegate rule <files>`                       | OCR 负责选文件与规则解析，宿主 agent（前沿模型）用自己的 LLM 审查，无需另配 key |
| MCP/插件扩展           | `ocr` MCP server、Claude Code/Codex/Cursor/Kimi/OpenCode 插件、`rule.json` | 项目规则固化、CI 集成                                                           |

在 Spec Workflow 中的角色：

- Step 6/9/10 的“审查臂”：输入当前 diff / 分支范围 / 路径；输出 `.build/ocr-<batch>-<step>.json`；映射为 Spec evidence（`kind: ocr.review`，带文件/行号/规则/摘要）。
- 在 `rule.json` 写入 Spec Workflow 项目规则（文档头格式、门禁命令、禁止修改已通过门禁的文档、证据字段要求）。
- **必须配异构 reviewer 补 recall**：OCR precision 高但 recall 低，不能作为唯一审查；按 RULE-5 用另一厂商前沿模型做需求对齐/回归评审，必要时加 Adversarial critic。（P-006 §4.2.4：该断言原无来源，已改写为可测假设并补外部锚点；异构 reviewer 必要但不充分，见 P-006；2027-01-02 U-4 首轮 pilot 已测首组基线：JSON 全量 5/5 确认、serious 2/2、516,458 tokens/303.3s per confirmed serious bug；单跑 recall 相对并集 0–100% 波动；异构对比仍 E5，见 P-006 U4-QUALITY-PILOT）
- 成本：OCR 同模型 token 约为通用 agent 的 1/5–1/15，先跑；OCR 报问题或异构 reviewer 需深挖时才升级前沿模型。

### 10.5 10 步映射（修正版）

| Step        | 指挥（前沿）                    | 执行（开源/本地）                | 审查/门禁                                    | 成本策略                       |
| ----------- | ------------------------------- | -------------------------------- | -------------------------------------------- | ------------------------------ |
| 1 调研      | 定子问题、写任务卡 accept       | 三站并行读资料/检索/整理分片     | —                                            | 前沿只定题，分片全本地         |
| 2 调研评审  | 异构前沿 reviewer 裁决          | 本地模型做事实核对/引用校验      | `spec_gate`                                  | 1 次前沿评审，避免每片都用前沿 |
| 3 设计      | 前沿写 DESIGN 骨架/关键取舍     | 本地模型出方案草稿、代码现状调研 | —                                            | 前沿只做决策段                 |
| 4 设计评审  | 异构前沿 reviewer               | —                                | `spec_gate`                                  | 1–2 次前沿                     |
| 5 实施文档  | 前沿定接口/步骤/验收            | 本地模型补全章节草稿             | —                                            | 前沿只写约束                   |
| 6 实施评审  | 异构前沿 reviewer               | OCR 扫实现相关文件               | `spec_gate`                                  | OCR 低 token 先跑              |
| 7 Checklist | —                               | 脚本生成/校验                    | `dc_validator`                               | 零模型                         |
| 8 一致性    | —                               | 本机并行对读                     | 脚本                                         | 零模型                         |
| 9 实现      | 前沿拆任务、定 accept、裁决失败 | 本地模型在独立 worktree 实现     | OpenCodeReview + 异构 reviewer + accept 测试 | 前沿只处理疑难/冲突            |
| 10 验收     | 前沿做最终裁决                  | 脚本 + OCR 汇总                  | `spec_audit` + 证据矩阵                      | 前沿 1 次                      |

### 10.6 常驻 vs 临时（修正结论）

| 组件              | 形态                                  | 理由                                                    |
| ----------------- | ------------------------------------- | ------------------------------------------------------- |
| 指挥 / 对外入口   | 1 个常驻 Bot（前沿模型）              | 固定身份、Slack/Linear/桌面入口、SOUL.md 常驻流程指令   |
| 调研/执行工人     | 临时任务卡（开源/本地模型）           | Delegent 模式：前沿保持控制、子任务委派；工人无常驻价值 |
| 代码审查          | CLI/CI 任务（OCR）+ 临时异构 reviewer | 确定性优先、低 token、可审计                            |
| 异构评审          | 临时任务卡（另一厂商前沿）            | 只在 Step 2/4/6/10 出现，按次计费                       |
| 10 个步骤专属 Bot | 不做                                  | 状态漂移、配置膨胀、RPC 并发上限 3 跑不满               |

### 10.7 风险与护栏

| 风险                       | 护栏                                                                                                  |
| -------------------------- | ----------------------------------------------------------------------------------------------------- |
| 前沿模型被“跑腿”消耗额度   | 任务卡强制 `readonly`/`accept`，指挥只做决策；设每批次前沿调用上限（`max_codebuddy_calls_per_batch`） |
| OCR recall 低漏缺陷        | OCR + 异构 reviewer + adversarial critic 三臂；Step 10 门禁兜底                                       |
| 多 agent 虚假共识/复利误差 | 先写清任务卡 accept（MAST 规范问题 41.77%）；RULE-5 异厂商；显式 disagreement prompt                  |
| 门禁被 agent 绕过          | `spec_gate/spec_audit` 不交给执行工人；门禁由指挥/集成层跑，strictGate 仅作程序化 prompt 兜底         |
| 并行恶化                   | 遵守 RPC 铁律：每站 1 并发、跨站 ≤3、readonly 共享锁、实现独占 worktree                               |

### 10.8 建议下一步

1. 试点：Step 9 实现 → `ocr review --format json` → 异构 reviewer → `spec_gate`，对比“纯前沿”与“前沿指挥 + 本地执行 + OCR 审查”的成本/缺陷发现率。
2. 在 `D:\open-code-review-main\.opencodereview\rule.json`（或项目级配置）写入 Spec Workflow 审查规则。
3. 给指挥 Bot 写 SOUL.md：只做拆任务/裁决，执行一律走 RPC 任务卡。

## 11. 追加调研（v1.2）：本地集群子代理派发 + 三站异构基座

> **追加缘起（2026-12-31）**：用户要求分析如何借本地集群 RPC 框架派发子代理任务、协助特定 agent 完成任务；并评估把“B+C 加载 dsv41（deepseek-v4-flash-1214）+ A 站加载 qwen3.8-flash-next”转换为“三站独立加载 mistral-5-nano / qwen3.8-flash-next / glm-5.3-flash，组成三个异构基座”的可行性。

### 11.1 现状（E1/E2）

| 项         | 现状                                                                                                                                                                                                                   | 依据                                                                      |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| B+C        | StrixFold 1214 TP2 pair：`deepseek-v4-flash-1214`（`dsv41`，DeepSeek 族，EXL3-2.9bpw）；rank0=C（API `127.0.0.1:18080`）、rank1=B、control=B；占满 B+C（GTT 约 105 GiB/站），无单站回退；ctx 1046510、max_batch_size 4 | `D:\RPC\inventory\models.yaml`、`ops\cluster_const.py` `STRIXFOLD_MODELS` |
| B+C 访问面 | 三站 `127.0.0.1:18084`（C relay → 18080；A/B ssh tunnel → C:18080）；主控隧道仅保留 `18084→C:18080`                                                                                                                    | `D:\RPC\inventory\ports.yaml`、`%APPDATA%\...\cc-switch-tunnels.cmd`      |
| A 站       | `qwen3.8-flash-next`（halogen 容器，Qwen 族，v2 `.hgn` 62.11 GiB + ngram 47.68 GiB，1M ctx/4 slots/KV int8，decode 约 58 t/s，端口 `127.0.0.1:8080/8731`）；三站均有该权重                                             | `CONTAINER_MODELS`、`models.yaml`                                         |
| 主控隧道   | 2026-12-24 起 `18081/18082/18083` 退役，仅 `18084` 保留；实测本机 `18083` 仍在监听（残留 ssh 进程，待清）                                                                                                              | `ports.yaml`、本机 `Get-NetTCPConnection`                                 |
| 已退役     | llama.cpp RPC（原 GLM-5.3-Flash RPC）2026-12-22 退役，`RPC_MODELS` 为空；旧 GLM 权重冷存 `E:\LLM Model`                                                                                                                | `models.yaml`、`cluster_const.py`                                         |
| 异构判据   | 家族按权重血统：`deepseek` / `qwen` / `glm` / `mistral` 均已入表；`judge.family ≠ producer.family`（J-1）                                                                                                              | `D:\RPC\inventory\model-families.yaml`                                    |

### 11.2 三站异构基座转换评估

候选三模型（三站权重均已就位）：

| 模型                                                 | 族      | 引擎 / 端口                   | ctx  | 内存足迹                               | 吞吐/特性                                                                    | 建议角色                 |
| ---------------------------------------------------- | ------- | ----------------------------- | ---- | -------------------------------------- | ---------------------------------------------------------------------------- | ------------------------ |
| `mistral-5-nano`（`nemochonk-nano-95b-a7b-preview`） | mistral | Crucible / `8790`             | 1M   | 预算 60 GiB（预检 68，实测约 52）      | 95.2B 总参 / 6.7B 激活，4.41bpw，decode 62–79 t/s；**Preview，不进生产基线** | 快速调研、实现草稿、初筛 |
| `qwen3.8-flash-next`                                 | qwen    | halogen 容器 / `8080`、`8731` | 1M   | 约 110 GiB（v2+ngram）                 | 4 slots、KV int8、decode 约 58 t/s；长上下文稳定                             | 长上下文调研、主 worker  |
| `glm-5.3-flash`                                      | glm     | Crucible / `8790`             | 256K | GTT 约 114.3 GiB；内存门 108+8=116 GiB | 4 streams、2.60bpw；推理/评审质量                                            | 架构、设计评审、判官     |

**推荐站分配（改动最小）**：A = `qwen3.8-flash-next`（保持现状），B = `mistral-5-nano`，C = `glm-5.3-flash`。理由：

- A 站已运行 qwen 容器，无需迁权重；B 站空闲后容纳最轻的 mistral（预检 68 GiB）；C 站空闲约 119 GiB，可过 GLM 的 116 GiB 内存门（A 空闲约 122 GiB 亦可）。
- 单站可用内存约 124 GiB；qwen 与 GLM 均接近满配，**一站只能放一个**；mistral 较轻但同站 :8790 与 GLM 互斥（Crucible 同站互斥）。
- 三站分别属 Mistral / Qwen / GLM 三个血统 → 满足 RULE-5 跨族判据；可做三判官 Council 或“产出族 ≠ 判官族”的单判官。

**可行性结论**：**内存与家族异构可行，但有四个硬前置/代价**：

1. **必须停 StrixFold pair**（`cluster.py unload deepseek-v4-flash-1214`）才能释放 B+C；停 pair 会中断当前主控 cc-switch 的 `dsv41` 路由（18084→C:18080）——需把 cc-switch provider 改指新基座（并新增对应隧道/端口），否则主会话无模型可用。
2. **访问面缺失**：`18081/18082/18083` 已退役，仅剩 18084；三站独立服务需重配隧道（或统一网关）才能让主控/宿主 agent 直连；站内 `agent-cli` 派发不受影响。
3. **D6/D7 表缺条目**：`ROUTE_TABLE` 无 mistral/glm 别名；`JUDGE_TABLE` 无 mistral/glm 判官；`strixfold/dsv41` 的 `station='A'` 注释已过期（rank0 已迁 C）；`STATION_ROUTES` 的 qwen 按站名仅 `-c`（`--station` 可绕行）。不补表则无法通过 `agent-cli task/review` 选到新基座。
4. **能力取舍**：停 pair 失去 dsv41 的代码/文风能力（BENCH code 74.47 / prose 40.19，prefill 1157.4 t/s）与 TP2 吞吐；换来 3 个独立端点、3 族异构与每站 1 并发（O-18 铁律下跨站共 3 并发）。若代码质量优先，可保留 pair（仅 2 基座）或按阶段切换。

### 11.3 如何借 RPC 框架派发子代理任务

```text
指挥/宿主 agent（Orca 前沿 Bot 或 Claude Code 主会话）
  → MCP rpc-cluster / Bash 调 agent-cli.ps1
  → task --Card <card.md> --Model <route-alias> --Cli opencode
  → ROUTE_TABLE 解析 (alias → {id, station})
  → 站上 opencode → local/strixfold/crucible provider → 本地引擎
  → agent-out/<ts>/.agent-run.json + out/.agent-output.txt
  → accept 判据校验（失败 exit 9）→ 主控回收为 Spec evidence
```

| 机制       | 命令/入口                                                                   | 用途                       | 约束                                                                                                                                                                |
| ---------- | --------------------------------------------------------------------------- | -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 单卡派发   | `agent-cli.ps1 task <proj> --Card <card.md> --Model <alias> --Cli opencode` | 把一个子任务交给某站某模型 | 目标站只由 `ROUTE_TABLE` 别名决定（`-HostName` 对 task 无效）；卡面 front-matter：`proj/task/model/cli/complexity/type/sensitivity/audit/readonly/timeout_s/accept` |
| 无依赖扇出 | `agent-cli.ps1 split <card> --Attach ...`                                   | 研究/评审分片并行          | 跨站每站 1 并发；`readonly` 走共享锁                                                                                                                                |
| 批量       | `agent-cli.ps1 batch <cards...>`                                            | 多卡派发                   | 同上                                                                                                                                                                |
| 异构评审   | `agent-cli.ps1 review <proj> --RunId <ts> --Judges N`                       | 判官复核（Council）        | 判官来自 `JUDGE_TABLE`；须 `judge.family ≠ producer.family`                                                                                                         |
| 轻量直调   | 宿主 Bash 调站内 `/v1/chat/completions` 或 `/v1/messages`                   | 临时审方/问答              | 本地引擎会忽略请求 `model` 字段 → 必须以 `/health`、`/v1/models` 校验实际模型；正式化走 D7                                                                          |
| 状态/监控  | `cluster.py status`、`cluster.py agent runs/live`                           | 观察加载与任务进度         | 只读；`cluster.py` 需主控 `py` 环境含 `paramiko`                                                                                                                    |

**对“特定 agent”的接入方式**：

- **原生 subagent 同质**：Claude Code/Codex 的原生子代理共用单一 `ANTHROPIC_BASE_URL`/provider，无法按子代理切到另一站/另一族（见 `D:\RPC\docs\research\2026-12-16_主控会话跨站异构调用与D6-D7扇出机制分析.md`）；异构子代理必须由外部派发（`agent-cli`）或 HTTP 直调实现。
- **Orca 侧**：给指挥 Bot 配 `rpc-cluster` MCP 包装（`cluster_status` / `task_dispatch` / `task_status` / `review`），并在 `D:\RPC\inventory\projects.yaml` 注册 `orca-main`（当前仍未注册）后即可用任务卡派发；执行工人不常驻。
- **任务卡模板**：research（`readonly: true`，模型 mistral/qwen）、implement（独占 worktree，模型 qwen/glm）、review（`readonly: true`，模型 glm/qwen/mistral 且与产出族不同）。

**为三站异构需补的登记**（不补则 `agent-cli` 选不到）：

| 表                                                             | 需补/修正                                                                                                                                                                                                                                                                                                        |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ROUTE_TABLE`（`ops/station-bin/agent-cli-lib/10-tables.ps1`） | 增 `mistral-nano` / `mistral-nano-{a,b,c}` → `crucible/nemochonk-nano-95b-a7b-preview`（id 以站上 `opencode models` 为准）；增 `glm-5.3` / `glm-5.3-{a,b,c}` → `crucible/glm-5.3-flash`；确认 `flash-next-a/b/c` 与实际加载站一致；把 `strixfold/dsv41` 的 `station` 从 A 修正为 C（rank0 已迁 C）并更新过期注释 |
| `JUDGE_TABLE`                                                  | 增 `glm-5.3`（ctx 262144，egress=false，compliance=all，backend `crucible:glm-5.3-flash`）、`mistral-nano`（ctx 1048576，backend `crucible:nemochonk-nano-95b-a7b-preview`）；`flash-next` 的 station 随实际加载站更新                                                                                           |
| `cluster_const.py`                                             | qwen 按站路由 `-a/-b` 已删（仅 `-c`）；用 `--station A` 或按需补回；Crucible 模型默认 A，按站 `-a/-b/-c` 已有                                                                                                                                                                                                    |
| `inventory`/`ports`/手册                                       | 新隧道端口、站↔模型实际加载状态、三站并发口径同步                                                                                                                                                                                                                                                                |
| 站上 `opencode.jsonc`                                          | 已含 `local / strixfold / openrouter / crucible` 四个 provider；`opencode models` 可列 `crucible/*`（需确认模型 id 与 `ROUTE_TABLE` 一致）                                                                                                                                                                       |

### 11.4 推荐落地步骤

| 步骤 | 动作                                                                                                                                                           | 验收                                                                                                    |
| ---- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| 0    | 用主控含 `paramiko` 的 `py` 跑 `cluster.py status`，确认三站当前加载态；清掉残留 18083 ssh 进程                                                                | 三站 `/health` 读数明确                                                                                 |
| 1    | `cluster.py unload deepseek-v4-flash-1214` 停 pair；`load qwen3.8-flash-next --station A`、`load mistral-5-nano --station B`、`load glm-5.3-flash --station C` | 三站 `/health` 分别返回 `halogen-qwen3.8-flash-next`、`nemochonk-nano-95b-a7b-preview`、`glm-5.3-flash` |
| 2    | 重配主控隧道/cc-switch provider（指向 A/B/C 的 8080/8790），确认主会话可用                                                                                     | 主控直调三站 `/v1/models` 200                                                                           |
| 3    | 补 `ROUTE_TABLE` / `JUDGE_TABLE` 条目并跑 `rpc_check` 门禁                                                                                                     | `agent-cli route` 可解析；`review` 可选三族判官                                                         |
| 4    | 写任务卡模板（research / implement / review）并派发冒烟：三站各 1 张 readonly 卡                                                                               | 三卡并行、`.agent-run.json` 完整、accept 通过                                                           |
| 5    | 异构评审试点：产出=qwen，判官=glm（或 mistral）；对比同族评审                                                                                                  | 判官族 ≠ 产出族；findings 可追溯                                                                        |
| 回滚 | `unload` 三模型 → `load deepseek-v4-flash-1214` 恢复 pair；恢复 cc-switch/隧道                                                                                 | 主会话恢复 dsv41                                                                                        |

### 11.5 风险与待验证

| 风险/缺口          | 说明                                                                      | 缓解                                                                  |
| ------------------ | ------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| 停 pair 断主会话   | cc-switch 当前指向 18084→C:18080 dsv41；停 pair 后主会话无后端            | 先切 cc-switch 到新基座并加隧道；保留回滚脚本                         |
| GLM/qwen 内存紧    | GLM 门 116 GiB（A 加载后仅余约 14 GiB）；qwen 约 110–117 GiB              | 一站一模型、不共置；加载前 `estimate`；留意 UMA fit/LOWERING 日志     |
| Crucible 按需/互斥 | 无 systemd、不常驻；mistral 与 glm 同站共用 :8790 互斥                    | 只在不同站各放一个；用完 `unload`                                     |
| mistral Preview    | 官方标注 Preview，不进生产基线；仅推理授权                                | 只做执行/草稿/初筛；不作为唯一判官；先跑 `domain_matrix` 冒烟         |
| 本地引擎忽略 model | 请求 `model` 字段可能被忽略，实际由已加载模型应答                         | 以 `/health`、`/v1/models` 校验；`agent-cli` 响应模型校验 fail-closed |
| D6/D7 表漂移       | `strixfold/dsv41` station 仍写 A；qwen 按站名仅 `-c`；缺 mistral/glm 条目 | 本批登记，实施时同步修表并过 `rpc_check`                              |
| 隧道退役           | 18081/18082/18083 已退役，仅 18084                                        | 重配前先确认端口与进程；清理残留                                      |
| 并发口径           | 各站 slots/streams=4，但 O-18 铁律仍是“跨站各 1 并发”                     | 3 站最多 3 个子代理任务；`split` 按站扇出                             |
| 家族判据           | 跨站不自动带异构                                                          | 按实际模型 id 记录 family；`judge.family ≠ producer.family`           |

## 12. 补档（v1.3）：New Agent vs New Bot 功能价值分析

> **补档缘起（2026-12-31）**：此前仅对话分析，未落档。本节归档“Orca 界面创建 Bot / Agent 功能对用户的价值”评估。

### 12.1 两个入口的本质区别

|          | New Agent（Agent Tab） | New Bot                                          |
| -------- | ---------------------- | ------------------------------------------------ |
| 本质     | 一次性的编码会话       | 常驻、有身份的“数字同事”                         |
| 生命周期 | 跟着 workspace/任务走  | 持久存在，可暂停、可共享、可被唤醒               |
| 触发方式 | 打开标签页主动对话     | 你、Slack、Linear、GitHub、定时自动化都能找它    |
| 上下文   | 当前仓库/工作区        | 自己的家目录 + 绑定项目 + 技能 + 记忆（SOUL.md） |
| 产物     | 代码改动/会话记录      | 会话、Items、Needs you、活动流、可分享的 bot     |

Bot 记录结构证据：`src/shared/bots/bot-record-schemas.ts:141-254`（`folder`/`folderWorkspaceId`、`chatSessionId`、`skillProjects`、`projectSecretGrants`、`hostMcpServers`、`automations`、`members`/`shares`、`tidyUp`、`itemsStale`、`lookAround`）。

### 12.2 用户价值维度

| 价值维度   | 具体机制                                                    | 用户收益                                         |
| ---------- | ----------------------------------------------------------- | ------------------------------------------------ |
| 持续性     | 固定身份、家目录、持续 Chat、SOUL.md 首启设置、夜间 Tidy-up | 不用每次重新交代背景；规范、偏好、历史决策沉淀   |
| 可委派     | 后台运行、定时自动化、Needs you 审批                        | 把“等我回来再做”变成“它先做，卡住再找我”         |
| 多入口     | Slack（每 bot 独立 App）、Linear、GitHub；Who can ask 名单  | 在 Slack/Issue/PR 发起，结果回到原地，不用切 IDE |
| 团队杠杆   | Orca 账号共享、邀请、分享链接、模板/导入、群聊              | 一个人调好的 bot 可复制给全组；新人开箱即用      |
| 专家协作   | 多 bot 群聊、peer request、审批 dock                        | 架构/实现/评审各一个 bot，在一个房间里协作       |
| 环境与权限 | 选择 agent/模型/权限模式；项目密钥白名单；Host MCP 开关     | 能力和边界可治理，不是“全权限裸奔”               |
| 注意力管理 | Needs you、Items、Stale、活动流、通知                       | 只在中途决策和完成时打扰你，减少盯盘             |

### 12.3 五个最高价值场景

1. **仓库常驻操作员**：绑定 `orca-main`，加载项目技能与 Spec Workflow MCP，负责查状态、跑门禁、整理证据、回答规范问题（与 §10/§11 的指挥/入口 Bot 对应）。
2. **异步/定时任务**：夜间跑回归、生成 release notes、扫描 TODO、整理 issue；早上看 Needs you。
3. **多入口接单**：Slack 里 @bot 提需求 → 本机仓库执行 → 回帖 + 附证据；Linear issue 同理。
4. **专家团**：`architect-bot` + `reviewer-bot` + `tester-bot` 群聊，互相 peer request，人做最终裁决。
5. **团队复制**：分享链接/模板发给同事，对方一键创建，保留技能、权限与连接器配置。

### 12.4 代价与风险

| 风险         | 说明                                                                          |
| ------------ | ----------------------------------------------------------------------------- |
| 安全边界变宽 | 连接器 + 项目密钥 + Host MCP + 本机账号，配置错误代价高于 Agent Tab           |
| 提示注入     | Slack/Issue/PR 内容进入上下文，需审批与权限模式兜底                           |
| 运维复杂度   | agent 是否安装、模型是否可用、host 能力是否支持，都会导致“创建成功但跑不起来” |
| 成本与噪声   | 常驻 + 自动化 + 多 bot 群聊放大模型调用；bot 数量膨胀需命名/归档/Stale 策略   |
| 记忆腐化     | SOUL.md/Tidy-up 长期不校验会把过时规范当事实                                  |
| 非治理替代品 | 不能替代 CI、代码评审和权限系统，只是串起“请求入口 + 执行 + 汇报”             |

### 12.5 产品判断

**Bot 的价值不在“更花哨的聊天框”，而在把 Agent 变成可寻址、可治理、可持续的 worker。**

- 一次性编码、临时排错 → 用 Agent Tab，成本最低。
- 高频、重复、上下文重、跨入口、需要团队共享 → 用 Bot，价值最高。
- 需要严格流程（如 Spec Workflow）→ Bot 是合适的“流程操作员”，但插件不会自动驱动 agent，仍需常驻指令 + 门禁/审批兜底。

一句话：**Agent 是“你操作的工具”，Bot 是“替你值班的同事”；前者提升单次效率，后者提升持续吞吐与团队复制能力。**

## 13. 补档（v1.3）：RPC 原生派发 vs Orca 编排的优点与不可替代性

> **补档缘起（2026-12-31）**：此前仅对话分析，未落档。本节归档“相比于 RPC 原生派发，Orca 编排优点与不可替代是什么”。

### 13.1 一句话结论

**RPC 原生派发解决“把任务送到哪台机器上跑”，Orca 编排解决“谁让它跑、谁批准、跑到一半怎么纠偏、结果给谁看、怎么复用给团队”。前者是算力调度层，后者是责任链层——这就是不可替代的部分。**

### 13.2 逐项对比

| 能力            | RPC 原生派发                                      | Orca 编排                                         | 是否不可替代                          |
| --------------- | ------------------------------------------------- | ------------------------------------------------- | ------------------------------------- |
| 机群调度        | 三站路由、锁、split/batch、引擎生命周期，成熟确定 | 不自己做，调用 RPC                                | 否，RPC 更强，Orca 不该重造           |
| 任务执行        | 卡片 → 站点 → RunReport/Verdict，适合无人值守批量 | 会话/工作区执行，可中断、可继续                   | 否，各有优势                          |
| 人在环审批      | 基本没有；卡是原子的，跑完看日志                  | 权限模式、Needs you、逐次批准/拒绝                | **是**，RPC 要补等于重建一层 UI       |
| 中途纠偏        | 只能等卡结束或杀进程                              | 可打断、补充指令、换模型、改权限                  | **是**                                |
| 代码审阅闭环    | 产出 agent-out 工件                               | worktree + diff + 终端 + 提交/PR 审阅             | **是**，RPC 停在“产物”，Orca 管“合入” |
| 身份与记忆      | 每次卡片自带上下文                                | 常驻 bot、SOUL.md、Tidy-up、持续 Chat             | **是**                                |
| 多入口          | 命令行/脚本                                       | Slack、Linear、GitHub、手机、桌面                 | **是**                                |
| 团队复制        | 共享仓库和说明                                    | bot 分享链接、模板、群聊、Who can ask             | **是**                                |
| 异构 agent      | 绑定本地模型栈/opencode                           | Claude、Codex、Gemini、ACP、本地 RPC 可并存       | **是**（架构级差异）                  |
| 安全治理        | 项目级配置、scrubber、local-only                  | 插件审批指纹、密钥白名单、Host MCP 开关、按人授权 | 部分，两者互补                        |
| 远程/移动连续性 | 仅本地集群                                        | 配对主机、Relay、手机审批                         | **是**                                |

### 13.3 三个真正“不可替代”

1. **人的决策面，而不是任务的执行面**：RPC 卡片模型是“提交—等待—取结果”，不适合“跑到一半发现方向错了”；改 prompt、换模型、拒绝危险命令、只批准一次工具调用，都需要可交互会话与审批面。Orca 的权限模式、Needs you、diff 审阅、终端接管是 RPC 原生派发没有、补起来等于重写一个 IDE 的东西。
2. **组织身份与多入口，而不是单次调用**：RPC 不知道“谁提的需求、有没有权限、结果回哪个 Slack 线程、worker 能不能分享给同事”；Orca 的 bot 把这些变成产品能力。给 RPC 写一个 Web 表单，写出来的其实就是 Orca 的 bot 层。
3. **代码生命周期，而不是代码生成**：RPC 能生成改动，但 branches、worktrees、diff、review、merge、PR 反馈不在它的模型里；Orca 把 agent 产出放回可审阅、可回滚、可合并的工程流程。

### 13.4 RPC 不该被替代的部分

- 三站并发铁律、同站不叠加、锁与 workspace sync：实测踩出来的，Orca 不应复制一套。
- 引擎加载/卸载、模型路由、`local-only` 保密路由、scrubber：属于机器与合规层。
- 无 UI 依赖的确定性批处理：CI、夜间回归、批量评审，RPC 原生更便宜、更稳。
- 当前纯扇出能力：RPC 的 `split` 比 Orca 侧成熟；Orca 的 DAG（`needs`）仍需分波兜底。

### 13.5 边界建议

```text
RPC：算力、站点、锁、引擎、确定性批处理、保密路由
Orca：身份、入口、审批、会话、worktree/diff、团队共享、证据呈现
接口：Orca 通过 MCP/CLI 调 RPC，不接管 RPC 的调度内部
```

“Orca 吸收 RPC”正确的吸收对象是**协议与结果**（TaskContract/RunReport/Verdict → 会话/证据/审批），不是**调度器与引擎**。Orca 编排的不可替代性，归根到底是把“机器能算”变成了“组织敢用”。

## 14. P1 单 Bot 全流程验证（12-31）

### 14.1 环境与配置

- dev 实例：默认 bundled dev 模式（`ORCA_BACKGROUND_LAUNCH=1` + `--shared-profile`，profile `%APPDATA%\orca-dev`），CDP 显式 `REMOTE_DEBUGGING_PORT=9348`（端口 sweep 曾报无空闲端口）。
- 注意：v1.4.324 下 `ORCA_DEV_BUNDLED=0` 会触发渲染器崩溃：`agent-status-run.ts` → `agent-hook-relay.ts` 引入 `node:crypto` 被 Vite 浏览器外部化；默认 bundled dev 模式正常。P-002 的旧缓解参数仅对旧基线适用。
- 指挥 Bot：`Spec Commander`（id `838e44be-ff88-4f01-adbf-d15cb8b95b68`，folder `spec-commander`，chatSessionId `a16b40ab-6426-435f-b7ff-926bf727ee48`）
  - agent `claude`、model `claude-sonnet-5`、permissionMode `full-access`（经 cc-switch `127.0.0.1:15721` → RPC 集群）
  - `skillProjects`: `["3b2932ca-2b92-4542-bd1f-1186bb501394"]`（orca-main 仓库 id；设置页显示技能 1）
  - `hostMcpServers: true`（Tools 页可见 `Spec runner`，Bot 成功调用全部 5 个 MCP 工具）
  - `SOUL.md`：常驻指令（每次先 `spec_status`/`spec_step`，每步 `spec_gate`→`spec_audit`→`spec_evidence`；不跳过/不绕过 strictGate/不伪造输出）；聊天 UI 显示「已应用更新后的灵魂」。
- 插件设置：`strictGate: true`、`activeBatch: p001-orca-spec-workflow`；`spec.status` 的 `strict` 字段曾为 Python 硬编码 `false`（`spec_service.py:205`），12-31 g2 已改为读取便携 config `strictGate`，复跑读数 `strict=true`（§14.6）。

### 14.2 流程读数（Bot 实际调用）

| 步骤 | 工具                           | 真实读数                                                                                                                        |
| ---- | ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------- |
| 1    | `spec_status`                  | batch P-001、step 7（CHECKLIST）、gate dc-validator passed（2026-12-09T17:13:10+08:00）、evidenceCount 1、warning gate 超过 24h |
| 2    | `spec_step`                    | step 7、requiredDocs `CHECKLIST.md`                                                                                             |
| 3    | `spec_gate(gate=dc-validator)` | ok=true、exitCode=0、findings「DC 契约校验通过：4 文件，0 结果，0 违规」、durationMs 1728                                       |
| 4    | `spec_audit(phase=all)`        | ok=true、exitCode=0、findings 1、durationMs 228；Bot 指出工具参数是 `phase` 而非 `scope`                                        |
| 5    | `spec_evidence`                | 最新记录 `ev-a45988958a2a`（2026-12-09，kind tool.after，tool read_file），evidenceCount 1                                      |

- 运行后插件 `spec.status`：gate 更新为 `2026-12-31T22:16:40+08:00` passed、warnings=[]、evidenceCount 仍为 1。
- 门禁持久记录：`F:\Spec_Workflow\tools\spec_runner\sessions\p001-orca-spec-workflow-dc-validator-20261231.jsonl`（ts `2026-12-31T22:16:40+08:00`，verdict pass，exit 0，head `13f4b8a1…`）。

### 14.3 发现的缺口：Bot 结构化会话不触发 `agent.tool.after`

- 现象：Bot 调用 5 个 MCP 工具后，`evidence/agent-tool.jsonl` 未新增行（仍 205 bytes / 12-28），`evidenceCount` 仍 1；插件日志也无 `spec.evidence.failed`（说明 hook 未触发，而非写入失败）。
- 根因：Bot 聊天走 Structured Agent Session，启动时 `src/main/runtime/agent-session/environment/structured-session-child-env.ts:35-46` 主动删除 `ORCA_PANE_KEY` 与 hook 运行时环境变量（注释：“Omit pane identity: hooks and mobile status assume a live PTY leaf”）；`~/.orca/agent-hooks/claude-hook.cmd:3` / `claude-hook-impl.cmd:7` 在无 `ORCA_PANE_KEY` 时直接退出，PostToolUse 不会上报；`agent.tool.after` 仅由 `src/main/agent-hooks/tool-events/agent-tool-plugin-hooks.ts` 在 hook 请求中触发。
- 影响：`agent.tool.after` 自动证据只覆盖 PTY 终端里的 agent；Bot/结构化会话需要显式证据写入通道，否则 P1「Bot 走完流程并留下 evidence」不成立。
- 选项：
  - A（推荐，插件侧小改）：新增 `spec_record_evidence`（或 `spec_evidence` 追加模式）MCP 工具，SOUL.md 要求每步结束调用；需按规范补 P-001 的 DESIGN/IMPLEMENTATION/CHECKLIST 与测试。**已实施并验证（§14.6）**。
  - B（Orca 核心）：让 structured session 也向插件派发 `agent.tool.after`；改动面大，宜作为上游提案（保留待评估，g4）。

### 14.4 strictGate 复核

- 插件设置 `strictGate=true`，worker `main.mjs:176` 读取并在 `agent.prompt.before` 中调用 `decidePrompt(status, true)`；当前 gate passed，不触发拒绝。
- 拒绝路径（gate failed + 程序化 prompt → deny）由 P-001 HOOK-1 真机验证覆盖；`spec.status.strict` 字段恒为 false 属展示字段缺陷，**12-31 g2 已修正**：worker 把 `strictGate` 写入便携 config，`spec_service.status` 读取；真机复跑 `strict=true`（§14.6）。

### 14.5 结论

P1 核心链路通过：单 Bot 按 SOUL.md 完成 `spec_status → spec_step → spec_gate → spec_audit → spec_evidence`，真实读数一致，门禁记录持久化，`skillProjects`/`hostMcpServers`/`strictGate` 均生效。未通过项：自动 evidence 写入（缺口见 §14.3）。下一步按选项 A 补证据写入工具后再复跑，方可把 P1 标为完成。

### 14.6 缺口关闭复跑（12-31 晚）

改动（g1+g2）：

- `spec_record_evidence(summary, batch?, kind='agent.step', tool='spec_record_evidence', status='ok', files?)`：第 6 个 MCP 工具；只追加 `evidence/agent-tool.jsonl`，`batch`/`step` 由服务层推导，字段白名单（`kind ∈ agent.step|agent.note|gate|audit|tool.after`，`status ∈ ok|failed|skipped`），非法输入 `MCP_INVALID_INPUT`；返回 `{ok, id, path, batch, step, evidenceCount, record}`。SOUL.md 每步结束要求调用。
- `SpecStatus.strict`：worker 在 activate/`spec.configure` 把 `strictGate` 写入便携 config；`paths.strict_gate()` 读取，未配置默认 false。
- 文档：P-001 DESIGN v1.7、IMPLEMENTATION v1.3、CHECKLIST v1.2（MCP-6/MCP-7/SIG-6）、ACCEPTANCE v1.4、DEVLOG；P-002 v1.4 §7.4（g3）。

验证读数：

| 项                           | 结果                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Python 单测                  | 34/34 OK（含 `test_record_evidence_appends_and_counts`、`test_record_evidence_rejects_invalid_fields`、`test_status_strict_reflects_portable_config`、MCP 协议 `call_tool`）                                                                                                                                                                                                                                                                                             |
| Node worker 测试             | 11/11 pass（`spec.configure` 写 `strictGate`）                                                                                                                                                                                                                                                                                                                                                                                                                           |
| 真机 dev                     | 默认 bundled 模式 + `--shared-profile` + `REMOTE_DEBUGGING_PORT=9348`；插件 `local.spec-workflow` running                                                                                                                                                                                                                                                                                                                                                                |
| Bot 复跑（`Spec Commander`） | `spec_status`：strict=true、evidenceCount=1 → `spec_step`：Step 7 / CHECKLIST.md → `spec_gate(dc-validator)`：ok=true、exitCode=0、240ms → `spec_audit(phase=all)`：ok=true、230ms → `spec_record_evidence`：写入 `ev-5780ca15248d`（kind=agent.step，status=ok，files=CHECKLIST.md，evidenceCount 1→2）→ `spec_status`：evidenceCount=2、gate 2026-12-31T23:38:30+08:00 passed、warnings=[] → `spec_evidence`：返回 2 条（旧 `ev-a45988958a2a` + 新 `ev-5780ca15248d`） |
| 门禁持久记录                 | `F:\Spec_Workflow\tools\spec_runner\sessions\p001-orca-spec-workflow-dc-validator-20261231.jsonl` 追加 seq 2（ts 2026-12-31T23:38:30+08:00，verdict pass，exit 0）                                                                                                                                                                                                                                                                                                       |
| 实例状态                     | 验证后已停止，electron 残留 0                                                                                                                                                                                                                                                                                                                                                                                                                                            |

结论：P1 单 Bot 全流程（含显式 evidence 写入）通过；g1/g2/g3 关闭，g4（Orca 核心向 structured session 派发 `agent.tool.after`）见 §15 评估。

---

## 15. g4 评估：structured/Bot 会话派发 `agent.tool.after`（2027-01-01）

### 15.1 问题

Bot 聊天走 Structured Agent Session：子进程环境删除 `ORCA_PANE_KEY` 与 hook 运行时环境（`structured-session-child-env.ts:35-46`、`spawn-env-keys.ts:9-19`），`claude-hook.cmd` 等脚本因无 pane key 直接退出，HTTP hook 请求不会到达 `hook-request-handler.ts:172-215`，因此 `agent.tool.after` 只覆盖 PTY 终端里的 agent。插件侧已用 `spec_record_evidence`（§14.6）补显式证据，但自动证据仍缺失。

### 15.2 代码事实（锚点）

| 事实                                                                                                                                              | 位置                                                                                                                                                                                                                                                                                                                                                                                                          |
| ------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 现有 `agent.tool.after` 只由 HTTP hook post 触发；`notifyPluginHook` 为 observe-only（不等待、吞错）                                              | `src/main/agent-hooks/tool-events/agent-tool-plugin-hooks.ts:33-49,94-120`；`src/main/plugins/hooks/plugin-hook-dispatch.ts:27-29,66-70`                                                                                                                                                                                                                                                                      |
| hook payload 字段：`agent`、`workspaceId`（可空）、`terminalId?`、`tool`、`input`、`callId?`、`output?`                                           | `src/shared/plugins/events/plugin-hook-payloads.ts:109-130,196-203`                                                                                                                                                                                                                                                                                                                                           |
| 所有 structured 会话经事件 sink 写 journal：`appendItem` / `tryAppendResolvedItem` / `tryReviseResolvedItem` / `tryAppendTransition`              | `src/main/native-chat/agent-session-wire/journal-ingress/structured-agent-session-event-sink.ts:87-173,225-339`；`.../journal-ingress/structured-agent-session-resolved-append.ts:107-135`；`.../journal-ingress/structured-agent-session-transition.ts:60-103`                                                                                                                                               |
| 各 provider 都把工具调用归一为 `AgentJournalToolCallItem`（`kind:'tool-call'`，`state: running/completed/failed`，含 `name/input/callId/output`） | Claude：`src/main/claude/structured/journal/claude-structured-item-translation.ts:188-202`、`claude-message-journaling.ts:215-273`；Codex：`src/main/codex/structured/items/codex-structured-item-translation.ts:87-177`；ACP：`src/main/acp/timeline/acp-tool-timeline.ts:143-180`、`.../agent-session-timeline/provider-timeline-plan.ts:95-135`；PI：`src/main/pi/rpc/rpc-messages.ts` 含 `tool-call` 映射 |
| host 可在创建 sink 时拿到 session 记录：`AgentSessionRecord.provider`、`location.workspaceId`                                                     | `src/main/native-chat/agent-session-wire/host/structured-agent-session-host-runtime-state.ts:239-253`（`deps.store`）；`src/shared/agent-session/lifecycle/agent-session-record.ts:62-68,128-137`                                                                                                                                                                                                             |
| 历史补齐/回放也走 `tryAppendTransition`，必须与实时事件区分                                                                                       | `.../acquisition/structured-agent-session-history-catch-up.ts:131-135,205`；at-rest sink `appendItem` 为空实现（`.../acquisition/structured-agent-session-at-rest-history-sink.ts:18-23`）                                                                                                                                                                                                                    |

### 15.3 方案对比

| 方案                             | 做法                                                                                                                                | 覆盖                                                                | 改动面/风险                                                                                                                                          | 结论                 |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- |
| A 现状（`spec_record_evidence`） | Agent 按 SOUL.md 每步显式调用 MCP 工具                                                                                              | 所有 Agent/会话                                                     | 已实现；依赖 Agent 自觉，非自动                                                                                                                      | 保留为兼容路径       |
| **B1 主进程 journal 层派发**     | 在 structured 会话事件 sink 提交路径观察 `tool-call` 终态，host 注入回调组装 payload 后 `notifyPluginHook('agent.tool.after', ...)` | Claude/Codex/ACP/PI 等所有写 journal `tool-call` 的 structured 会话 | 核心改动集中在 sink + host 注入 + helper + 文档/测试；不改子进程 env 与 CLI hook 脚本；仅本地进程                                                    | **推荐（上游提案）** |
| B2 保留 hook 环境 + 会话身份     | 给 structured 子进程保留 hook port/token，新增非 pane 的会话身份，改各 agent hook 脚本守卫与 server 归属检查                        | 依赖各 CLI hook 的 agent                                            | 需改 `structured-session-child-env`、~10 个 agent hook 脚本、server/owner 校验；易把 structured 会话误当 PTY leaf 污染 status/mobile；跨平台脚本面大 | 否决                 |

### 15.4 推荐设计（B1）

1. **注入回调**：`createDeferredStructuredAgentSessionEventSink` 增加可选 `onToolCallCompleted`；`StructuredAgentSessionHostRuntimeState.mintEventSink` 用 `deps.store.getRecord(sessionId)` 取 `provider` 与 `location.workspaceId` 后组装 payload，调用 `src/main/agent-hooks/tool-events/` 新增的 `notifyStructuredAgentToolCall`（内部先 `pluginHookWanted('agent.tool.after')`，未订阅零开销）。
2. **触发时机**：仅在实时 provider 事件的 item 提交成功后观察；`body.kind === 'tool-call'` 且 `body.state` 首次变为 `completed`/`failed` 时触发一次；`running` 不触发；历史补齐/回放/恢复的写入显式跳过（给 transition/item 加 live 标记或仅从实时路径调用）。
3. **去重**：每会话维护有界 `terminalCalls` 集合，键为 `callId`（缺失用 item identity）；同一调用后续 revision（补 `editPatch`/`mcpApp`/output 刷新）不重复触发。
4. **字段映射**：`agent = record.provider`；`workspaceId = record.location.workspaceId`；`terminalId` 省略（无 PTY leaf）；`tool = body.name.slice(0,256)`；`input = body.input`；`callId = body.callId`（≤256，超长省略）；`output = body.output`（journal 已做上限截断，缺失则省略）。
5. **语义与文档**：`agent.tool.after` 仍为 observe-only、不阻塞；更新 `plugin-hook-payloads.ts` 的 summary 与 `host-api.md`/manifest 文档（含生成的 `bundled-skill-guides.ts`），说明覆盖“Orca 终端或 structured chat 中完成的工具调用”。不新增 `agent.tool.before`（涉及审批/改写/跨 provider 输入语义，风险过大）。

### 15.5 风险与未决

| 风险              | 说明                                                               | 缓解                                                                                                 |
| ----------------- | ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| 历史/回放误触发   | 历史补齐、恢复、导入复用同一 sink 写入路径                         | 仅实时事件路径触发；历史 transition 显式跳过；单测覆盖                                               |
| 重复触发          | 同一工具行可能被 revision（output/editPatch/mcpApp）               | 每会话 `(callId/itemId)` 终态去重 + 有界集合                                                         |
| provider 覆盖差异 | 未写 `tool-call` journal item 的 provider/未来 provider 不会触发   | 以 sink 层归一化为准；新增 provider 契约要求写 `tool-call` 终态；测试矩阵按 Claude/Codex/ACP/PI 抽查 |
| 输出被截断/脱敏   | journal `output` 受 `JOURNAL_TOOL_OUTPUT_CAP_BYTES` 限制           | hook 语义为“结果摘要”；需要完整输出时由插件读 journal/工具产物                                       |
| 远程/WSL/SSH      | plugin hook runner 在当前进程；远程 runtime 无本地插件宿主时不触发 | 与现有 `agent.tool.after` 文档一致声明“本地会话”；远程派发另立提案                                   |
| 子代理/后台任务   | subagent 工具调用也产生 `tool-call` 项                             | 首版全部上报（与 PTY hook 一致），后续可按需加 `parentToolUseId` 字段（schema 可选扩展）             |
| 双重投递          | 若未来 structured 会话也启用 CLI hook 路径                         | 保留 `callId` 幂等；同一会话二选一投递或插件侧按 `callId` 去重                                       |
| 文档生成漂移      | `bundled-skill-guides.ts` 由生成脚本产出                           | 修改 payload summary 后跑生成校验/测试                                                               |

### 15.6 验收判据（上游提案）

1. 本地 structured 会话（Claude/Codex/ACP 至少各 1）完成工具调用后，订阅插件收到 1 次 `agent.tool.after`，字段符合 schema（`agent`、`workspaceId`、`tool`、`input`、`callId`、`output`；无 `terminalId`）。
2. PTY 终端路径行为不变，不产生双投递；无插件订阅时无额外日志/等待。
3. 历史导入/补齐/回放/恢复不触发 hook；同一工具行多次 revision 只触发一次。
4. hook 处理慢或失败不影响 Agent 执行（observe-only）；会话关闭后不泄漏去重状态。
5. 单测覆盖：payload 映射、终态去重、历史跳过、无 workspace/无记录兜底（`workspaceId: null`）、无订阅短路；并更新 hook 文档与类型生成物。

### 15.7 结论

- **推荐 B1 作为上游提案**：改动集中在 structured 会话事件 sink 与 host 注入层，复用现有 `notifyPluginHook` 与 payload schema，不触碰子进程环境、CLI hook 脚本和 pane 归属逻辑，符合 P-001 I-2（不改 Orca 核心）与 observe-only 语义。
- **B2 否决**：保留 hook 环境/身份会重新打开 pane 归属与 status/mobile 污染面，跨 agent 脚本改动大。
- **本批动作**：仅完成评估落档，不在本 fork 修改 Orca 核心；插件侧 `spec_record_evidence` 继续作为 Bot/结构化会话的兼容证据通道。若后续决定在本 fork 做原型，按 §15.4/§15.6 以最小改动实施并补对应测试。

---

## 16. P2 执行记录（2027-01-01）

### 16.1 完成项

| #   | 动作                                       | 结果与证据                                                                                                                                                                                                                                                                            |
| --- | ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | `inventory/projects.yaml` 注册 `orca-main` | 追加 `{id: orca-main, label: Orca, root: 'D:\orca-main', status: active, since: 2027-01-01}`；`rpc_check --only projects` PASS（6 条 active / 6 字符串位点）；`--list-projects` 含 `orca-main`                                                                                        |
| 2   | 编写 `task-card-Step1-research.md`         | `examples/plugins/spec-workflow/cards/task-card-Step1-research.md`（`flash-next-a`、`readonly: true`、`local-only`、`timeout_s: 600`、`accept` 6 项 + `evidence-manifest`）；另建无附件分片卡 `-s1.md` / `-s2.md` 用于共享锁并行对比；新增 `.agentsync`（同步包 40–41MB）             |
| 3   | `cluster.py agent runs` 监控三站           | 单卡冒烟 `agent-out/202701011339241152`：exit 0、accept 1、collect ok、run_s 210；`cluster.py agent runs` 台账可读 `orca-main` 终态（含 `accept=true`、`collect=ok`）                                                                                                                 |
| 4   | 串行 vs 并行 wall-clock                    | 串行：s1（`flash-next-a`→A 站 qwen）wall 67.6s/run_s 53 + s2（`strixfold/dsv41`→18084 B+C pair）wall 41.2s/run_s 26 = **108.8s**；并行：两卡同时派发（无附件 readonly 共享锁 `mode=shared`）wall **48.5s**（run_s 33+29，均 exit 0/accept 1）→ **2.24×**、省 **55.4%**（ratio 0.446） |

### 16.2 产物位置

- 任务卡：`examples/plugins/spec-workflow/cards/task-card-Step1-research.md`、`-s1.md`、`-s2.md`
- 同步排除：`.agentsync`（排除 `node_modules/out/mobile/.cache/.build/.tmp/.screenshots/native/src/resources/dist/...`）
- 运行证据：`agent-out/202701011339241152`（单卡冒烟）、`202701011410287554`（串行 s1）、`202701011411413013`（串行 s2）、`202701011412324675`（并行 s2）/`202701011412340298`（并行 s1）
- 台账：`D:\RPC\ops\station-bin\agent-runs.log`（`cluster.py agent runs` 可读）；DEVLOG 01-01 P2 行

### 16.3 限制与未决

- 当前拓扑仅 A 站有 8080 就绪引擎（`_station_ready.sh` 固定探测 8080）；B/C 站仅 18084（dsv41 pair）→ 本次并行是「A 站路由 + 双引擎（A qwen / B+C pair）」，**不是** A/B/C 三站各 1 卡扇出。
- 三站异构切换（停 StrixFold pair、重配隧道/cc-switch、补 `ROUTE_TABLE`/`JUDGE_TABLE`）仍未做，需用户裁决（见 §11.2/§11.4）。
- 串行/并行各只跑 1 轮且每次 wall 含约 40MB 工作区同步与调度开销；并行时 s1 `run_s` 33 比串行 53 快属单次噪声，但并行 wall 48.5s < 串行 run_s 之和 79s < 串行 wall 108.8s，方向明确。
- 下一步候选：P3 证据映射转换器（`agent-out/<ts>/.agent-run.json` → Spec evidence，`kind: cluster.task`）、P3 分波调度器设计、P4 OCR 审查臂试点。

---

## 17. P3-2/3 执行记录（2027-01-01，P-005 批次）

### 17.1 完成项

| #   | 动作                                  | 结果与证据                                                                                                                                                                                                                                                                                                          |
| --- | ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | 新增映射模块 `rpc_evidence.py`        | `discover_runs`（单 run/父目录/文件三入参，按名排序）+ `read_run`（`utf-8-sig` 兼容 PowerShell BOM，512KB 上限）+ `map_run`（`kind: cluster.task`，`tool: rpc.agent-cli`；station 四档 `loaded_snapshot → egress_pick.route_station → --station → unknown`；status `completed` 且 `accept.passed != false` → `ok`） |
| 2   | 锁内幂等追加 `evidence.append_unique` | 复用 `_prepare/_write`，在 `FileLock` 内按 `runId` 判重：重复返回既有 `id/record` 且 `duplicate=true` 不写行；10 线程并发测试仅 1 行                                                                                                                                                                                |
| 3   | 入口扩展                              | `EVIDENCE_KINDS` 加 `cluster.task`；MCP 第 7 工具 `spec_import_rpc_evidence(path, batch?, station?, root?, batches_dir?)` + `ALLOWED` 白名单；CLI `import-rpc-evidence --path ...`；`evidence-record.schema.json` 增 `runId/station/model/digest`                                                                   |
| 4   | 真实样本导入与 `spec_evidence` 可见   | `D:\orca-main\agent-out` 7 样本 → `spec/p005-evidence-mapper/evidence/agent-tool.jsonl` 7 行 `cluster.task`（ok=5 / failed=2；station A=3 / unknown=4；run1 `imported=7, evidenceCount=7` 247ms；run2 `skipped=7` 210ms）；Python 59/59、Node 11/11 绿                                                              |

### 17.2 产物位置

- 批次：`examples/plugins/spec-workflow/spec/p005-evidence-mapper/`（RESEARCH/DESIGN/IMPLEMENTATION/CHECKLIST/REVIEWS/ACCEPTANCE/PROGRESS/REVIEW-R5-QWEN + `evidence/agent-tool.jsonl`）
- 代码：`impl/mcp/spec_workflow_mcp/rpc_evidence.py`、`evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、`impl/schemas/evidence-record.schema.json`
- 测试：`impl/mcp/tests/test_rpc_evidence.py`（7）、`test_evidence.py`（9）、`test_tools.py`（8）、`test_mcp_protocol.py`（1）

### 17.3 限制与未决

- `station` 仅在 `loaded_snapshot.station`（3/7 样本）或 `egress_pick.route_station`（默认出网档，本批样本未触发）出现；其余诚实记 `unknown`，可用 `--station` 显式补充（P-005 U-2）。
- OCR JSON（`ocr review --format json`）转换器未做（P-005 U-1，E5）。
- P3 第 1 项（Orca 侧分波调度器）仍未实现；下一步候选：P3 分波调度器设计、P4 OCR 审查臂试点（含 OCR 转换器）。

---

## 18. P-006 调研支撑评估（2027-01-01，T3 纯调研）

> 完整文档：[P-006 RESEARCH](../p006-unresolved-research/RESEARCH.md) v1.0（T3 轻批，零代码/零门禁改动；回退点=删除 p006 目录 + 还原本文件与 DEVLOG 回写）；RULE-5 异基座复审由 Qwen 3.8 Flash Next 四轮完成并最终 **PASS（P1=P2=P3=0）**，见 [P-006 REVIEW-R5-QWEN](../p006-unresolved-research/REVIEW-R5-QWEN.md)。

- **评估结论**：P-003 §9 剩余未决事项与 P-005 §6.4 U-1/U-2 合并为 9 行评估（底层 12 项）：2 项明显缺调研支撑（U-1 OCR JSON 转换器字段/标准锚点；OCR recall 断言无来源）、2 项部分不足（U-2 station 归属标准；多 Bot 群聊锚点）、1 项设计调研充足并补学术锚点（`needs=` 已有 `D:\RPC` 2026-10-31 强调研，补 HEFT/MAST/AFlow）、1 项基本充足并补标准/学术锚点（成本治理补 OTel GenAI/FrugalGPT/RouteLLM/AFlow/cost-of-a-bug）、3 项充足/非调研缺口/待用户裁决（前沿被跑腿风险、macOS CI、三站异构/停 pair/mistral Preview）。
- **关键补充**：
  - U-1：OCR 源码 `LlmComment`/`jsonOutput`/SARIF v2.1.0 字段锚点 + OASIS SARIF v2.1.0、SLSA Build Provenance v1.2、OTel GenAI semconv、W3C Trace Context + CodeReviewBench/ICSE 2027/Roblox/Second Opinions/self-review/Review Beats Planning/FlashCodeReview/cost-of-a-bug/CodeReviewer 论文锚点；建议 `ocr.review` 字段含 `tool/model/traceId/digest/files/findings/disposition`，按 `runId` 幂等。
  - U-2：OTel `service.instance.id`/`host.name`、W3C Trace Context、SLSA `builder.id`、K8s Downward API `spec.nodeName` + RouteLLM/FrugalGPT/Orca OSDI'22/HEFT；建议记录 `station + host/instance + route source + trace`，缺失保持 `unknown`。
  - `needs=`：评估为**设计调研充足**（`D:\RPC` 2026-10-31 调研 10 系统官方文档 + S1/S2 结论 + 未实测项 §6；spec DESIGN §1.3 待用户确认），补 HEFT（DOI 10.1109/71.993206）/MAST/AFlow 学术锚点；未决在用户裁定 + 实施 + 真站实测，非调研缺口。
  - OCR recall：原断言无来源 → 改写为可测假设（本仓 precision/recall/actionability/cost per confirmed bug 待 pilot 实测 E5）；异构 reviewer 必要但不充分（Second Opinions 最多 8 个不同家族 reviewer 仍漏 33–47% 人类弱点、误差相关 2–4×）。
- **后续建议**：P-007（T1）OCR evidence mapper → P-008（T1/待裁定）分波调度 → P-009（T1）station 归属增强 → OCR 审查臂 pilot + 质量度量。

---

## 19. P-007 OCR 证据映射（2027-01-01，T1 完整管线）

> 完整文档：[P-007 RESEARCH](../p007-ocr-evidence-mapper/RESEARCH.md)（RESEARCH/DESIGN/IMPLEMENTATION/CHECKLIST/REVIEWS/ACCEPTANCE/PROGRESS/REVIEW-R5-QWEN + `evidence/agent-tool.jsonl`）；RULE-5 见 [P-007 REVIEW-R5-QWEN](../p007-ocr-evidence-mapper/REVIEW-R5-QWEN.md)。

- **落地**：新增 `ocr_evidence.py`（JSON/SARIF 双格式 → `kind: ocr.review`，`tool: ocr.review`；`runId=trace_id` 或 `ocr-<digest 前 16hex>`；状态 fail-closed；`findings` ≤20、`files` ≤50、`warnings` ≤10、`message` 脱敏截 200；`usage/budgetExceeded` 来自 `summary`；`disposition=unrecorded`），复用 `evidence.append_unique` 按 `runId` 幂等；`evidence._redact` 公开为 `redact`；`EVIDENCE_KINDS` 加 `ocr.review`；MCP 第 8 工具 `spec_import_ocr_evidence` + CLI `import-ocr-evidence`；schema 增 OCR 可选字段与嵌套结构。
- **验证**：Python 70/70（基线 59→70，+11）、Node 11/11；3 个合成 fixture（`result.json`/`partial.json`/`report.sarif`，基于 OCR 源码结构体与官方 `cli-reference.md` 示例）导入 3 条 `ocr.review`（ok=2/failed=1；`partial`→failed、`budgetExceeded`、`warnings=1`；run1 244ms、重跑 `skipped=3` 230ms）；RULE-5 Qwen 3.8 Flash Next 五轮复审最终 **PASS（P1=P2=P3=0，J-Q=0）**，累计 13 项 P3 全部回写；验收 44/44 通过、0 待办（子集校验器 44 files、F 盘 `dc_validator` 44 文件 0 违规）。
- **限制与未决**：真实 OCR JSON 与 SARIF 产物已取证并导入（2027-01-02，`ev-90d109115c3e` + `ev-b75da6b55330`/`ev-f0ecc59f7fe8`/`ev-3ea8857d28b9`，A 站 halogen Qwen / OCR v1.15.7；真实 SARIF 3 份：空 results、2 findings、partial；真实样本 E5 关闭，P-006 U-1 关闭）；SARIF `endLine` 缺省回退 `startLine`、多 run 汇总/全 run invocation fail-closed 与 4 个 low（iterdir OSError、SARIF 外部指纹脱敏、level 缺省 warning、startLine 缺省 1）已修复（2027-01-02，P-007 ACCEPTANCE §7.2/§7.4）；SARIF `partial` 因 `executionSuccessful=true` 映射为 `ok`+warnings（状态敏感场景优先 JSON）；OCR 质量/成本 pilot 仍属 P-006 U-4；`disposition` 固定 `unrecorded` 不伪造。

---

## 20. P-009 station 归属增强（2027-01-02，T1 完整管线）

> 完整文档：[P-009 RESEARCH](../p009-station-attribution/RESEARCH.md)（RESEARCH/DESIGN/IMPLEMENTATION/CHECKLIST/REVIEWS/ACCEPTANCE/PROGRESS/REVIEW-R5-QWEN + `evidence/agent-tool.jsonl`）；RULE-5 见 [P-009 REVIEW-R5-QWEN](../p009-station-attribution/REVIEW-R5-QWEN.md)。

- **落地**：`rpc_evidence.py` 的 `_station` 返回 `(station, stationSource)`（四档 `loaded_snapshot`/`egress_pick`/`explicit`/`unknown`），`egress_pick` 档内优先实际派发站 `chosen`（回退 `route_station`）；新增 `_text`/`_attribution` 映射 `host`（`exec_host`，截 128）、`instance`（`instance_id`→`session_id`→`unknown`）、`traceId`（`trace_id`→`unknown`），缺失/空白/非字符串诚实 `unknown`；`map_run` 记录增四字段，`summary` 格式不变；`spec_service.import_rpc_evidence` 汇总 `records[]` 增 `stationSource` 并取落盘记录（重复导入不改写既有归属）；`__main__.py` 的 `--station` help 明确仅兜底（记 `stationSource=explicit`）；schema 增 `stationSource`（enum 四值）/`host`/`instance`（`traceId` 已有）。
- **验证**：Python 75/75（基线 74→75，+1；`test_rpc_evidence.py` 8）、Node 11/11；真实 7 样本导入 7 行（277ms，`host=scott-lau-NEX.local` 7/7、`instance/traceId=unknown` 7/7、`stationSource` loaded_snapshot 3/unknown 4）+ 合成 3 run 导入 3 行（202ms/213ms，**合成，非真实 B/C 站派发**：`egress_pick` chosen→C、`explicit` C、`instance_id=worker-7`+`trace_id`）；重跑 `skipped=7/2/1`，`evidenceCount=10`；RULE-5 Qwen 3.8 Flash Next 三轮复审最终 **PASS（P1=P2=P3=0，无新发现）**，验收 40/40 通过、0 待办（见 P-009 CHECKLIST）。
- **限制与未决**：真实 B/C 站派发样本仍缺失（E5；7/7 真实样本为 A 站本地引擎 run，`egress_pick`/`explicit` 等分支由合成 fixture 验证）；RPC 当前不写 `trace_id`/`instance_id`（`agent-cli.ps1` grep 0 命中，真实样本 `traceId`/`instance` 恒 `unknown`；注入属 RPC 侧后续批次）；`loaded_snapshot` 仅 A 站样本出现；旧 P-005 7 行证据无新字段保持可读、不迁移。

---

## 21. 未立项调研补立项与登记（2027-01-02，T3 登记）

> 登记表：[P-006 候选批次登记表](../p006-unresolved-research/RESEARCH.md) §6.2；新立项批次：[P-008 RESEARCH](../p008-wave-scheduler/RESEARCH.md) / [PROGRESS](../p008-wave-scheduler/PROGRESS.md) / [REVIEW-R5-QWEN](../p008-wave-scheduler/REVIEW-R5-QWEN.md)。

- **立项**：`p008-wave-scheduler`（P-006 §6.2 原第 2 项 / U-3）立项——RESEARCH v1.0 整合 `D:\RPC` 2026-10-31 调研、`D:\RPC\spec\graph-shard-dependency`（DESIGN §1.3 status draft）与 P-006 §4.2.3 锚点（乙→甲1→甲2 分期、S1/S2 裁定点、实施边界 U-3-B、真站实测 U-3-T）；PROGRESS `open`，阻塞 O-184 S1/S2 裁定（未批复不进入 Step 3 设计）；RULE-5 异基座复审见 P-008 REVIEW-R5-QWEN（A 站 Qwen 升级期间改用主控站 opencode CLI 免费模型 NVIDIA Nemotron 3 Ultra；两轮：第一轮 PASS-WITH-FIXES → 第二轮 PASS，P1=P2=P3=0，无新发现）。
- **登记**：P-006 §6.1 新增 U-7（RPC 侧 `trace_id`/`instance_id` 注入，候选 B-02）/U-8（OCR `disposition`/`actioned`，候选 B-04），更新 U-3（P-008 已立项）/U-4（续轮 pilot 候选 B-03）/U-5（候选 B-06）/U-6（候选 B-05）；§6.2 由 4 行建议表改为 10 行候选批次登记表（B-01～B-10：已立项 1、已登记未立项 6、上游提案 1、非独立/用户裁决 2），并修正原表过时状态（P-007/P-009 已完成、首轮 pilot 已执行）。
- **边界**：纯文档登记，零代码/零门禁/零真值源改动；不改 `D:\RPC`；不替用户裁决 S1/S2。
- **后续（2027-01-02 裁定）**：用户批复 O-184 **S1 = `needs=` 数据依赖、S2 固定 `all_success`、P-008 边界优先 `D:\RPC` 侧**；P-008 RESEARCH v1.1 关闭 U-3-S1/S2/B、新增 U-3-W（`D:\RPC` 工作树隔离策略，实施前阻塞）；[P-008 DESIGN](../p008-wave-scheduler/DESIGN.md) v1.0 落盘（Step 3-4，映射设计基线 G1-G5/T1-T9）；实施落 `D:\RPC` 侧、未改 Orca 运行时。
- **P-008 实施（2027-01-02）**：`D:\RPC` 四提交（**已推送 origin/main `5bd3d009..b32157f5`**）`8aee7616` 乙（`SPLIT_NEEDS_UNSUPPORTED` exit 2 零子进程）/`1c848948` 甲1（`Get-SplitWaves` + `Get-SplitDispatchPlan -Width` + 逐波派发 + `SPLIT_SKIPPED` + join.json `waves/width_max/skipped/skipped_count`）/`74eb5726` 甲2（子卡 manifest 派生 + 波末 `Invoke-EvmStatePull` 回收 + `--Attach` 注入 + digest 校验）/`b32157f5` 收尾（T9 台账/索引/三文档状态回写 + XPORT⑦a/⑦b 补测 `SPLIT_TRANSFER_FAIL`）；夹具 `FM_GOLDEN_TEST` 先验红→绿（836/2→838/0、834/20→854/0、856/5→861/0、收尾 863/0），`rpc_check --quick` PASS；[P-008 CHECKLIST](../p008-wave-scheduler/CHECKLIST.md) 41 项 = 40 通过 + 0 失败 + 1 待办（真站 E5）；T9 台账回写、`D:\RPC` 推送与 `SPLIT_TRANSFER_FAIL` 补测（ERR-7）已于 `b32157f5` 关闭；未改 Orca 运行时。

---

**落档时间**：2026-12-30（v1.1 修正 2026-12-31；v1.2 追加 2026-12-31；v1.3 补档 2026-12-31；v1.4 验证 2026-12-31；v1.5 缺口关闭 2026-12-31；v1.6 g4 评估 2027-01-01；v1.7 P2 执行 2027-01-01；v1.8 P3-2/3 执行 2027-01-01；v1.9 P-006 调研支撑评估 2027-01-01；v2.0 P-007 OCR 证据映射 2027-01-01；v2.1 真实 OCR 产物取证 2027-01-02；v2.2 U-4 OCR 质量 pilot 2027-01-02；v2.3 P-009 station 归属增强 2027-01-02；v2.4 补立项与登记 2027-01-02）
**分析基座**：DeepSeek-V4.1-Flash  
**依赖批次**：P-001（Spec Workflow 插件）、P-002（Rolldown OOM 分析）

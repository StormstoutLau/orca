---
id: p003-task-collaboration-RESEARCH
type: research
version: 1.1
status: active
date: 2026-12-31
depends: [p001-orca-spec-workflow-DEVLOG, p002-rolldown-oom-RESEARCH]
upstream: null
---

# P-003 Spec Workflow + Orca Agent 协作 + RPC 框架任务派发策略

> **Spec 步骤**: Step 1-2
> 批次：`p003-task-collaboration`（诊断轻批，T3 口径）
> 时间：2026-12-30（v1.1 修正 2026-12-31）
> 裁剪说明：纯调研/分析，零运行时与接口变更；四件套合并为本文件，后续若实施去重升级再补 DESIGN/CHECKLIST。
> **v1.1 修正**：§10 替换原“3 类常驻角色 + 任务级临时 agent”提案，改为“前沿闭源指挥 + 开源/本地执行 + 确定性审查臂（OpenCodeReview）+ 异构评审”。§0 第 4 条与 §7 路线图已同步修订。

## 0. 结论摘要

1. **Spec Workflow 插件不自动驱动 Agent** —— 它提供“状态查询 + 门禁校验 + 证据记录 + 可选拦截”，Agent 必须在常驻指令里显式调用 `spec_status/spec_step/spec_gate/spec_audit`。
2. **Orca 协作三层**：Bot（持久身份/多入口） → Structured Agent Session（编排/派发） → Bot Dispatch（树状追踪/身份判定）。
3. **RPC 框架三机集群铁律**：每站 1 并发、跨站 ≤3、readonly 共享锁、实现独占 worktree、分波调度兜底 `needs=`。
4. **成本策略**：默认本地模型（OpenCode/llama.cpp）跑调研/设计/实现/门禁；仅“异构评审/疑难任务” escalation 到 CodeBuddy/Claude Code，设硬性额度上限（如每批次 ≤3 次）。
5. **证据统一**：Orca `agent.tool.after` + RPC `agent-out` 双轨回收，映射为 Spec evidence（`kind: cluster.task`）。
6. **v1.1 修正（见 §10）**：不做“3 类常驻角色 + 任务级临时 agent”；改为 **前沿闭源模型指挥（规划/裁决/疑难）+ 开源/本地模型执行（任务卡）+ OpenCodeReview 确定性审查臂 + 异构评审**；常驻只保留 1 个指挥/入口 Bot。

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
- 统一映射为 Spec evidence：`kind: cluster.task`，带 `station/model/runId/digest`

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

| 阶段             | 目标                           | 关键动作                                                                                                                                                        |
| ---------------- | ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **P0（已完成）** | Spec Workflow 插件可用         | 插件安装、MCP 注入、面板/状态栏/命令验证                                                                                                                        |
| **P1（进行中）** | 单 Bot 执行完整流程            | 1. 写 Bot 常驻指令（SOUL.md）<br>2. 配置 `skillProjects` + `strictGate`<br>3. 单步验证 `spec_status → spec_gate → spec_audit`                                   |
| **P2**           | RPC 并行加速 Step 1/2/4        | 1. `inventory/projects.yaml` 注册 `orca-main`<br>2. 编写 `task-card-Step1-research.md`<br>3. `cluster.py agent runs` 监控三站<br>4. 对比串行 vs 并行 wall-clock |
| **P3**           | Step 3/5/9 分波调度 + 证据统一 | 1. 实现 Orca 侧分波调度器（补 `needs=` 缺口）<br>2. RPC 产物 → Spec evidence 映射<br>3. `spec_evidence` 能看到并行分片                                          |
| **P4**           | 成本治理 + 多 Bot 协作         | 1. 部署 `cost_policy` 配置（见 §10 修正）<br>2. 1 个前沿指挥/入口 Bot + 临时任务卡工人（非 4 个常驻 Bot）<br>3. OpenCodeReview 审查臂 + 异构 reviewer 接入      |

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

## 9. 待办与风险

| 项                      | 说明                                                            |
| ----------------------- | --------------------------------------------------------------- |
| `needs=` 依赖执行未实现 | RPC 侧 draft，Orca 侧需分波调度兜底                             |
| 多 Bot 群聊协作未验证   | peer request、审批 dock 需实测                                  |
| CodeBuddy 额度硬限制    | 需在 `cost_policy` 中配置并监控                                 |
| macOS CI 仍待补         | GitHub runner 不可用，非测试失败                                |
| 证据映射工具缺失        | RPC `agent-out` / OCR JSON → Spec evidence 需开发转换器         |
| OCR recall 偏低         | 必须配异构 reviewer / adversarial critic 补 recall（§10.4）     |
| 前沿模型被“跑腿”风险    | 任务卡强制 `readonly`/`accept`；指挥只做决策；每批上限（§10.6） |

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
- **必须配异构 reviewer 补 recall**：OCR precision 高但 recall 低，不能作为唯一审查；按 RULE-5 用另一厂商前沿模型做需求对齐/回归评审，必要时加 Adversarial critic。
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

---

**落档时间**：2026-12-30（v1.1 修正 2026-12-31）  
**分析基座**：DeepSeek-V4.1-Flash  
**依赖批次**：P-001（Spec Workflow 插件）、P-002（Rolldown OOM 分析）

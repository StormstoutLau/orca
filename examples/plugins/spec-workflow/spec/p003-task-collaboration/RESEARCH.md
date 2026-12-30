---
id: p003-task-collaboration-RESEARCH
type: research
version: 1.0
status: active
date: 2026-12-30
depends: [p001-orca-spec-workflow-DEVLOG, p002-rolldown-oom-RESEARCH]
upstream: null
---

# P-003 Spec Workflow + Orca Agent 协作 + RPC 框架任务派发策略

> **Spec 步骤**: Step 1-2
> 批次：`p003-task-collaboration`（诊断轻批，T3 口径）
> 时间：2026-12-30
> 裁剪说明：纯调研/分析，零运行时与接口变更；四件套合并为本文件，后续若实施去重升级再补 DESIGN/CHECKLIST。

## 0. 结论摘要

1. **Spec Workflow 插件不自动驱动 Agent** —— 它提供“状态查询 + 门禁校验 + 证据记录 + 可选拦截”，Agent 必须在常驻指令里显式调用 `spec_status/spec_step/spec_gate/spec_audit`。
2. **Orca 协作三层**：Bot（持久身份/多入口） → Structured Agent Session（编排/派发） → Bot Dispatch（树状追踪/身份判定）。
3. **RPC 框架三机集群铁律**：每站 1 并发、跨站 ≤3、readonly 共享锁、实现独占 worktree、分波调度兜底 `needs=`。
4. **成本策略**：默认本地模型（OpenCode/llama.cpp）跑调研/设计/实现/门禁；仅“异构评审/疑难任务” escalation 到 CodeBuddy/Claude Code，设硬性额度上限（如每批次 ≤3 次）。
5. **证据统一**：Orca `agent.tool.after` + RPC `agent-out` 双轨回收，映射为 Spec evidence（`kind: cluster.task`）。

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
| **P4**           | 成本治理 + 多 Bot 协作         | 1. 部署 `cost_policy` 配置<br>2. 研究/设计/实现/评审 四个专用 Bot<br>3. 群聊 peer request + 审批 dock                                                           |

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

## 9. 待办与风险

| 项                      | 说明                                         |
| ----------------------- | -------------------------------------------- |
| `needs=` 依赖执行未实现 | RPC 侧 draft，Orca 侧需分波调度兜底          |
| 多 Bot 群聊协作未验证   | peer request、审批 dock 需实测               |
| CodeBuddy 额度硬限制    | 需在 `cost_policy` 中配置并监控              |
| macOS CI 仍待补         | GitHub runner 不可用，非测试失败             |
| 证据映射工具缺失        | RPC `agent-out` → Spec evidence 需开发转换器 |

---

**落档时间**：2026-12-30  
**分析基座**：DeepSeek-V4.1-Flash  
**依赖批次**：P-001（Spec Workflow 插件）、P-002（Rolldown OOM 分析）

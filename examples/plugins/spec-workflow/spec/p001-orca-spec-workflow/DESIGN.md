---
id: p001-orca-spec-workflow-DESIGN
type: design
version: 1.7
status: draft
date: 2026-12-09
depends: 'p001-orca-spec-workflow-RESEARCH v0.6, p001-orca-spec-workflow-REVIEW-R2, p001-orca-spec-workflow-H1-H2-REAL'
upstream: null
---

# P-001 设计文档：Orca × Spec Workflow 适配层

> **Feature**: Orca × Spec Workflow 适配层（`p001-orca-spec-workflow`）
> **创建日期**: 2026-12-09
> **状态**: 草稿（Step 3 完成，待 Step 4 独立 Review）
> **Spec 步骤**: Step 3-4
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v0.6

> **阅读契约**
>
> - 只看三节：§3（架构）、§8（不变式）、§11.2（决策清单）。
> - 术语：**Spec root** = `F:\Spec_Workflow` 或用户配置的仓库；**batch** = `spec/<id>/`；**gate** = Spec_Workflow Step 门禁；**worker** = Orca `trusted-worker` 进程；**MCP server** = `spec-runner` Python stdio 服务。
> - 真值源：Spec 文档 + JSONL + Spec_Workflow Python 工具。插件不复制规则，不另建流程数据库。

---

## 1. 设计目标

### 1.1 目标

把 Spec_Workflow 的 10 步流程、门禁、证据要求带进 Orca，同时**不改 Orca 核心**：

- 插件负责 UI、命令、状态栏、hooks；
- MCP server 负责把 Spec_Workflow 工具暴露给 Agent；
- Python 服务层复用 `spec_runner` / `dc_validator` / `repo_stats` / `console_gen`；
- 真机已确认 H-1（worker 可调 Python）与 H-2（MCP server 可注入并启动）。

### 1.2 范围与非目标

**P-001 做**：

- Orca 插件：`Spec Console` 面板、命令、状态栏、`agent.prompt.before` / `agent.tool.after`；
- MCP server：`spec_status` / `spec_step` / `spec_gate` / `spec_evidence` / `spec_audit` / `spec_record_evidence`；
- 单 batch 的状态发现、门禁执行、证据追加；
- 设置、缓存、错误处理、路径与命令安全；
- 在 Orca v1.4.299 上通过 `plugin validate` / `check` / `dev load`。

**P-001 不做**：

- 不实现 RPC `TaskContract` / `RunReport` / `Verdict`（P-002）；
- 不改 Orca 核心、orchestration、Agent 启动协议；
- 不把插件打包成技能，不依赖 bundled skill；
- 不重写 Spec_Workflow 的 10 步规则、RULE-1~6、ADD/E1-E5；
- 不编辑 Spec 文档正文（只追加 evidence）。

### 1.3 成功判据

1. `orca plugin validate` 与 `plugin check` 通过，`engines.orca >=1.4.276`。
2. `plugin dev load --approve` 后 `status="running"`，面板显示当前 batch/step/gate。
3. 命令与 MCP 工具返回同一个 `SpecStatus` / `GateResult` 结构。
4. `strictGate=true` 且 gate 已知失败时，`agent.prompt.before` 拒绝并给出原因；未知/超时/未配置时 fail-open 并告警。
5. `agent.tool.after` 追加 evidence，失败不阻塞 Agent。
6. 无 shell 字符串拼接、无路径穿越、无静默 pass。
7. Spec 文档/JSONL 仍是唯一真值源；插件存储只放 UI 缓存与 evidence fallback。
8. Bot/结构化会话（不触发 `agent.tool.after`）可通过 `spec_record_evidence` 显式追加 evidence，只追加且字段合法。

---

## 2. 设计依据

### 2.1 调研结论

| 依据       | 结论                                                                            | 对设计的影响                        |
| ---------- | ------------------------------------------------------------------------------- | ----------------------------------- |
| A-1/A-2    | Orca 插件支持 worker-panel、commands、panels、hooks、settings、storage、MCP     | 采用插件 + MCP，不碰核心            |
| A-4        | Spec_Workflow 已有 10 步、RULE-1~6、ADD/E1-E5、spec_runner 与四个 Python 校验器 | 全部复用，不重写规则                |
| A-6/F-R2-1 | `engines.orca` 必须 ≥ 所用字段 newest since；mcpServers ⇒ ≥1.4.276              | 清单固定 `>=1.4.276`                |
| H-1        | v1.4.299 真机 `trusted-worker` 可 `spawnSync('python')`                         | worker 可调 Python 服务             |
| H-2        | v1.4.299 真机 `contributes.mcpServers` 注入并启动，`env` 生效                   | MCP server 方案可行                 |
| B-4/C-5    | RPC 验收/裁决是 P-002；P-001 不改核心                                           | 只冻结接缝，不实现 contract/verdict |

### 2.2 相关 ADR

| ADR                                                               | 关系                                                             |
| ----------------------------------------------------------------- | ---------------------------------------------------------------- |
| `F:\Spec_Workflow\adr\ADR-0010-lazy-loading-architecture-gate.md` | 懒加载/架构门禁；P-001 不提前加载全部 batch，只加载 active batch |
| Orca 无对应 ADR                                                   | P-001 零核心改动，不需要 Orca ADR；若后续上游化另开 RFC          |

**ADR-0010 三问（新增面：插件 worker、MCP server、`spec_service.py`）**：

1. **放哪层**：Layer-1（外部适配工具/服务）；10 步规则、模板、门禁算法仍留在 Layer-0 的 Spec_Workflow。
2. **激活条件**：安装/加载插件且配置 `specRoot` 时激活；未安装或未配置时不启动 Python、不扫描 batch。
3. **未激活副作用 = 0**：插件是独立目录，不改 Orca 构建与运行；不加载即无进程、无扫描、无配置写入；Layer-1 单向依赖 Layer-0。

判定：三问通过，进入 P-001 实施；不满足则退回 terminal/CLI 通道。

### 2.3 职责边界

| 组件              | 负责                                                                | 不负责                                           |
| ----------------- | ------------------------------------------------------------------- | ------------------------------------------------ |
| Plugin worker     | 命令、面板数据、状态栏、hook 决策、设置、evidence 追加              | 不实现 Spec 规则、不解析业务 JSONL、不写文档正文 |
| Panel             | 只读展示 `SpecStatus` / `GateResult` / 最近 evidence                | 不提供文档编辑器、不直接跑 Python                |
| MCP server        | 把 `spec_service` 暴露为 MCP tools；stdio 生命周期                  | 不做 UI、不解析 Orca 内部状态                    |
| `spec_service.py` | 唯一业务层：发现 batch、调 Spec 工具、解析结果、追加 evidence、审计 | 不依赖 Orca、不依赖 Node                         |
| Spec_Workflow     | 流程规则、门禁算法、模板、JSONL                                     | 不感知 Orca                                      |

---

## 3. 架构设计

### 3.1 整体架构

```
┌──────────────────────────── Orca Renderer ────────────────────────────┐
│  Spec Console 面板（只读：batch / step / gate / evidence / warnings）  │
└───────────────────────────────┬───────────────────────────────────────┘
                                │ Orca IPC / Host API
┌───────────────────────────────▼───────────────────────────────────────┐
│  Orca Main / PluginService（v1.4.299，未修改）                         │
│  - fork plugin worker                                                  │
│  - 注入 contributes.mcpServers                                         │
└───────────────┬───────────────────────────────────┬───────────────────┘
                │ fork (Node)                       │ stdio (MCP)
┌───────────────▼──────────────────┐   ┌────────────▼───────────────────┐
│ Plugin worker (trusted-worker)   │   │ spec-runner MCP server (Python)│
│ - commands / statusBar / hooks   │   │ - spec_status / spec_step      │
│ - settings / storage             │   │ - spec_gate / spec_evidence    │
│ - panel data                     │   │ - spec_audit                   │
│                                  │   │ - spec_record_evidence         │
└───────────────┬──────────────────┘   └────────────┬───────────────────┘
                │ spawn(args[])                     │ import/subprocess
                └───────────────┬───────────────────┘
                                ▼
                 ┌──────────────────────────────────┐
                 │ spec_service.py（唯一业务实现）   │
                 │ - 状态发现 / 门禁 / 证据 / 审计   │
                 └───────────────┬──────────────────┘
                                 │ subprocess(args[], timeout)
                 ┌───────────────▼──────────────────┐
                 │ F:\Spec_Workflow（真值源）        │
                 │ SPEC_PROCESS.md / spec/<batch>/   │
                 │ tools/spec_runner / scripts/*.py  │
                 └──────────────────────────────────┘
```

### 3.2 模块划分与文件地图

| 模块          | 路径                                         | 作用                                                            |
| ------------- | -------------------------------------------- | --------------------------------------------------------------- |
| 清单          | `impl/plugin/orca-plugin.json`               | worker、panel、commands、statusBar、hooks、mcpServers、settings |
| Worker        | `impl/plugin/worker/main.mjs`                | 命令、hooks、状态栏、面板数据、设置                             |
| Panel         | `impl/plugin/src/panel.tsx`                  | Spec Console 只读面板                                           |
| Worker client | `impl/plugin/worker/spec-service-client.mjs` | `spawn` Python、超时/错误映射                                   |
| MCP server    | `impl/mcp/spec_workflow_mcp/mcp_server.py`   | 官方 MCP SDK stdio server                                       |
| Service       | `impl/mcp/spec_workflow_mcp/spec_service.py` | 唯一业务层（状态/门禁/证据/审计）                               |
| Tools         | `impl/mcp/spec_workflow_mcp/tools.py`        | 工具 schema 与 handler                                          |
| Schemas       | `impl/schemas/*.schema.json`                 | `SpecStatus` / `GateResult` / `EvidenceRecord`                  |
| Tests         | `impl/mcp/tests/`                            | Python 单测 + MCP 协议测试 + Node worker 测试                   |
| Docs          | `impl/docs/USAGE.md`                         | 安装、配置、命令、排障                                          |
| PoC           | `poc/`                                       | 已完成离线/真机证据，不删                                       |

> 选择 `impl/` 而不是改 `src/`：P-001 是外部适配层；Orca 核心零改动。后续上游化时整体抽成独立仓库/插件。

### 3.3 数据流

| 流            | 触发                         | 步骤                                                           | 输出             |
| ------------- | ---------------------------- | -------------------------------------------------------------- | ---------------- |
| A 加载/刷新   | 插件启动、面板打开、手动刷新 | 读设置 → 校验 root → 发现 batch → `spec_service status` → 缓存 | `SpecStatus`     |
| B 门禁        | 命令/MCP                     | 置 `running` → `spec_service gate` → 解析 → 缓存               | `GateResult`     |
| C 证据        | `agent.tool.after`           | 提取 → 脱敏 → 追加 JSONL → 失败 fallback                       | `EvidenceRecord` |
| D MCP         | Agent 调 tool                | schema 校验 → `spec_service` → 结构化输出                      | JSON text        |
| E prompt gate | `agent.prompt.before`        | 读缓存 → 严格+已知失败才 deny                                  | allow / `{deny}` |

### 3.4 控制流

| 状态           | 进入条件                       | 面板            | 允许操作      |
| -------------- | ------------------------------ | --------------- | ------------- |
| `unconfigured` | root 缺失/无 `SPEC_PROCESS.md` | 设置入口        | 配置、刷新    |
| `ready`        | 已发现 batch，gate 未知/待跑   | batch/step      | 跑 gate、刷新 |
| `running`      | gate/审计进行中                | 转圈            | 禁止重复触发  |
| `gate_failed`  | 最近 gate 失败                 | 红色 + findings | 修复后重跑    |
| `blocked`      | 门禁要求未满足                 | 黄色 + 原因     | 按提示补文档  |
| `error`        | Python/JSON/超时/路径错误      | 错误码 + 建议   | 修复/重试     |

`agent.prompt.before` 规则：

1. 读缓存（gate 读数 ≤30s 视为新鲜，双层缓存定义见 §4.3）；
2. `strictGate=true` 且 `gate.status=failed` 且新鲜 → `{ deny: "Spec gate failed: ..." }`；
3. `unconfigured` / `unknown` / `stale` / 超时 → allow + warning；
4. `strictGate=false` → 只 warning；
5. hook 内最多 1.5s 轻量检查，超时即 allow。

---

## 4. 接口定义

### 4.1 Orca 插件接口

| 类型      | ID/事件               | 行为                                                                          |
| --------- | --------------------- | ----------------------------------------------------------------------------- |
| Command   | `spec.refresh`        | 重新发现 batch、刷新状态                                                      |
| Command   | `spec.runGate`        | 跑当前 step gate                                                              |
| Command   | `spec.showStatus`     | 输出 `SpecStatus` 摘要                                                        |
| StatusBar | `spec-step`           | 文本：`Spec: P-001 / Step 3 / gate pending`                                   |
| Hook      | `agent.prompt.before` | 按 §3.4 规则 allow/deny                                                       |
| Hook      | `agent.tool.after`    | 追加 evidence，不阻塞                                                         |
| Panel     | `console`             | 只读渲染                                                                      |
| Settings  | `specRoot`            | Spec_Workflow 根路径（工具根）                                                |
| Settings  | `batchesDir`          | 批次根目录；空 = `<specRoot>/spec`，可指向外部项目（自管理时 = 本仓 `spec/`） |
| Settings  | `pythonPath`          | 解释器；默认 `python`                                                         |
| Settings  | `activeBatch`         | 可选；为空则自动发现                                                          |
| Settings  | `strictGate`          | 默认 `false`                                                                  |
| Settings  | `gateTimeoutMs`       | 默认 `120000`                                                                 |

> Hook `agent.prompt.before` 在清单声明 `onError:"pass"`（fail-open 由清单层保证；deny 只来自 hook 返回 `{deny}`）；`agent.tool.after` 仅观察，不受 `onError` 影响。
> 生产 capabilities 最小集：`settings:own`、`storage:own`（hooks 无需能力，plugin-host-api.md L408）；不申请 `agent:read` / `agent:launch` / `workspace:write`。
> Orca Host API 无 `panels.open`，命令不能打开插件面板；面板由用户从 Plugins/面板 UI 打开，命令只提供 `spec.showStatus`（Step 5 回写）。
> Worker API 精确签名（`orca.commands.register` / `orca.panels.handle` / `orca.statusBar.update`）在 Step 5/9 以目标 build 的类型定义为准。

### 4.2 MCP 工具接口

| 工具                   | 输入                                                       | 输出                                                 | 错误                                          |
| ---------------------- | ---------------------------------------------------------- | ---------------------------------------------------- | --------------------------------------------- |
| `spec_status`          | `batch?`                                                   | `SpecStatus`                                         | `SPEC_ROOT_MISSING` / `BATCH_NOT_FOUND`       |
| `spec_step`            | `batch?`                                                   | `{step, stepName, requiredDocs[]}`                   | 同上                                          |
| `spec_gate`            | `batch?`, `gate`                                           | `GateResult`                                         | `GATE_TIMEOUT` / `GATE_UNKNOWN`               |
| `spec_evidence`        | `batch?`, `limit?`                                         | `EvidenceRecord[]`                                   | `EVIDENCE_READ_FAILED`                        |
| `spec_audit`           | `batch?`, `phase?`                                         | `{ok, findings[]}`                                   | `AUDIT_FAILED`                                |
| `spec_record_evidence` | `summary`, `batch?`, `kind?`, `tool?`, `status?`, `files?` | `{ok, id, path, batch, step, evidenceCount, record}` | `MCP_INVALID_INPUT` / `EVIDENCE_WRITE_FAILED` |

- 输入 JSON Schema 校验；未知字段拒绝。
- 输出统一 `content: [{type:"text", text: JSON.stringify(...)}]`。
- 业务失败 → `isError: true` + 错误码，不抛裸异常；worker 级错误码（`PYTHON_MISSING` / `SPEC_ROOT_MISSING` 等）原样透传。
- `GATE_PARSE_ERROR` 仅产生于 worker 客户端（Python stdout 非 JSON）；MCP 工具侧不抛该码（DEV-10）。
- 不提供“写文档/改规则/执行任意脚本”的工具。
- `spec_record_evidence` 只追加 evidence：`summary` 必填；`kind` ∈ `agent.step|agent.note|gate|audit|tool.after`；`status` ∈ `ok|failed|skipped`；`files` 为字符串数组；`batch`/`step` 由服务层按当前批次与文档头推导，不由调用方伪造。

### 4.3 设置与存储

- 设置存 Orca plugin settings；只存 UI/运行配置，不存流程状态。
- 缓存：内存双层——面板/命令路径 5s TTL 刷新；hook deny 判定接受 ≤30s 的 gate 读数以避免 spawn（>30s 视为 stale → allow + 告警）；不落盘。
- Evidence 主路径：`<specRoot>/<batch>/evidence/agent-tool.jsonl`；fallback：`<pluginStorage>/evidence/<batch>.jsonl`。
- 卸载插件不删除 Spec root；删除插件存储不影响真值源。

**配置传播**：`spec_service.py` 统一解析 Spec root，优先级：显式 `--root` 参数 > `SPEC_ROOT` 环境变量（清单静态注入，默认本机 Spec root）> 报 `SPEC_ROOT_MISSING`。批次根 `batchesDir`：显式 `--batches-dir` > `SPEC_BATCHES_DIR` env > `<specRoot>/spec`；批次路径包含检查以 `batchesDir` 为归属根（I-4）。worker 每次 spawn 显式传 `settings.specRoot` / `settings.batchesDir`；六个 MCP 工具输入均可带可选 `root` / `batches_dir`（覆盖默认，校验同 I-4）。清单 `env` 是静态值，不承载用户设置；设置变更只影响 worker 侧显式传参。worker 在激活与 `spec.configure` 时把 `specRoot`/`batchesDir`/`activeBatch`/`strictGate` 写入便携 config（`%APPDATA%/orca-spec-workflow/config.json` 或 `XDG_CONFIG_HOME`，`SPEC_WORKFLOW_CONFIG` 可覆盖）；`SpecStatus.strict` 读取其中的 `strictGate`，未配置默认 `false`。

---

## 5. 替代方案

### 5.1 方案 A：插件 + MCP（选择）

- 插件负责 UI/门禁；MCP 负责 Agent 工具；复用 Spec_Workflow。
- 成本中，收益高；Orca 核心零改动；H-1/H-2 已确认。

### 5.2 方案 B：插件-only（否决）

- Agent 不能直接调用 gate/audit；只能靠 UI 或 terminal。
- 不满足“Agent 可自查”的目标。

### 5.3 方案 C：核心集成（否决）

- 改 `src/main` / `src/renderer`，需要 RFC、上游维护、版本耦合。
- P-001 不需要；P-002 若上游化再议。

### 5.4 方案 D：纯 CLI 包装（否决）

- 无面板/状态栏/prompt gate；体验与门禁强度不足。

### 5.5 方案 E：Node MCP 或 stdlib MCP（否决）

- Node MCP 仍需包 Python，多一层；stdlib JSON-RPC 属手写协议，违反“不重复造轮子”。生产用官方 Python `mcp` SDK。

---

## 6. 数据结构

### 6.1 SpecStatus

```json
{
  "schemaVersion": 1,
  "root": "F:\\Spec_Workflow",
  "batch": "P-001",
  "step": 3,
  "stepName": "DESIGN",
  "gate": { "name": "step2", "status": "passed", "at": "2026-12-09T..." },
  "strict": true,
  "evidenceCount": 12,
  "warnings": [],
  "updatedAt": "2026-12-09T..."
}
```

- `strict`：反映便携 config 的 `strictGate`（worker 写入），未配置/为 false 时为 `false`；不是 MCP 侧独立设置。

### 6.2 GateResult

```json
{
  "schemaVersion": 1,
  "batch": "P-001",
  "gate": "step2",
  "ok": true,
  "exitCode": 0,
  "findings": [],
  "evidenceRefs": [],
  "durationMs": 842,
  "stdoutTail": "...",
  "stderrTail": "..."
}
```

### 6.3 EvidenceRecord

```json
{
  "schemaVersion": 1,
  "id": "ev-...",
  "ts": "2026-12-09T...",
  "batch": "P-001",
  "step": 3,
  "kind": "tool.after",
  "tool": "read_file",
  "status": "ok",
  "summary": "read DESIGN.md",
  "files": ["spec/p001-orca-spec-workflow/DESIGN.md"],
  "redactions": []
}
```

### 6.4 版本与兼容

- `schemaVersion=1`；新增字段保持可选，不删除/不改语义。
- P-002 RPC 字段只新增，不复用 P-001 字段名表达不同含义。
- 未知 `schemaVersion` → 拒绝并报错，不猜测。

---

## 7. 错误处理

| 错误码                   | 触发                             | 行为                            | 用户可见                             |
| ------------------------ | -------------------------------- | ------------------------------- | ------------------------------------ |
| `SPEC_ROOT_MISSING`      | root 不存在/无 `SPEC_PROCESS.md` | `unconfigured`                  | 设置入口 + 说明                      |
| `PYTHON_MISSING`         | 找不到解释器                     | `error`                         | 提示配置 `pythonPath`                |
| `PYTHON_PACKAGE_MISSING` | 解释器缺 `spec_workflow_mcp`     | `error`                         | 提示一次性 `pip install -e impl/mcp` |
| `PYTHON_EXIT_NONZERO`    | Python 服务非 0 且无结构化错误   | `error`，`ok=false`             | stderr 尾部 + exitCode               |
| `GATE_RUNNER_MISSING`    | `spec_runner.py` 不存在          | 门禁结果仍返回 + warning        | runner 路径提示                      |
| `BATCH_AMBIGUOUS`        | `P-001` 匹配多个目录             | `unconfigured`                  | 要求设置 `activeBatch`               |
| `GATE_TIMEOUT`           | 超过 `gateTimeoutMs`             | `error`，`ok=false`             | 超时 gate 名 + 建议                  |
| `GATE_PARSE_ERROR`       | JSON 不合法/缺字段               | `error`，`ok=false`             | 行号/字段                            |
| `GATE_EXIT_NONZERO`      | 进程非 0 且可解析                | `gate_failed`，`ok=false`       | findings + exitCode                  |
| `EVIDENCE_WRITE_FAILED`  | 权限/磁盘/锁                     | fallback + warning              | 非阻塞提示                           |
| `EVIDENCE_READ_FAILED`   | evidence JSONL OSError           | 返回错误码，不伪造              | 非阻塞提示                           |
| `GATE_UNKNOWN`           | gate 名不在白名单                | `isError`，不执行               | 白名单提示                           |
| `GATE_RECORD_FAILED`     | gate-record 入流失败             | 门禁结果仍返回 + warning        | 非阻塞提示                           |
| `PYTHON_TIMEOUT`         | worker spawn 超过预算            | 终止子进程并报码                | 超时提示                             |
| `AUDIT_FAILED`           | audit 工具/脚本失败              | `isError: true`，不伪造审计结果 | 错误码 + 建议                        |
| `HOOK_TIMEOUT`           | prompt hook 超过 1.5s            | allow + warning                 | 状态栏警告                           |
| `MCP_INVALID_INPUT`      | schema 不通过                    | `isError`                       | 字段级错误                           |
| `MCP_OUTPUT_TOO_LARGE`   | 超过上限                         | 截断 + `truncated=true`         | 提示查看 artifacts                   |
| `BATCH_NOT_FOUND`        | 无 batch                         | `unconfigured`                  | 选择/初始化入口                      |

原则：**可解析的业务失败 > 静默成功**；任何异常都有错误码，不允许空 catch。`GATE_EXIT_NONZERO` 属业务结果（`ok=false` + findings），不是协议错误。坏行不抛码：跳过并在 `SpecStatus.warnings` 报数（`evidence_bad_lines=N`），不伪造（DEV-9）。**空 catch 豁免（声明）**：① 客户端解析 stderr 失败时保留原始 tail（不丢信息）；② 面板未打开时 `panels.post` 跳过（补日志）；③ evidence fallback 存储失败（补日志，不阻塞 Agent）。

---

## 8. 不变式

| 编号 | 不变式                                                                                                                             |
| ---- | ---------------------------------------------------------------------------------------------------------------------------------- |
| I-1  | Spec 文档/JSONL 是唯一真值源；插件不得复制规则或另建流程数据库                                                                     |
| I-2  | 不修改 Orca 核心；只通过插件清单/Host API/MCP 接入                                                                                 |
| I-3  | 所有子进程使用 `spawn`/`spawnSync` + 参数数组；禁止 shell 字符串拼接                                                               |
| I-4  | 所有路径先 `realpath` 再做归属根（batchesDir / specRoot）包含检查；拒绝 `..` 与逃逸 symlink                                        |
| I-5  | 只允许调 `spec_service.py` 的固定子命令；MCP 不暴露任意脚本执行；gate/phase 名经内置白名单映射为固定命令表，不把外部输入拼进命令行 |
| I-6  | 门禁失败/超时/解析失败/进程非 0 一律不得返回 `ok=true`                                                                             |
| I-7  | hook 只在“严格 + 已知失败 + 新鲜”时 deny；清单 `onError:"pass"` 保证超时/抛错 fail-open；其余路径 allow 并告警                     |
| I-8  | evidence 只追加，不修改文档；写失败 fallback，不阻塞 Agent                                                                         |
| I-9  | `engines.orca >=1.4.276`；`pluginApi=1`                                                                                            |
| I-10 | 插件卸载后 Spec root 与文档保持不变；删除插件存储不影响真值源                                                                      |
| I-11 | 输出有上限（单条 64KB、stdout/stderr tail 8KB），防止面板/日志爆量                                                                 |
| I-12 | 跨平台：Python 发现链统一为 `pythonPath` 设置 → `python` → `python3` → Windows 追加 `py -3`；路径用 `path.join`/`pathlib`          |

---

## 9. 幻觉抑制审查（Step 4 Review）

> 本节由设计者先填自查，Step 4 独立 Review 复核；不得把自查当作最终结论。

### 9.1 设计基于已验证的调研结论

- [x] 所有设计决策可追溯到 RESEARCH.md —— §2.1 与下表逐项核对（A-1/A-2/A-4/A-6、B-1/B-4、C-3/C-5、H-1/H-2 真机）；唯一无锚点新增面 `py -3` 已并入 I-12 发现链，Step 5 实测
- [x] 无未经验证的假设 —— 未决项 U-1~U-10 全部登记，不作为既定事实使用
- [x] 无论证驱动的归因扭曲 —— 引用 H-1/H-2/A-6 时完整引用其代价（旧发布包不可用、需升级或降级 terminal），未裁剪不利面

| 设计要素                 | 依据                               |
| ------------------------ | ---------------------------------- |
| 插件 + MCP               | A-1/A-2/A-6；H-1/H-2 真机          |
| 复用 Spec_Workflow 工具  | A-4；不重写 `spec_runner` / 校验器 |
| 不改 Orca 核心           | B-1/C-5；`git diff src/` 应为零    |
| `engines.orca >=1.4.276` | A-6/F-R2-1；`plugin validate` 通过 |
| RPC 后置                 | B-4；P-002 接缝                    |
| evidence 只追加          | C-3；真值源边界                    |

### 9.2 替代方案审查

- [x] 至少列 2 个替代方案 —— §5 共列 4 个被拒方案（B/C/D/E）
- [x] 每个替代方案有明确的否决理由 —— 见 §5 与 §11.2 代价列

### 9.3 职责边界审查

- [x] 职责边界清晰 —— §2.3 职责表：worker 不实现 Spec 规则；MCP 不碰 UI；`spec_service` 不依赖 Orca
- [x] 不越界 —— P-002 RPC contract/verdict 不在本批（D-13/U-8）；面板只读（D-10）；evidence 只追加（D-8）

**自查状态**：单视角完成。
**独立复审（Step 4）**：已完成，见 [REVIEW-D1.md](./REVIEW-D1.md)（GLM-5.3-Flash 异构第二会话）：P1=0、P2=5、P3=5；P2 项已全部回写至 v1.3。

---

## 10. 对实施的输入

### 10.1 关键工程约束

1. `engines.orca >=1.4.276`，`pluginApi=1`；清单贡献点与 PoC 一致；hook `onError="pass"`；capabilities 最小集 `settings:own` / `storage:own`（hooks 无需能力）。
2. Python 发现链（唯一口径）：`pythonPath` 设置 → `python` → `python3` → Windows 追加 `py -3`；找不到即 `PYTHON_MISSING`。
3. MCP server 只走 stdio；不监听网络；不依赖 Orca 私有 RPC。
4. 所有子进程 `spawn(args[])`；禁止 `shell:true`。
5. 路径 realpath + 归属根（batchesDir / specRoot）包含；batch/gate/phase 名白名单；gate 命令由 `spec_service` 内置映射表装配（批次四文档为 files 参数），禁止拼接 `--cmd`。
6. 输出上限：stdout/stderr tail 8KB；evidence 单条 64KB；面板 50 条。
7. 跨平台：发现链同第 2 条（Windows 追加 `py -3` 兜底；Linux/macOS `python3` 优先）。
8. P-001 不支持 remote host / mobile；MCP 只在本机。

### 10.2 风险与缓解

| 风险                       | 影响             | 缓解                                                         |
| -------------------------- | ---------------- | ------------------------------------------------------------ |
| Spec_Workflow CLI 参数变化 | 门禁调用失败     | 适配层集中 `spec_service`；Step 5 锁定 README 参数；契约测试 |
| Python 不在 Orca PATH      | H-1/H-2 失败     | `pythonPath` 设置；错误码提示；真机已验证默认 `python` 可用  |
| hook 阻塞 Agent            | 体验差/卡住      | 双层缓存（5s TTL / 30s 新鲜）+ 1.5s 超时 + fail-open         |
| evidence 写失败            | 证据缺失         | fallback 插件存储 + warning；不阻塞                          |
| 面板/StatusBar API 漂移    | UI 不更新        | Step 9 以目标 build 类型为准；PoC 已验证 panel check         |
| MCP SDK 版本不兼容         | server 启动失败  | pin 版本 + 最小冒烟；Step 5 验证                             |
| 目标发布包 <1.4.276        | hooks/MCP 不可用 | 升级或降级 terminal 通道                                     |

---

## 11. 未决项登记（四元块）与决策矩阵

### 11.1 未决项（四元块：判据 / 触发条件 / 当前倾向 / 证据等级）

| ID   | 未决项                                         | 判据（已解决）                                                                         | 触发条件（重审）             | 当前倾向                                                                   | 证据等级                    |
| ---- | ---------------------------------------------- | -------------------------------------------------------------------------------------- | ---------------------------- | -------------------------------------------------------------------------- | --------------------------- |
| U-1  | Python `mcp` SDK 版本/API                      | Step 5 已锁定 `mcp==2.3.0` 并通过 stdio 冒烟（`initialize`/`tools/list`/`call_tool`）  | SDK 主版本变化，或冒烟失败   | 官方 Python SDK 2.x `MCPServer`（`FastMCP` 已更名）                        | E2（Step 5 冒烟）           |
| U-2  | `spec_runner.py` 参数/JSON                     | 按 `tools/spec_runner/README.md` 的参数与 JSONL 字段做契约重放，全部通过               | README 或 JSONL schema 变更  | 按 README 锁定；使用 `gate-record` 入流                                    | 待核（Step 5/9）            |
| U-3  | `orca.panels.handle` / `statusBar.update` 签名 | 目标 build 类型定义存在，且 `plugin check` 渲染通过                                    | Orca 升级到新的插件 API      | 以目标 build 类型为准                                                      | 待核（Step 9）              |
| U-4  | `agent.tool.after` 字段                        | 真机 hook 捕获到 tool/status/files 字段，并成功追加一条 evidence                       | Orca hook 字段变更           | 文档已确认 `{agent,workspaceId,terminalId?,tool,input,callId?,output?}`    | E3（文档），Step 9 真机复核 |
| U-5  | Windows evidence 并发/锁                       | 并发追加测试零丢失；失败路径走 fallback 并经日志确认                                   | 出现 `EVIDENCE_WRITE_FAILED` | `filelock==3.24.3` 追加写 + 失败 fallback                                  | E2（Windows 冒烟）          |
| U-6  | 面板组件 API                                   | `plugin check` 0 issues，真机截图可读                                                  | 渲染失败或组件 API 变更      | 复用 `hello-worker-panel` 模式                                             | 待核（Step 9）              |
| U-7  | remote host / WSL                              | P-001 文档与错误码明确声明不支持，且无默认启动路径                                     | 出现 remote host 需求        | 不支持，P-002 另议                                                         | E4（范围判断）              |
| U-8  | RPC contract/verdict 接缝                      | P-002 立项时冻结的工具名/字段可直接复用，无需改 P-001 schema                           | P-002 启动                   | 本批只冻结接缝                                                             | E4（设计判断）              |
| U-9  | mcpServers args 打包/安装后的路径解析          | 安装形态下 `mcp list` / `initialize` 通过且 args 可解析                                | 引入打包发布或安装形态变化   | 用 `python -m spec_workflow_mcp`，由 `prepare-manifest.mjs` 写 Python 路径 | 待核（Step 9）              |
| U-10 | Python `mcp` SDK 依赖部署                      | 文档明确一次性 `pip install -e impl/mcp` 步骤并验证；缺包时报 `PYTHON_PACKAGE_MISSING` | 部署环境变化                 | 一次性安装 + 启动依赖校验                                                  | 待核（Step 9）              |

### 11.2 决策清单（Type-2，可逆，不启动 Type-1 矩阵）

> P-001 全部为增量改动，删除 `impl/` 即可回退，故均为 Type-2；每项仍记录被拒方案、理由与代价。

| ID   | 决策                                                      | 被拒方案                  | 理由                                              | 代价                                          |
| ---- | --------------------------------------------------------- | ------------------------- | ------------------------------------------------- | --------------------------------------------- |
| D-1  | 插件 + MCP                                                | 插件-only / 核心 / 纯 CLI | Agent 可调工具、无核心改动、保留 UI               | 需维护 worker 与 Python 两层，及 MCP 生命周期 |
| D-2  | `impl/` 独立目录                                          | 直接改 `src/`             | 零核心改动，易抽出独立仓库                        | 需自行处理打包与发布，不随 Orca 构建          |
| D-3  | Python MCP + 官方 SDK                                     | stdlib / Node MCP         | 不手写协议；不重复包一层                          | 引入 Python 依赖与版本 pin                    |
| D-4  | 单一 `spec_service.py`                                    | worker/MCP 各写           | 避免双实现漂移                                    | worker 每次多一次 Python 进程调用延迟         |
| D-5  | 复用 Spec_Workflow 工具                                   | 重写门禁/统计             | 规则复杂、已有测试                                | 受 Spec_Workflow CLI 兼容性约束               |
| D-6  | Spec 文档为真值源                                         | 插件 DB 主状态            | 避免双真值源                                      | 首启需解析文档，不能只查本地库                |
| D-7  | hook fail-open，strict 才 deny                            | 默认 fail-closed          | 避免锁死全体 Agent                                | 非严格模式拦不住跳过流程                      |
| D-8  | evidence 追加 batch `evidence/`，失败 fallback            | 写 `PROGRESS.md`          | 不污染真值源                                      | evidence 与 PROGRESS 不同源，需索引           |
| D-9  | `activeBatch` + batch 文档 mtime 发现                     | 只靠 UI 选择              | 首启可用；`PROGRESS.md` 是仓库级，不能按 batch 读 | 自动发现可能选错 batch，需设置覆盖            |
| D-10 | 面板只读                                                  | 面板编辑文档              | 避免双写                                          | 不能面板内编辑，需跳转或命令                  |
| D-11 | 双层缓存：面板/命令 5s TTL；hook deny 接受 ≤30s gate 读数 | 每次 hook 跑 Python       | 控制 hook 延迟                                    | deny 可能基于 ≤30s 前的读数                   |
| D-12 | `engines.orca >=1.4.276`                                  | 兼容旧包                  | hooks/MCP 需要新版本                              | 放弃 <1.4.276 旧包                            |
| D-13 | RPC 留 P-002                                              | P-001 一起做              | 避免与 orchestration 抢职责                       | P-001 期间无 Agent 验收契约                   |

---

## 12. 修订记录

| 版本 | 日期       | 变更                                                                                                                                                                                                                                                |
| ---- | ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1.0  | 2026-12-09 | 初稿：插件 + MCP、单一 Python 服务层、hooks fail-open、evidence、RPC 接缝                                                                                                                                                                           |
| 1.1  | 2026-12-09 | 按 `DESIGN_TEMPLATE.md` 对齐 11 节结构；补设计依据、接口、替代方案、风险、未决项与决策矩阵                                                                                                                                                          |
| 1.2  | 2026-12-09 | 补模板头部元信息；补 ADR-0010 三问；§11.1 改为四元块；§11.2 补代价列并标注 Type-2                                                                                                                                                                   |
| 1.3  | 2026-12-09 | Step 4 独立复审回写（[REVIEW-D1.md](./REVIEW-D1.md) F-D1-1~F-D1-10）：§7 补错误码与业务结果注记；hook onError=pass 与 capabilities 最小集；配置传播与双层缓存；§9 模板勾选形态；Python 发现链统一；新增 U-9/U-10；D-11 措辞修正                     |
| 1.4  | 2026-12-09 | Step 5 实施回写（[IMPLEMENTATION.md](./IMPLEMENTATION.md) §9.3）：`spec.openConsole` → `spec.showStatus`（无 panels.open）；包布局收敛到 `spec_workflow_mcp/`；D-9 改为 batch 文档 mtime；§7 补 4 个实施错误码；U-1/U-4/U-5/U-9/U-10 状态更新       |
| 1.5  | 2026-12-09 | Step 6 实施复审回写（[REVIEW-I1.md](./REVIEW-I1.md) F-I1-1/9/10）：新增 `batchesDir` 双根设置与归属根包含语义（§4.1/§4.3/I-4/§10.1）；worker client 路径修正（§3.2）；capabilities 去掉 `agent:read`                                                |
| 1.6  | 2026-12-09 | RULE-5 复审回写（[REVIEW-A1.md](./REVIEW-A1.md) F-R5-3/6/8）：§7 补 GATE_UNKNOWN/GATE_RECORD_FAILED/PYTHON_TIMEOUT；EVIDENCE_READ_FAILED 改 OSError 语义 + 坏行报数（DEV-9）；空 catch 豁免声明；§4.2 GATE_PARSE_ERROR 归属 worker 客户端（DEV-10） |
| 1.7  | 2026-12-31 | P1 缺口回写（P-003 §14.3/§14.4）：新增 `spec_record_evidence` 显式证据写入工具（只追加，字段白名单）；`SpecStatus.strict` 改读便携 config `strictGate`；§1.2/§1.3/§3.1/§4.2/§4.3/§6.1 同步                                                          |

---

**Review 签字**: _________ 日期: _________

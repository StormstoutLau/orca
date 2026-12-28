---
id: p001-orca-spec-workflow-RESEARCH
type: design
version: 0.6
status: verified
date: 2026-12-08
depends: [SPEC-PROCESS v1.7.8, ORCA v1.4.214, ORCA-Code-Wiki-18]
upstream: null
---

# P-001 调研：Orca 吸收 Spec Workflow（插件 + MCP + 技能）

> **Spec 步骤**：Step 1-2（调研与 Review）
> **批次判档**：T1 完整管线（引入新门禁、集成契约与 UI 真值边界）
> **本文件状态**：verified；Step 2 已关闭（R2 异构复核 + F-R2-1 回写），允许进入 Step 3
> **范围**：只覆盖 Spec_Workflow → Orca；RPC 验收协议属于 P-002，不在本批实施

---

## 0. 批前定义

| 项 | 内容 |
| --- | --- |
| Feature ID | `p001-orca-spec-workflow` |
| 目标 | 让 Spec_Workflow 的 10 步流程、门禁、证据分级与 CONSOLE 在 Orca 内可用 |
| 形态 | 外部 Orca 插件 + MCP server；技能为可选分发层 |
| 非目标 | 不改 Orca 核心；不重写 Spec_Workflow Python 工具；不做 RPC TaskContract/Verdict（P-002）；不做云同步 |
| 真值源 | Spec 文档（RESEARCH/DESIGN/IMPLEMENTATION/CHECKLIST）+ spec_runner JSONL + Python 校验器输出 |
| 插件状态 | 只存 UI 偏好与最近一次门禁读数；不复制文档/JSONL |
| 验收终点 | 一个真实 P 批次从 Step 1 到 Step 10 在 Orca 内跑通；插件可加载、gate 可拒绝、证据可追溯 |

---

## 1. 问题与范围

Orca 已有强大的 Agent 宿主、工作区、编排与插件生态，但没有“规格驱动开发”的一等能力：

- 没有四文档管道与偶数步 Review 门禁；
- 没有 E1-E5 证据分级与 ADD 取证矩阵；
- 没有 CONSOLE/PROGRESS 的只读派生视图；
- Agent 可以跳过调研/设计直接写代码，Orca 不会阻止。

Spec_Workflow 已有成熟的方法论与工具，但缺少：

- 工作区隔离与并行 Agent；
- 事件驱动的门禁（目前主要是 pre-commit/手动）；
- 可视化的步骤/证据面板；
- 移动端/Slack 通知与远程执行。

本批只解决“把 Spec_Workflow 装进 Orca 的 UI/事件面”，不改变 Spec_Workflow 的 Layer-0 定位。

---

## 2. 方法与降级链

### 2.1 取证方式

1. 直读本仓 Orca 源码/文档（T1）；
2. 直读 `F:\Spec_Workflow` 规范/脚本/模板（T1）；
3. 外部社区案例：官方文档/仓库 README（T2；采用前必须补源码级 T1 锚点）；
4. 代码检索：`Grep` / `Read` / `Glob`（T1）。

### 2.2 降级链（已发生）

| 目标通道 | 实际结果 | 降级动作 |
| --- | --- | --- |
| `raw.githubusercontent.com` 读取 README | 返回空内容 | 改用 GitHub API readme（OpenSpec 成功）与官方文档站（Spec Kit/BMAD） |
| GitHub HTML 页面 | 本地 crawler 返回空 | 改用 GitHub API / 官方文档站 |
| Spec Kit 源码 clone | 连接超时（exit 128），未完成 | 本文件只把 Spec Kit 标为 T2；Step 5 若采用，再补源码锚点 |

> 结论：本文件的 Orca/Spec_Workflow 事实为 T1；外部框架为 T2，不得把 T2 当作实现依据。

---

## 3. Orca 现状（T1）

### 3.1 插件脚手架与验证链

| 事实 | 锚点 |
| --- | --- |
| `orca plugin create` 支持 `worker-panel`、`hook`、`components`、`panel`、`editor` 等模板 | `src/cli/specs/plugin.ts` L14-L36 |
| `worker-panel` = components 面板 + 独立 TypeScript worker + 面板/worker 测试 | `src/cli/specs/plugin.ts` L24 |
| `hook` = 只跑 worker 的 `terminal.send` 守卫，失败关闭（onError: deny） | `src/cli/specs/plugin.ts` L25 |
| `orca plugin test` 跑插件自身测试（非沙箱） | `src/cli/specs/plugin.ts` L53-L65 |
| `orca plugin check` 校验并渲染 components 面板 | `src/cli/specs/plugin.ts` L68-L80 |
| `orca plugin validate` 离线严格校验 | `src/cli/specs/plugin.ts` L83-L93 |
| `orca plugin release-entry` 生成目录发布条目 | `src/cli/specs/plugin.ts` L109-L120 |

### 3.2 插件运行时与 Host API

| 能力 | 锚点 | 对 P-001 的用途 |
| --- | --- | --- |
| `execution: trusted-worker` | `docs/reference/plugin-manifest.md` L16 | 运行 Python/MCP 编排逻辑 |
| `main` 在独立 Node 进程运行 | `docs/reference/plugin-manifest.md` L31 | worker 宿主 |
| `contributes.mcpServers` | `docs/reference/plugin-manifest.md` L49 | 把 Spec 工具暴露给 Agent |
| `contributes.skills` 必须为空 | `docs/reference/plugin-manifest.md` L51 | 插件不能直接分发技能 |
| `events.subscribe` | `docs/reference/plugin-host-api.md` L33/L194-L200 | 监听 workspace/agent 变化 |
| `statusBar.update` | `docs/reference/plugin-host-api.md` L33/L202 | 显示当前 Step/Gate |
| `agent.launch` | `docs/reference/plugin-host-api.md` L42/L274 | 启动审查/实现 Agent |
| `workspace.create` | `docs/reference/plugin-host-api.md` L49/L330 | 每个 P 批次独立工作区 |
| `automation.create` | `docs/reference/plugin-host-api.md` L52/L354 | 定时审计 |
| Hooks：`agent.launch.before`、`agent.tool.before/after`、`agent.prompt.before`、`workspace.create.before/after`、`editor.save.before` | `docs/reference/plugin-manifest.md` L97-L101；`plugin-host-api.md` L406-L420；`src/shared/plugins/contributions/plugin-hook-contribution.ts` L11-L29 | 门禁与取证 |

> **CONFLICT-1（版本口径，已仲裁）**：本仓 `package.json` 为 `1.4.214`，而 `contributes.mcpServers` 的 `x-orca-since` 为 `1.4.276`、hooks/statusBar 为 `1.4.248`（`plugin-mcp-server-contribution.ts` L12；`plugin-schema-field-docs.ts` L21；`plugin-status-bar-item-contribution.ts` L10）。源码门禁机制已解决该口径：
> 1. `validatePluginEngineFloor` 要求 `engines.orca` ≥ manifest 实际使用字段的 newest since；使用 `mcpServers` ⇒ **≥1.4.276**（`src/shared/plugins/manifest/plugin-engine-floor.ts` L94-L111）。
> 2. `pluginHostVersion(appVersion)` 在 appVersion 低于 `PLUGIN_SCHEMA_NEWEST_SINCE` 时把门禁抬到 newest since；注释明确 dev/local build 保留旧 package version 但已读全部字段（`src/shared/plugins/installation/plugin-host-version.ts` L27-L65，尤其 L54-L65）；调用点见 `src/main/startup/plugin-startup/main-process-plugins.ts` L85/L120。
> 3. 因此 P-001 以本仓源码构建为目标时，清单声明 `engines.orca >= 1.4.276` 即可；若目标是低于 1.4.276 的已发布包，需升级或降级到 terminal 通道。**H-6 据此关闭。**

### 3.3 可复用示例

| 示例 | 价值 |
| --- | --- |
| `examples/plugins/hello-worker-panel` | TSX 面板 + worker + storage，最接近 Spec 面板 |
| `examples/plugins/hello-tsx` | 无构建 TSX 面板，适合快速 PoC |
| `examples/plugins/hello-orca` | 面板 + worker 命令 + 事件 |
| `resources/plugins/declarative` | Orca 组件/运行时/测试 hooks 类型 |

### 3.4 技能分发限制

| 事实 | 锚点 |
| --- | --- |
| `orca skills install` 只安装 bundled skills | `src/cli/specs/skills.ts` L78-L96 |
| `orca skills share` 生成未列出链接，需要默认关闭的分享权限 | `src/cli/specs/skills.ts` L26-L42 |
| 插件不能贡献技能 | `docs/reference/plugin-manifest.md` L51 |

**影响**：P-001 的技能只能走 `skills share` 或后续 bundled skill PR，不能依赖插件自动安装。

---

## 4. Spec_Workflow 现状（T1）

| 能力 | 锚点 | 对 P-001 的用途 |
| --- | --- | --- |
| 10 步流程 | `F:\Spec_Workflow\SPEC_PROCESS.md` L22-L115 | 插件状态机 |
| Step 工具/提示词契约 | 同上 L117-L140 | 每步证据出口 |
| RULE-1~6 | 同上 L225-L288 | 门禁/独立 Review/证据绑定 |
| ADD 四阶段与 E1-E5 | 同上 L354-L400 | Step 10 审计 |
| spec_runner（gate/run/status/replay/fork/step-gate/JSONL） | `F:\Spec_Workflow\tools\spec_runner\README.md` | MCP/命令后端 |
| dc_validator / repo_stats / console_gen / step_enforce | `F:\Spec_Workflow\scripts\` | 机械校验与派生视图 |
| 四文档模板 | `F:\Spec_Workflow\spec\templates\` | 插件初始化 |
| ADR-0010 懒加载三问 | `F:\Spec_Workflow\adr\ADR-0010-lazy-loading-architecture-gate.md` | 集成边界 |

**结论**：Spec_Workflow 的工具已经足够；P-001 只做“Orca 适配层”，不复制其算法或规则。

---

## 5. 外部社区案例（T2，采用前需 T1）

| 框架 | 观察 | 来源层 | 对 P-001 的启示 |
| --- | --- | --- | --- |
| **Kiro Specs** | `requirements.md` / `design.md` / `tasks.md`；三阶段；任务依赖图 + wave 并行 | T2 官方文档（kiro.dev/docs/specs） | Orca 已有 task DAG；不要自研调度器，映射到 Orca orchestration |
| **OpenSpec** | `openspec/changes/<change>/` 下 proposal/specs/design/tasks；`validate` 在写代码前抓缺失场景；`archive` 保留历史 | T1 仓库 README + T2 官网 | 四文档 + 门禁 + 归档；与 Spec_Workflow 同构，不需要另起一套 |
| **GitHub Spec Kit** | 结构化流程（SDD/bugfix/assessment）；强调 intent 与 evidence 先于 implementation | T2 官方文档（github.github.io/spec-kit） | 流程入口可借鉴；不引入其 CLI/模板体系 |
| **BMAD Method** | 命名 Agent/技能、阶段化产物、`bmad-build`；产物通过文件交接 | T2 官方文档（docs.bmad-method.org） | Orca 已有 Agent 目录与技能；不要复制角色体系 |
| **MCP TypeScript SDK** | 官方 SDK，MIT；用于创建 MCP server/client | T2 官方仓库/npm | MCP server 直接使用 SDK，不手写 JSON-RPC |

> 外部框架只作为“设计对照”；P-001 的实现依赖是 Orca 插件 API + Spec_Workflow 工具，不是这些框架的代码。

---

## 6. 候选方案对比

| 方案 | 做法 | 成本 | 收益 | 兼容/维护 | 结论 |
| --- | --- | --- | --- | --- | --- |
| A 插件-only | commands/statusBar/panel/hooks，无 MCP | 低 | UI 有，Agent 不能直接调工具 | 简单 | 不足 |
| **B 插件 + MCP（推荐）** | 插件负责 UI/门禁；MCP 包装 Spec 工具 | 中 | Agent 可直接调用 gate/audit/status | 单一实现 | **采用** |
| C 插件 + MCP + 技能 | B + 技能说明 | 中 | 上手更快 | 技能分发受限 | 可选 |
| D 核心集成 | 改 Orca 核心 | 高 | 一体化 | 需 RFC/维护者 | P-001 拒绝；P-002 再议 |
| E 纯 CLI 包装 | 无插件 | 低 | 最快 | 无 UI/门禁 | 不满足目标 |

**推荐**：B 为主，C 作为可选发布层；D 留给 P-002。

---

## 7. 关键断言

### A 类（T1 直读）

- **A-1** Orca 插件脚手架原生支持 `worker-panel` / `hook` 模板（`src/cli/specs/plugin.ts` L14-L36）。
- **A-2** Orca 插件 Host API 支持 commands/statusBar/panels/events/hooks/settings/storage/agent.launch/workspace.create/automation.create（`plugin-host-api.md`）。
- **A-3** Orca 插件不能贡献技能；`orca skills install` 只装 bundled skills（`plugin-manifest.md` L51；`skills.ts` L78-L96）。
- **A-4** Spec_Workflow 已有 10 步、RULE-1~6、ADD/E1-E5、spec_runner/四个 Python 校验器（`SPEC_PROCESS.md`；`tools/spec_runner`；`scripts/`）。
- **A-5** Orca 已有 40+ Agent、worktree、orchestration、hooks、mobile（Code Wiki 07/08/09）。
- **A-6** 版本门禁有源码机制：`validatePluginEngineFloor` 要求 `engines.orca` ≥ 所用字段 newest since（`mcpServers` ⇒ **1.4.276**；`plugin-engine-floor.ts` L94-L111）；`pluginHostVersion` 在旧 package version 的源码 build 上把门禁抬到 `PLUGIN_SCHEMA_NEWEST_SINCE`（`plugin-host-version.ts` L27-L65；调用点 `main-process-plugins.ts` L85/L120）。故源码 build 以 `>=1.4.276` 为下限；旧发布包需升级或降级。

### B 类（推断）

- **B-1** 插件 + MCP 足以覆盖 P-001 的 UI、门禁、工具调用；无需改 Orca 核心。
- **B-2** Spec_Workflow 的 Python 工具应通过 MCP/terminal 复用，不应重写。
- **B-3** 技能是可选层；因插件不能贡献技能，P-001 不应把 bundled skill 作为阻塞项。
- **B-4** Orca orchestration 的 acceptance/verdict 是 P-002 范围，P-001 只做 Spec 流程。
- **B-5** 若目标 build 不含 hooks/MCP，P-001 仍可用 commands/statusBar/panel + terminal 通道降级，但体验与门禁强度下降。

### C 类（决策建议）

- **C-1** P-001 采用方案 B（插件 + MCP），技能作为可选 C。
- **C-2** 使用 `orca plugin create --template worker-panel` 起步，复用 `hello-worker-panel`/`hello-tsx`。
- **C-3** 真值源保持在 Spec 文档 + JSONL + Python 工具；插件只存 UI 状态。
- **C-4** 门禁通过 `agent.prompt.before` 拒绝 + commands/MCP 触发；证据通过 `agent.tool.after` 捕获。
- **C-5** 不在 P-001 改 Orca 核心；P-002 另开批次。

### H 类（开放问题）

- ~~**H-1** `trusted-worker` 是否允许直接 `child_process` 调 Python？~~ **已关闭（v1.4.299 真机）**：`plugin logs` 返回 `poc.python {"status":0,"stdout":"poc-python-ok"}`；见 [H1-H2-REAL.md](./H1-H2-REAL.md)。
- ~~**H-2** `contributes.mcpServers` 启动的 server 的 cwd/env/Python 可用性如何？~~ **已关闭（v1.4.299 真机）**：`mcp list` 出现 `spec-runner`；`mcp connect` initialize 返回 `serverInfo.env="ok"`。
- **H-3** 技能走 `skills share` 还是后续 bundled skill PR？
- **H-4** 插件 API 在目标 Orca 版本（1.4.214）上的稳定性/可用子集？
- **H-5** 维护者是否接受 P-002 的 orchestration 验收契约（本批不依赖）。
- ~~**H-6** 目标 Orca build 是否实际包含 hooks/MCP contributions？~~ **已关闭（2026-12-08，F-R2-1）**：由 `pluginHostVersion` + `validatePluginEngineFloor` 机制解决；保留部署检查——目标发布包必须 `>=1.4.276`，否则升级或降级 terminal 通道。

---

## 8. 差距与风险

| 风险 | 影响 | 缓解 |
| --- | --- | --- |
| worker 执行边界 | 无法直接跑 Python | PoC 先验；不行则 MCP server/terminal |
| MCP 生命周期 | server 未启动/端口冲突 | 用 stdio MCP，随 Agent 会话启动 |
| 权限过大 | `workspace:write`/`agent:launch` 需审批 | 最小能力集；默认只读 |
| 双真值源 | 插件状态与文档漂移 | 插件只存 UI；文档/JSONL 为唯一真值 |
| 版本漂移 | 插件 API 变化 | `engines.orca` + 集成测试 |
| 技能分发 | 用户装不到技能 | 先 `skills share`；文档给安装步骤 |
| CONFLICT-1 版本口径（已仲裁） | 低于 1.4.276 的发布包可能不含 hooks/MCP | 源码 build 以 `engines.orca >=1.4.276` 为下限（`pluginHostVersion` L54-L65；`plugin-engine-floor` L94-L111）；旧包升级或降级 terminal 通道 |

---

## 9. 对 Step 3 的建议

1. 设计一个 `worker-panel` 插件：命令 + 状态栏 + Spec Console 面板 + hooks + MCP server。
2. MCP server 只包装现有 Python 工具；不实现第二套 gate 逻辑。
3. 门禁默认“提示 + 可拒绝”；用户可在设置中开启严格模式。
4. 证据捕获只记录“指针 + 哈希”，不复制全文。
5. 先做 PoC：`orca plugin create` → `dev load` → `plugin test/check` → 跑一次真实 Step 2 gate。
6. 清单 `engines.orca` 固定为 `>=1.4.276`（`mcpServers` 下限）；发布前运行 `orca plugin validate .` 作为版本门禁。

---

## 10. 引用验证表（F4）

| 引用 | ID/URL | 验证方式 | 状态 |
| --- | --- | --- | --- |
| Orca 插件规格 | 本地 `src/cli/specs/plugin.ts` | 直读 | ✅ T1 |
| Orca 插件清单 | 本地 `docs/reference/plugin-manifest.md` | 直读 | ✅ T1 |
| Orca Host API | 本地 `docs/reference/plugin-host-api.md` | 直读 | ✅ T1 |
| Orca 版本门禁 | 本地 `plugin-host-version.ts` L27-L65；`main-process-plugins.ts` L85/L120；`plugin-engine-floor.ts` L94-L111；`plugin-mcp-server-contribution.ts` L12 | 直读 | ✅ T1 |
| Spec_Workflow 流程 | 本地 `SPEC_PROCESS.md` v1.7.8 | 直读 | ✅ T1 |
| spec_runner | 本地 `tools/spec_runner/README.md` | 直读 | ✅ T1 |
| Kiro Specs | `https://kiro.dev/docs/specs/` | WebFetch，2026-12-08 | ✅ T2 官方文档 |
| OpenSpec | `https://github.com/Fission-AI/OpenSpec` | GitHub API readme，sha `2b0de6a451eada6930a01a7f2cf63d863e5759db` | ✅ T1 仓库 README（非源码） |
| Spec Kit | `https://github.github.io/spec-kit/` | WebFetch，2026-12-08 | ✅ T2 官方文档 |
| BMAD | `https://docs.bmad-method.org/` | WebFetch，2026-12-08 | ✅ T2 官方文档 |
| MCP TS SDK | `https://github.com/modelcontextprotocol/typescript-sdk` | 官方仓库/npm 元数据 | ✅ T2；Step 5 若采用需源码锚点 |

> Step 5 若采用 OpenSpec/Spec Kit/BMAD 的任何代码或模板，必须补 `repo@commit/path#Lx-Ly` 源码锚点；本批暂不采用其代码。

---

## 11. 未决项与假设

| 编号 | 类型 | 内容 | 处置 |
| --- | --- | --- | --- |
| U-1 | 已确认 | `trusted-worker` 可运行 Python 或可通过 MCP stdio 启动 Python | v1.4.299 真机：`plugin logs` 返回 `poc.python {"status":0,"stdout":"poc-python-ok"}`；H-1 关闭（`H1-H2-REAL.md`） |
| U-2 | 已确认 | 版本门禁：源码 build 以 `>=1.4.276` 为下限（mcpServers）；旧发布包需升级/降级 | v1.4.299 真机：`mcp list` 出现 `spec-runner`；`mcp connect` initialize 返回 `env="ok"`；H-2 关闭 |
| U-3 | 待定 | 技能是否进入 bundled skills | 先 `skills share`；后续单独评估 |
| U-4 | 待定 | 是否需要在 Orca 内展示 E1-E5 矩阵 | Step 3 设计时决定；默认只读面板 |

---

## 12. 修订记录

| 版本 | 日期 | 变更 |
| --- | --- | --- |
| 0.1 | 2026-12-08 | 初稿：P-001 调研；外部案例 T2；待 Step 2 Review |
| 0.2 | 2026-12-08 | Step 2 自查：新增 CONFLICT-1 版本口径、A-6/B-5/H-6；风险表补版本项；待独立 pass 复核 |
| 0.3 | 2026-12-08 | PoC 结果回填：U-1/U-2 部分验证（20/20，`poc/poc-result.json`）；未改变 Step 2 结论，R2 回写项仍待执行 |
| 0.4 | 2026-12-08 | F-R2-1 回写：CONFLICT-1 补 `pluginHostVersion`/`plugin-engine-floor` 机制；H-6 关闭；`engines.orca` 下限定为 `>=1.4.276`；Step 2 关闭 |
| 0.5 | 2026-12-08 | H-1/H-2 真机尝试受阻记录（`H1-H2-REAL.md`）：官方 validate/check 通过；orcad 无 PluginService；Electron profile-state writer 失败；H-1/H-2 保持开放 |
| 0.6 | 2026-12-09 | v1.4.299 安装版真机确认：H-1 Python spawn 成功；H-2 `spec-runner` 注入并 `env=ok`；H-1/H-2 关闭 |

---

## 13. Step 2 Review（自查·单视角 + 异构 R2 已复核）

> RULE-4：同一 Agent 既写又审，标注 `自查（单视角）`；RULE-5 异构第二会话已由 Qwen4-Max 执行，见 [REVIEW-R2.md](./REVIEW-R2.md)。

### 13.1 门禁检查

| 门禁 | 结果 | 证据 |
| --- | --- | --- |
| (a) FALSIFIED 断言已改写 | 通过 | 未发现被证伪的 A 类断言；CONFLICT-1 已仲裁（源码门禁机制 + 旧包降级路径） |
| (b) CONFLICT / STEP_GAP_OPEN 已仲裁 | 通过 | CONFLICT-1 仲裁：源码 build 门禁 = `PLUGIN_SCHEMA_NEWEST_SINCE`（mcpServers ⇒ >=1.4.276）；旧发布包升级或降级 terminal |
| (c) 阻断性断言双源 | 通过（单源已标） | Orca 插件能力有文档 + 源码双锚点；外部框架仅 T2，不进入阻断结论；OpenSpec 只有 README（单源）已标 |
| (d) 假设转 A/B 或 [待定] | 通过 | U-1/U-2/U-3/U-4 均在 §11 登记；H-6/H-1/H-2 均已关闭（真机证据见 `H1-H2-REAL.md`） |

### 13.2 发现

- **F-1（P2）**：版本口径冲突（CONFLICT-1）。**已回写（F-R2-1）**：补 `pluginHostVersion`/`plugin-engine-floor` 机制；H-6 关闭；`engines.orca` 下限定为 `>=1.4.276`。
- **F-2（P3）**：外部框架（Spec Kit/BMAD/MCP SDK）仅有 T2 官方文档，未读源码；已明确“采用前补 T1”，不进入实施依赖。
- **F-3（P3）**：`agent.prompt.before`/`agent.tool.after` 的 since 版本高于 package 版本；**已由 F-R2-1 机制解释并取代**。

### 13.3 结论

**Step 2 关闭；允许进入 Step 3。** F-R2-1 已回写；R2 的 P3 项（F-R2-2..F-R2-7）作为非阻断待办。PoC 已跑通 21/21（`poc/poc-result.json`）；H-1/H-2 已由 v1.4.299 真机确认并关闭（`H1-H2-REAL.md`）。

### 13.4 F-R2-1 回写记录

| R2 要求 | 回写 | 证据 |
| --- | --- | --- |
| 关闭 H-6 | H-6 标记“已关闭”，保留部署检查 | §7 |
| 补版本门禁机制锚点 | CONFLICT-1 增 `pluginHostVersion` L54-L65、`plugin-engine-floor` L94-L111 | §3.2、A-6 |
| 写明 `engines.orca` 下限 | 定为 `>=1.4.276`（mcpServers） | §8、§9 第 6 条 |
| PoC/验证命令 | 保留 `orca plugin validate .` 作为发布门禁 | §9 第 6 条；`poc/` |

---

## 14. H-1/H-2 真机确认（2026-12-09）

- **状态**：✅ 已确认（`H1-H2-REAL.md`）。
- **环境**：安装版 v1.4.299，隔离目录 `D:\orca-poc\app`；安装包 SHA256 与 GitHub digest 一致，Authenticode `Valid`。
- **加载**：`orca plugin dev load --approve ap1-cfc803628f3018476ff5fc6895f1f289`，`status="running"`。
- **H-1**：`plugin logs` 返回 `poc.python {"status":0,"stdout":"poc-python-ok","stderr":"","error":null}` → `trusted-worker` 可 `spawnSync('python')`。
- **H-2**：`mcp list` 返回 `spec-runner`（transport=command，pluginKey=local.spec-workflow-poc）；`mcp connect` initialize 返回 `serverInfo.name=spec-workflow-poc`、`env="ok"`。
- **结论**：H-1/H-2 关闭，不阻塞 Step 3；此前源码 orcad/Electron 失败记录保留在 `H1-H2-REAL.md` §4.4 作为对照。

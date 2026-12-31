---
id: p001-orca-spec-workflow-H1-H2-REAL
type: discovery
version: 1.0
status: resolved
date: 2026-12-09
depends: [p001-orca-spec-workflow-RESEARCH v0.4, p001-orca-spec-workflow-POC]
upstream: null
---

# H-1 / H-2 Orca 真机确认

> 目标：在真实 Orca 运行时（>=1.4.276，含 hooks/MCP）验证：
>
> - **H-1**：`trusted-worker` 可 `child_process.spawnSync('python')`；
> - **H-2**：`contributes.mcpServers` 的 `command`/`args`/`env` 能被 Orca 注入并启动，Python 可用。

## 1. 环境

| 项          | 值                                                |
| ----------- | ------------------------------------------------- |
| Orca 运行时 | 发布版 v1.4.299（或本仓源码构建，>=1.4.276）      |
| 安装位置    | `D:\orca-poc\app`（隔离目录，避免影响用户主安装） |
| 启动方式    | `ORCA_BACKGROUND_LAUNCH=1`，后台启动，不抢焦点    |
| CLI         | 安装目录内 `orca.exe` / `out\cli\index.js`        |
| Python      | `python` 在 PATH（Python 3.13.5）                 |
| PoC 插件    | `spec/p001-orca-spec-workflow/poc`                |

## 2. H-1 步骤

```bash
# 1. 后台启动 Orca（不抢焦点）
$env:ORCA_BACKGROUND_LAUNCH='1'
start "" "D:\orca-poc\app\Orca.exe"

# 2. 加载开发插件（首次会要求审批）
orca plugin dev load "D:\orca-main\spec\p001-orca-spec-workflow\poc" --json
# 若 exit 3，复制输出中的 --approve <fingerprint> 重跑

# 3. 触发 worker（activate 会 spawn Python）
orca plugin dev request "local.spec-workflow-poc" spec.status --json

# 4. 读 worker 日志
orca plugin logs "local.spec-workflow-poc" --json
```

**通过判据**：

- `plugin logs` 出现 `poc.python {"status":0,"stdout":"poc-python-ok",...}`；
- `dev request` 返回 `{"step":"poc","gate":"pending","source":"worker"}`。

**失败处置**：

- 若 `status` 非 0 或 `error` 非空，记录 Orca 进程 PATH/权限；
- 改用 `command` 为 Python 绝对路径后复测，并记录差异。

## 3. H-2 步骤

```bash
# 1. 确认 host MCP 列表包含插件服务器
orca mcp list --json
# 期望出现 name=spec-runner，source/plugin=local.spec-workflow-poc

# 2. 通过 Orca 启动该 command server，并做 MCP initialize
# exec/connect 是隐藏命令；用 --outside-workspace 避免依赖工作区
"{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"initialize\",\"params\":{\"protocolVersion\":\"2025-06-18\",\"capabilities\":{},\"clientInfo\":{\"name\":\"poc\",\"version\":\"0.1.0\"}}}" |
  orca mcp connect <id> --agent claude --outside-workspace

# 3. 或直接看 host 列表文件
# Windows 路径由 mcpHostListFolder() 决定；读取 .orca/bot-tools.json
```

**通过判据**：

- `mcp list` 出现 `spec-runner`，transport=command；
- `connect/exec` 的 `initialize.result.serverInfo.env === "ok"`（证明 `env` 注入）；
- `serverInfo.name === "spec-workflow-poc"`（证明 Python 脚本启动）。

**失败处置**：

- `python` 不在 Orca 进程 PATH → 记录并用 Python 绝对路径复测；
- 相对路径 args 解析失败 → 已改绝对路径；记录 cwd 语义；
- MCP 列表未出现 → 检查插件审批、`contributes.mcpServers` 版本门禁、`orca plugin logs`。

## 4. 阶段证据（2026-12-08）

### 4.1 源码构建环境

| 步骤                                         | 结果          | 证据                                                                                                       |
| -------------------------------------------- | ------------- | ---------------------------------------------------------------------------------------------------------- |
| `pnpm install --ignore-scripts`（npmmirror） | 成功，1117 包 | 43.9s；`node_modules` 已就位                                                                               |
| `build:cli`                                  | 成功          | `out/cli/index.js`；本地 git 快照提交 `f5f92f6f627a8e21cb8ebe4fcb43b56d576f16fb`（仅构建身份，非上游历史） |
| 官方 `orca plugin validate`                  | 成功          | `pluginKey=local.spec-workflow-poc`；mcpServers 识别为 `python D:\...\mcp_server.py`                       |
| 官方 `orca plugin check`                     | 成功          | `Spec Console` 面板 2 elements，0 issues                                                                   |
| `orca plugin test`                           | 失败（预期）  | 无 `*.test.ts(x)`；仅表示 PoC 未带单测，不影响 validate/check                                              |
| `build:orcad`                                | 进行中        | node-pty 已编译（win32-x64）；Windows process-tree 补丁已构建；等待 Rust CLI launcher                      |

> 构建适配说明：`--ignore-scripts` 跳过 Bun/Electron 的 postinstall；已从 `@oven/bun-windows-x64` 复制真实 Bun 1.4.4 到 `node_modules/bun/bin/bun.exe`。`d:\orca-main` 原非 git 仓库，为满足 CLI 构建的 `git rev-parse HEAD` 要求，初始化了仅含空提交的本地 git 身份。

### 4.2 结果（v1.4.299 真机）

| 项                          | 结果        | 证据                                                                                            |
| --------------------------- | ----------- | ----------------------------------------------------------------------------------------------- |
| 安装包完整性                | ✅          | `sha256=103b4cbf9929b3ecb3715a805fced8103af104a5000ce0ce5c62177815dcbdda`；Authenticode `Valid` |
| 真机版本                    | ✅          | `status.app.appVersion=1.4.299`；runtime `ready` / `connected`                                  |
| 官方 `orca plugin validate` | ✅          | `valid=true`；`pluginKey=local.spec-workflow-poc`                                               |
| 官方 `orca plugin check`    | ✅          | `Spec Console` 面板 2 elements，0 issues                                                        |
| 插件加载/审批               | ✅          | `plugin dev load --approve ap1-cfc803628f3018476ff5fc6895f1f289`；`status="running"`            |
| **H-1 Python spawn**        | ✅ **确认** | `plugin logs`：`poc.python {"status":0,"stdout":"poc-python-ok","stderr":"","error":null}`      |
| **H-2 MCP 注入**            | ✅ **确认** | `mcp list`：`spec-runner`、`transport=command`、`pluginKey=local.spec-workflow-poc`             |
| **H-2 MCP 启动/env**        | ✅ **确认** | `mcp connect` initialize：`serverInfo.name=spec-workflow-poc`、`env="ok"`                       |

### 4.3 结论

- **H-1 关闭**：`trusted-worker` 在真实 Orca 1.4.299 中成功 `spawnSync('python')`，返回 `status=0` 与 `poc-python-ok`。
- **H-2 关闭**：Orca 将 `contributes.mcpServers` 注入 host 列表，并通过自身启动路径运行 Python server；`env.SPEC_POC_ENV=ok` 被注入，`initialize` 正常返回。
- **非阻断观察**：`orca plugin dev request <key> spec.status` 只路由 panel handler，命令 handler 需从 UI/命令面板触发；`dev request` 返回 `unknown_method: no panel handler named spec.status` 属预期，不是插件缺陷。`dev load` 输出已确认 `commands[0].id=spec.status` 且 `handler.type=worker`。
- **环境说明**：真机为安装版 v1.4.299，安装在隔离目录 `D:\orca-poc\app`；安装包经 SHA256 与 Authenticode 双重校验。此前源码 orcad/Electron 路径的失败记录保留在 §4.4，作为构建环境对照。

### 4.4 构建适配记录

- `pnpm install --ignore-scripts` + npmmirror；Bun 二进制从 `@oven/bun-windows-x64` 复制。
- `build:cli` 需要 git 身份；临时初始化仅空提交的 `.git`，构建后已删除，工作区恢复无 `.git` 状态。
- `build:orcad`：编译 node-pty、Windows process-tree 补丁、windows-security；安装 Rust stable 编译 Windows CLI launcher；构建 mobile web bundle 后完成。
- 原生产物已复制到根 `node_modules` 供 Electron 尝试；仍未解决 profile-state writer。

## 5. 边界

- `plugin dev load` 需要真实 Orca 运行时；`orca serve` 是否支持开发插件加载需实测。
- 本文件只记录真机读数，不改 RESEARCH 结论；通过后回写 H-1/H-2 状态。

## 6. 结论与清理

- **H-1/H-2 均已确认，可关闭**；证据见 §4.2。
- 回写：`RESEARCH.md` §11/§14、`poc/README.md`。
- 真机进程在验证后停止，避免后台占用；安装目录 `D:\orca-poc\app`、安装包与日志保留，便于复核。
- 非阻断观察：`plugin dev request` 只路由 panel handler；命令 handler 需从 UI/命令面板触发，`unknown_method: no panel handler named spec.status` 不是插件缺陷。

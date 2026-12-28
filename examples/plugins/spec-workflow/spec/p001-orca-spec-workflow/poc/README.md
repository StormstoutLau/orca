# P-001 PoC（离线部分）

> 目的：在不构建 Orca 应用的前提下，验证 P-001 设计中最关键的三个假设：
>
> 1. 清单能通过静态规则（`engines.orca >=1.4.276`、hooks、mcpServers、commands/statusBar 引用）；
> 2. Orca 的 `trusted-worker` 是 `fork` 出来的普通 Node 子进程，可 `child_process.spawnSync` 调 Python；
> 3. `agent.prompt.before` 可返回 `{ deny }`，`agent.tool.after` 可观察；
> 4. MCP stdio server 的启动与工具面可用。

## 文件

| 文件                       | 说明                                                           |
| -------------------------- | -------------------------------------------------------------- |
| `orca-plugin.json`         | PoC 清单：worker-panel、commands、statusBar、hooks、mcpServers |
| `worker/main.mjs`          | 插件 worker：Python 探测、命令、prompt gate、tool 观察         |
| `worker/run-with-mock.mjs` | 用 mock `orca` 调用 worker，输出结构化结果                     |
| `worker/mcp_server.py`     | 最小 MCP stdio server（生产必须换官方 SDK）                    |
| `src/panel.tsx`            | 最小 components 面板                                           |
| `run-poc.mjs`              | 运行器：静态清单检查 + fork worker + MCP 握手                  |

## 运行

```bash
node spec/p001-orca-spec-workflow/poc/run-poc.mjs
```

退出码 0 = 全部通过；1 = 有失败项。

## 覆盖与不覆盖

**覆盖（E2，运行时脚本）**：

- 清单静态规则（非 Orca 官方 `plugin validate`）；
- `fork` 子进程 → `spawnSync('python')`；
- hook 允许/拒绝两条路径；
- MCP stdio `initialize` / `tools/list`。

**不覆盖（需完整 Orca 环境）**：

- `orca plugin validate` / `dev load` / `plugin test` / `plugin shot`；
- Orca 对 manifest 的完整 Zod 校验与 `engines.orca` 计算；
- Orca worker sandbox 的真实权限边界；
- Orca 将 `contributes.mcpServers` 注入 Agent 的实际路径；
- 面板在 Orca 中的渲染。

## 与 H-1/H-2/H-6 的关系

| 假设                   | 本 PoC                                                                                                         | 仍需                                       |
| ---------------------- | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| H-1 worker 可调 Python | 证明 fork 子进程可 `spawnSync('python')`；Orca 源码也显示 worker 是 `fork`（`plugin-host-process.ts` L44-L53） | 在真实 Orca worker 中复跑                  |
| H-2 MCP server 可用    | 证明 stdio 握手与工具面                                                                                        | 真实 Orca 注入 + cwd/env/Python 可用性     |
| H-6 版本门禁           | 已由 `pluginHostVersion` + `validatePluginEngineFloor` 机制关闭；PoC 清单声明 `>=1.4.276`                      | 目标发布包仍需 `orca plugin validate` 确认 |

## 结果（2026-12-08）

命令：

```bash
node run-poc.mjs
```

结果：`ok=true`，**21/21 检查通过**，exit 0；完整输出见 [`poc-result.json`](./poc-result.json)。

关键读数：

| 项                  | 读数                                                                 |
| ------------------- | -------------------------------------------------------------------- |
| 清单静态规则        | `engines.orca >=1.4.276`、hooks、mcpServers、statusBar 引用全部 PASS |
| worker → Python     | `status=0`、`stdout="poc-python-ok"`                                 |
| prompt gate         | `SPEC_GATE_FAIL=1` 时返回 `{"deny":"Spec gate failed (P-001 PoC)"}`  |
| prompt gate（允许） | `SPEC_GATE_FAIL=0` 时 `denied=null`                                  |
| MCP initialize      | `serverInfo.name=spec-workflow-poc`、`version=0.1.0`                 |
| MCP env             | `serverInfo.env="ok"`（manifest `env.SPEC_POC_ENV`）                 |
| MCP tools/list      | `spec_status`、`spec_gate`                                           |

> 真机 H-2 使用 `mcpServers[0].args` 的绝对路径与 `env`，避免 cwd 歧义；发布版应改为安装时解析的路径或 wrapper。

**结论**：本地 21/21；H-1/H-2 已由 **Orca v1.4.299 真机**确认：

- **H-1**：`orca plugin logs local.spec-workflow-poc --json` 返回 `poc.python {"status":0,"stdout":"poc-python-ok","stderr":"","error":null}`。
- **H-2**：`orca mcp list --json` 返回 `spec-runner`（transport=command，pluginKey=local.spec-workflow-poc）；`orca mcp connect <id> --agent claude --outside-workspace` 的 initialize 返回 `serverInfo.name=spec-workflow-poc`、`serverInfo.env="ok"`。

完整命令与读数见 [`../H1-H2-REAL.md`](../H1-H2-REAL.md)。

### 官方 CLI 验证（源码构建后）

```bash
node out/cli/index.js plugin validate spec/p001-orca-spec-workflow/poc --json
node out/cli/index.js plugin check spec/p001-orca-spec-workflow/poc --json
```

读数：`validate` 返回 `valid=true`，`pluginKey=local.spec-workflow-poc`，mcpServers 识别为 `python D:\...\mcp_server.py`；`check` 返回面板 2 elements、0 issues。真机确认记录见 [`../H1-H2-REAL.md`](../H1-H2-REAL.md)。

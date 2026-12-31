# 实施文档：Orca × Spec Workflow 适配层

---

id: p001-orca-spec-workflow-IMPLEMENTATION
type: design
version: 1.4
status: verified
date: 2027-01-01
depends: [p001-orca-spec-workflow-DESIGN v1.7, p001-orca-spec-workflow-RESEARCH v0.6, p001-orca-spec-workflow-REVIEW-D1, p001-orca-spec-workflow-REVIEW-I1]
upstream: null

---

> **Feature**: Orca × Spec Workflow 适配层（`p001-orca-spec-workflow`）
> **创建日期**: 2026-12-09
> **状态**: verified（Step 6 独立复审已回写；2027-01-01 验收收尾更新 v1.4）
> **Spec 步骤**: Step 5-6
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.7
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v0.6
> **判档**: **T1**——新增外部插件、MCP server、Python 服务层与门禁集成；不改 Orca 核心。

---

## 1. 实施概述

在 `impl/` 下实现三层：Orca 插件（worker + 只读面板 + hooks）、Python 包 `spec_workflow_mcp`（MCP stdio server + 业务层）、以及二者共享的单一 `spec_service`。插件不复制 Spec 规则；所有状态、门禁、证据都通过 Python 服务落到 Spec_Workflow 真值源。

关键实施决策（与 DESIGN v1.5 对齐）：

- Python 包用官方 `mcp==2.3.0` 的 `MCPServer`（2.x 已把 FastMCP 更名为 MCPServer，旧导入会直接报错）。
- 证据追加用 `filelock==3.24.3`，Windows 走 `msvcrt.locking`、POSIX 走 `fcntl.flock`，避免自写锁。
- 门禁命令由 `spec_service` 内置固定映射表装配，再交给 `spec_runner.py gate-record` 入流；不把外部输入拼进 `--cmd`。
- 双根模型：`specRoot`（工具根：`SPEC_PROCESS.md`/`scripts/`/`tools/spec_runner/`）+ `batchesDir`（批次根，默认 `<specRoot>/spec`）；P-001 自管理配置 `specRoot=F:\Spec_Workflow`、`batchesDir=D:\orca-main\spec`（REVIEW-I1 F-I1-1）。
- `mcpServers` 用 `python -m spec_workflow_mcp`，避免绝对路径（Orca 原样写 host 列表，不做插件根解析）。
- 生产清单 hook `onError:"pass"`；deny 只来自 hook 自身返回 `{deny}`。

---

## 2. 工程细节

### 2.1 技术栈

| 组件       | 技术                                  | 版本                 | 验证状态                         |
| ---------- | ------------------------------------- | -------------------- | -------------------------------- |
| Python     | CPython                               | ≥3.10（本机 3.13.5） | ✅ `mcp`/`filelock` 均要求 ≥3.10 |
| MCP server | `mcp`（官方 Python SDK）              | `==2.3.0`            | ✅ pip 可解析；stdio 冒烟通过    |
| 证据锁     | `filelock`                            | `==3.24.3`           | ✅ Windows 加解锁冒烟通过        |
| 插件运行时 | Orca `trusted-worker` + `pluginApi:1` | Orca ≥1.4.276        | ✅ v1.4.299 真机 H-1/H-2         |
| Worker     | Node ESM（`.mjs`）                    | Orca 内置 Node       | ✅ PoC 已跑                      |
| 面板       | TSX + Orca components                 | 无构建               | ✅ `plugin check` 2 elements     |
| 测试       | Python `unittest` + Node `node:test`  | stdlib               | ✅ 无新增测试依赖                |

### 2.2 依赖版本验证

| 依赖          | 声明版本      | PyPI 最新     | 兼容性         | 验证方式                                                                |
| ------------- | ------------- | ------------- | -------------- | ----------------------------------------------------------------------- |
| `mcp`         | `==2.3.0`     | 2.3.0         | ✅             | `pip index versions mcp`；`import mcp`；`MCPServer` stdio 冒烟          |
| `filelock`    | `==3.24.3`    | 4.4.1         | ✅（3.x 主线） | `pip index versions filelock`；Windows 冒烟；4.4.1 为当日新发布，不采用 |
| `jsonschema`  | 由 `mcp` 传递 | 4.23.0 已安装 | ✅             | `importlib.metadata`                                                    |
| `pydantic`    | 由 `mcp` 传递 | 2.13.4 已安装 | ✅             | `importlib.metadata`                                                    |
| `fastmcp`     | 不采用        | 4.2.7         | —              | 见 §11.3 拒绝理由                                                       |
| `portalocker` | 不采用        | 4.4.2         | —              | 与 `filelock` 重复；不引入第二把锁                                      |

**E1 读数（2026-12-09）**：

```text
mcp (2.3.0) / Requires-Python >=3.10 / License: MIT
filelock (3.24.3) / Requires-Python >=3.10 / License: MIT
tools= ['spec_status']
result= content=[TextContent(type='text', text='{"schemaVersion":1,"batch":"P-001",...}')] is_error=False
locked / released
```

> 注：`spec_status` 冒烟读数来自本地 stdio fixture（无真实 root）；真实 root 的 E1 读数在 Step 9 真机验证时复跑并记录（§8.3）。

### 2.3 文件结构

```text
impl/
├── plugin/                         # 可安装的 Orca 插件根
│   ├── orca-plugin.template.json   # 清单模板（mcp command 占位 __PYTHON__）
│   ├── orca-plugin.json            # 生成物（dev 可直接用 python）
│   ├── worker/main.mjs             # activate：commands/hooks/statusBar/settings
│   ├── worker/spec-service-client.mjs
│   ├── src/panel.tsx               # Spec Console（只读）
│   ├── src/protocol.ts             # 面板/worker 共用类型
│   └── test/worker.test.mjs        # worker 单测（node:test）
├── mcp/                            # Python 包源码（唯一业务层）
│   ├── pyproject.toml
│   ├── spec_workflow_mcp/
│   │   ├── __init__.py
│   │   ├── __main__.py             # serve / status / gate / evidence / audit
│   │   ├── paths.py                # root/batch/name + realpath 包含
│   │   ├── errors.py               # SpecError 错误码
│   │   ├── spec_service.py         # 状态/门禁/证据/审计
│   │   ├── runner.py               # 固定命令表 + spec_runner gate-record
│   │   ├── evidence.py             # filelock 追加 + 脱敏
│   │   ├── tools.py                # 6 个 MCP 工具
│   │   └── mcp_server.py           # MCPServer + 严格参数 middleware
│   └── tests/                      # unittest
├── schemas/                        # 文档化 JSON Schema（运行时不加载）
├── scripts/prepare-manifest.mjs    # U-9：写 mcpServers 的 python 路径
└── docs/USAGE.md
```

> 包布局说明：MCP server / service / tools 均在 `impl/mcp/spec_workflow_mcp/` 包内（支持 `python -m` 启动）；DESIGN §3.2 路径已同步（v1.4 回写）。

---

## 3. 模块实施

### 3.1 `paths.py`

#### 职责

所有路径进入业务层前的唯一入口：解析 Spec root、batch 目录、gate/phase 名，并做 realpath 包含检查。

#### 接口签名

```python
def resolve_root(explicit: str | None = None) -> Path: ...
def resolve_batches_dir(root: Path, explicit: str | None = None) -> Path: ...
def normalize_batch_key(batch: str | None) -> str | None: ...
def resolve_batch(root: Path, batch: str | None, active: str | None,
                  batches_dir: Path | None = None) -> Path: ...
def require_name(value: str, pattern: re.Pattern[str], code: str) -> str: ...
```

#### 实施要点

- 双根模型：`specRoot`（工具根：`SPEC_PROCESS.md`、`scripts/`、`tools/spec_runner/`）与 `batchesDir`（批次根：默认 `<specRoot>/spec`，可指向外部项目，如 P-001 自管理时 `D:\orca-main\spec`）；见 §1 与 DESIGN v1.5 §4.3。
- `resolve_root` 优先级：显式参数 → `SPEC_ROOT` env → `SPEC_ROOT_MISSING`；`Path.resolve()` 后必须存在 `SPEC_PROCESS.md`。
- `resolve_batches_dir`：显式参数 → `SPEC_BATCHES_DIR` env → `<specRoot>/spec`；目录必须存在，否则 `BATCH_NOT_FOUND`。
- `resolve_batch`：在 `batchesDir` 下解析 `<dir>`，`resolve()` 后用 `Path.is_relative_to(batchesDir)` 再校验一次；拒绝 `..`、绝对路径、NTFS 设备名（`CON`/`NUL` 等）。
- batch 键两种形态：目录名 `p001-orca-spec-workflow` 或 `P-001`；后者只允许唯一匹配 `p001-*`，多个匹配报 `BATCH_AMBIGUOUS`。
- 自动发现：仅扫 `batchesDir/*` 一层（ADR-0010 懒加载），过滤含 `RESEARCH.md|DESIGN.md|IMPLEMENTATION.md|CHECKLIST.md` 的目录，按文档 mtime 降序，上限 200。
- D-9：Spec_Workflow 的 `PROGRESS.md` 是仓库级 `docs/PROGRESS.md`，batch 自动发现用「batch 文档 mtime + 可选 `activeBatch`」（已回写 DESIGN v1.4）。

#### 低效操作排除

| 潜在低效             | 排除措施                                      |
| -------------------- | --------------------------------------------- |
| 每次请求全仓递归扫描 | 只扫 `spec/*` 一层，且缓存 root/batch 解析 5s |
| 反复 `stat` 大目录   | 只对候选目录的 4 个已知文件名 `stat`          |
| 读整份文档判 step    | 只读前 4KB，匹配头部声明行                    |

### 3.2 `errors.py`

```python
class SpecError(Exception):
    def __init__(self, code: str, message: str, detail: dict | None = None) -> None: ...
```

错误码集合 = DESIGN §7（含四个实施码 `PYTHON_PACKAGE_MISSING`、`PYTHON_EXIT_NONZERO`、`GATE_RUNNER_MISSING`、`BATCH_AMBIGUOUS`，已回写 DESIGN v1.4 §7）。

### 3.3 `spec_service.py`

#### 职责

唯一业务层：`status` / `step` / `gate` / `evidence` / `audit` / `append_evidence` / `record_evidence`。不依赖 Node、不依赖 Orca。

#### 接口签名

```python
def status(root_arg: str | None, batch: str | None, active: str | None,
           batches_dir: str | None = None) -> dict: ...
def step(root_arg: str | None, batch: str | None, active: str | None,
         batches_dir: str | None = None) -> dict: ...
def gate(root_arg: str | None, batch: str | None, active: str | None, name: str,
         timeout_ms: int, batches_dir: str | None = None) -> dict: ...
def evidence(root_arg: str | None, batch: str | None, active: str | None,
             limit: int, batches_dir: str | None = None) -> list[dict]: ...
def audit(root_arg: str | None, batch: str | None, active: str | None,
          phase: str, timeout_ms: int, batches_dir: str | None = None) -> dict: ...
def append_evidence(root_arg: str | None, batch: str | None,
                    active: str | None, record: dict,
                    batches_dir: str | None = None) -> dict: ...
def record_evidence(root_arg: str | None, batch: str | None,
                    active: str | None, summary: str, kind: str = "agent.step",
                    tool: str = "spec_record_evidence", status: str = "ok",
                    files: list[str] | None = None,
                    batches_dir: str | None = None) -> dict: ...
```

#### `status` 算法

1. `root = resolve_root`；`batch_dir = resolve_batch`。
2. step：按 `CHECKLIST → IMPLEMENTATION → DESIGN → RESEARCH` 顺序读前 4KB，匹配 `> **Spec 步骤**: Step X-Y`；无声明时按制品存在性回退（C=7/I=5/D=3/R=1）。
3. gate：读 `SR_SESSIONS_DIR` 或 `<specRoot>/tools/spec_runner/sessions`，取文件名以 `<batch_dir>-` 开头的最近 `.jsonl`（session 命名见 §3.4 第 2 条），解析最后一条 `event=="gate"`；无则 `{name:null,status:"pending",at:null}`。
4. `evidenceCount`：流式数 `evidence/agent-tool.jsonl` 非空行，上限 100k 行；超限加 `warnings=["evidence_count_truncated"]`。
5. `warnings`：当前 step 缺必需文档、无 evidence、gate 读数超过 24h。
6. `strict`：读便携 config（`SPEC_WORKFLOW_CONFIG` 或 `%APPDATA%/orca-spec-workflow/config.json`）的 `strictGate`，仅 `true` 时为 true；未配置默认 false（g2 修正，替换原硬编码）。
7. 输出 `SpecStatus`，追加可选 `batchDir`（schemaVersion=1 的可选字段）。

#### `record_evidence` 算法

1. 解析 batch；校验 `summary` 非空、`kind` ∈ `agent.step|agent.note|gate|audit|tool.after`、`status` ∈ `ok|failed|skipped`、`tool` 非空、`files` 为字符串数组；非法输入抛 `MCP_INVALID_INPUT`。
2. `batch` 用 `batch_display(batch_dir.name)`，`step` 用 `parse_step(batch_dir)`，调用方不能伪造。
3. 复用 `evidence.append`（只追加、脱敏、64KB 截断）；再读 `evidenceCount` 返回 `{ok, id, path, batch, step, evidenceCount, record}`。

#### `step` 算法

返回 `{step, stepName, requiredDocs[]}`；`requiredDocs` 由 step 映射：1-2→RESEARCH，3-4→DESIGN，5-6→IMPLEMENTATION，7-8→CHECKLIST，9-10→无新增制品。

#### 低效操作排除

| 潜在低效                 | 排除措施                           |
| ------------------------ | ---------------------------------- |
| 每次 status 全量读 JSONL | 只读最后一个 session 文件末尾 64KB |
| 每次数 evidence 全文件   | 流式计数 + 100k 行上限             |
| 重复发现 batch           | 5s 进程内缓存（root+batch 键）     |
| 解析整份文档             | 只读前 4KB                         |

### 3.4 `runner.py`

#### 职责

固定命令表 + 执行 + `spec_runner gate-record` 入流。所有 argv 由代码构造，外部只能选白名单键。

#### 固定映射

```python
# 门禁：脚本固定 + flags 固定 + files = 批次四文档（spec_service 机械发现，非外部输入）；
# dc_validator / repo_stats 均支持位置 files 参数（缺省全仓，外部批次必须显式限定）。
# console-gen 为仓库级自检（无 files 参数），不适用于外部批次，已移出 GATES。
GATES = {
    "dc-validator": ("scripts/dc_validator.py", ["--check-all"]),
    "repo-stats": ("scripts/repo_stats.py", []),
}
AUDIT_PHASES = {
    "all": ["--check-all"],
    "structure": ["--check-frontmatter", "--check-links"],
    "reuse": ["--check-reuse"],
    "namespace": ["--check-namespace"],
}
```

#### `gate` 算法

1. `key = require_name(name, GATES_KEY_RE, "GATE_UNKNOWN")`；未知键直接 `isError`，绝不透传。
2. `sid = f"{batch_dir}-{key}-{yyyymmdd}"`（batch_dir 键为小写目录名，满足 runner SID_RE `^[a-z0-9-]{1,64}$`；与 adapter 模板 `{PREFIX}-{gate}-{yyyymmdd}` 同构，PREFIX := batch_dir）。
3. `argv = [sys.executable, str(specRoot/script), *flags, *batch_md_files]`（批次四文档由 spec_service 机械发现）；`cwd=specRoot`；`env` 注入 `PYTHONIOENCODING=utf-8`、`PYTHONUTF8=1`。
4. `subprocess.run(argv, timeout=timeout_ms/1000, capture_output=True)`；超时用 `_terminate_tree(proc)`（Windows `taskkill /PID /T /F` args 数组；POSIX `os.killpg`）。
5. `cmd_display` 仅用于入流：Windows `subprocess.list2cmdline(argv)`，POSIX `shlex.join(argv)`。
6. 调 `spec_runner.py gate-record --name <key> --session <sid> --exit <code> --cmd <cmd_display> --stdout-tail <tail>` 追加事件（`cmd_gate_record` 可独立建流，无 session_start 前置，spec_runner.py L204-222）；runner 缺失 → `GATE_RUNNER_MISSING`，但门禁结果仍返回。
7. `ok = (exit_code == 0)`；`findings` = 输出中包含 `P1/P2/P3` 或 `违规/FAIL/ERROR` 的行（上限 100）；无匹配且失败时取末尾 20 行。
8. 输出 `GateResult`；`durationMs` 用 `time.monotonic()` 计。

`audit` 同样以批次四文档为 files 参数追加到 argv（dc_validator 支持位置 files）；`spec_audit` 的 phase 白名单同 `AUDIT_PHASES`。

#### 低效操作排除

| 潜在低效                  | 排除措施                                                     |
| ------------------------- | ------------------------------------------------------------ |
| 每次 gate 重新解析 README | 映射表编译期常量                                             |
| 拼接 shell 字符串         | 只用 `list2cmdline`/`shlex.join` 生成展示串，执行永远走 argv |
| 捕获无限输出              | stdout/stderr 各截断 8KB；`Popen` 逐块读并保留尾部           |
| 重复 gate 同一步          | 面板/命令侧 5s 缓存；MCP 调用不缓存（Agent 需要真实结果）    |

### 3.5 `evidence.py`

```python
def append(batch_dir: Path, record: dict, lock_timeout: float = 2.0) -> dict: ...
def read(batch_dir: Path, limit: int) -> list[dict]: ...
```

- 路径：`<batch>/evidence/agent-tool.jsonl`；锁文件 `agent-tool.jsonl.lock`。
- `record` 必填：`ts`、`batch`、`step`、`kind`、`tool`、`status`、`summary`；`id` 由 `uuid4().hex[:12]` 生成。
- 脱敏：`(api[_-]?key|token|password|secret)\s*[:=]\s*\S+` → `[REDACTED]`；`summary` 截 500 字；单条序列化上限 64KB。
- 追加：`FileLock(lock, timeout=2)` → `open("a", encoding="utf-8")` → 单行 JSON + `\n` → `flush()` + `os.fsync()`；返回 `{ok, id, path, record}`。
- 失败：抛 `EVIDENCE_WRITE_FAILED`；worker 侧 fallback 到 `orca.storage`（仅保留最近 20 条，不作为真值源）。

### 3.6 `tools.py`

```python
@mcp.tool()
def spec_status(batch: str | None = None, root: str | None = None,
                batches_dir: str | None = None) -> dict: ...

@mcp.tool()
def spec_step(batch: str | None = None, root: str | None = None,
              batches_dir: str | None = None) -> dict: ...

@mcp.tool()
def spec_gate(batch: str | None = None, gate: str = "dc-validator",
              root: str | None = None,
              batches_dir: str | None = None) -> dict: ...

@mcp.tool()
def spec_evidence(batch: str | None = None, limit: int = 20,
                  root: str | None = None,
                  batches_dir: str | None = None) -> list[dict]: ...

@mcp.tool()
def spec_audit(batch: str | None = None, phase: str = "all",
               root: str | None = None,
               batches_dir: str | None = None) -> dict: ...

@mcp.tool()
def spec_record_evidence(summary: str, batch: str | None = None,
                         kind: str = "agent.step", tool: str = "spec_record_evidence",
                         status: str = "ok", files: list[str] | None = None,
                         root: str | None = None,
                         batches_dir: str | None = None) -> dict: ...
```

- 业务失败抛 `ToolError(f"{code}: {message}")`；SDK 转 `is_error=True`（源码 `server.py` L446-L456）。
- `limit` 夹在 `1..100`；`gate`/`phase` 先过白名单（`dc-validator|repo-stats` 与 `AUDIT_PHASES` 四项）；未知键抛 `ToolError`。
- 批次根解析：`batches_dir` 参数 > `SPEC_BATCHES_DIR` env > `<root>/spec`；均经 realpath 存在性检查。
- MCP 侧不读 Orca 设置：`spec_gate` 超时固定 120000ms（与 `gateTimeoutMs` 默认一致）。
- `spec_record_evidence` 只追加 evidence（`ALLOWED` 白名单含 `summary/batch/kind/tool/status/files/root/batches_dir`）；`batch`/`step` 由服务层推导；字段非法抛 `ToolError("MCP_INVALID_INPUT: ...")`；写失败抛 `EVIDENCE_WRITE_FAILED`。用于 Bot/结构化会话等不触发 `agent.tool.after` 的路径。
- 工具不提供写文档、改规则、执行任意脚本。

### 3.7 `mcp_server.py`

```python
mcp = MCPServer("spec-runner", version=__version__, instructions="...")
mcp.middleware.append(StrictArgumentsMiddleware(ALLOWED))
mcp.run("stdio")
```

`StrictArgumentsMiddleware`（约 30 行）：

- 只处理 `ctx.method == "tools/call"`；
- 从 `ctx.params` 取 `name` 与 `arguments`；
- `arguments` 的键必须属于该工具的允许集合，否则 `raise MCPError(-32602, "MCP_INVALID_INPUT: <key>")`；
- 这样既保留 FastMCP 自动生成的干净 schema，又满足 DESIGN「未知字段拒绝」；实测裸 `MCPServer` 会静默忽略多余字段。

### 3.8 `worker/main.mjs`

```js
export default async function activate(orca) {
  const settings = await readSettings(orca)
  const client = createServiceClient(settings)
  let cache = { status: null, at: 0 }

  orca.commands.register('spec.refresh', async () => { ... })
  orca.commands.register('spec.runGate', async () => { ... })
  orca.commands.register('spec.showStatus', async () => { ... })
  orca.panels.handle('spec.status', async () => getStatus())
  orca.hooks.on('agent.prompt.before', async () => { ... })
  orca.hooks.on('agent.tool.after', async (event) => { ... })
  await refresh()
}
```

要点：

- 命令返回字符串时 Orca 原样展示；`spec.showStatus` 返回一行摘要。
- `agent.prompt.before`：`strictGate=false` 直接放行；否则内存缓存 ≤5s 用缓存，否则 `spawn status` 预算 1500ms（对齐 DESIGN §3.4，留 Orca 2s 预算余量）；只有 `gate.status=="failed"` 且 `runAt` ≤30s 才 `{deny}`；超时/异常一律放行并 `orca.log`。deny 判定优先用缓存（首个 await 前完成）；spawn 路径存在「host 已放行」竞态，属 fail-open 既定语义（plugin-host-api.md L408）。
- `agent.tool.after`：观察型，不阻塞；`spawn append-evidence` 预算 2s；失败写 `orca.storage` fallback。
- 便携 config：`writeWorkflowConfig` 写 `specRoot`/`batchesDir`/`activeBatch`/`strictGate`；activate 时若 `specRoot` 非空先写一次（失败 `orca.log`，不阻塞），`spec.configure` 后重写；MCP `SpecStatus.strict` 读该 `strictGate`。
- `statusBar.update('spec-step', { text, tone, tooltip })`；`tone` 由 gate 状态映射。
- `orca.log` 只输出错误码与耗时，不输出文档正文。

### 3.9 `worker/spec-service-client.mjs`

```js
export function createServiceClient({ pythonPath, specRoot, batchesDir, timeoutMs }) {
  return {
    status(batch) { return run(['status', '--json', ...]) },
    gate(name, batch) { return run(['gate', '--name', name, '--json', ...]) },
    append(record) { return run(['append-evidence', '--stdin'], JSON.stringify(record)) },
    audit(phase, batch) { ... }
  }
}
```

- `resolvePython(pythonPath)` 实现 I-12 发现链：显式 `pythonPath` → `python` → `python3` → Windows 追加 `py -3`（`spawnSync --version` 探针，3s 超时）；全部失败 → `PYTHON_MISSING`。
- `spawn(python.command, [...python.prefix, '-m', 'spec_workflow_mcp', ...args], { cwd: specRoot, env, windowsHide: true })`；禁止 `shell:true`。
- `batchesDir` 设置非空时，所有调用追加 `--batches-dir <path>`；`specRoot` 非默认时追加 `--root <path>`。
- 超时：`setTimeout` + `child.kill()`；stdout/stderr 各保留 8KB 尾部。
- 非 0 退出：解析 **stderr** 的 `{code,message}`；解析失败保留原始 stderr tail 并映射 `PYTHON_EXIT_NONZERO`（空 catch 豁免①，DESIGN §7）。
- `PYTHON_PACKAGE_MISSING`：stderr 含 `No module named spec_workflow_mcp` 时映射，提示安装命令。

### 3.10 `src/panel.tsx`

- 只读：batch / step / gate / evidenceCount / warnings。
- 加载时 `orca.plugin.request('spec.status')`；刷新按钮请求 `spec.refresh`。
- 不提供文档编辑、不直接跑 Python；无数据时显示设置入口说明。
- 使用 Orca components 与 `docs/STYLEGUIDE.md` 令牌，不自定义颜色/字号。

### 3.11 清单与打包

`orca-plugin.template.json` 关键段：

```json
{
  "manifestVersion": 2,
  "execution": "trusted-worker",
  "engines": { "orca": ">=1.4.276" },
  "pluginApi": 1,
  "main": "worker/main.mjs",
  "capabilities": [{ "kind": "settings:own" }, { "kind": "storage:own" }],
  "contributes": {
    "panels": [
      { "id": "console", "title": "Spec Console", "entry": "src/panel.tsx", "ui": "components" }
    ],
    "commands": [
      { "id": "spec.refresh", "title": "Spec: Refresh" },
      { "id": "spec.runGate", "title": "Spec: Run Gate" },
      { "id": "spec.showStatus", "title": "Spec: Show Status" }
    ],
    "statusBarItems": [{ "id": "spec-step", "text": "Spec: —", "command": "spec.showStatus" }],
    "hooks": [
      { "event": "agent.prompt.before", "onError": "pass" },
      { "event": "agent.tool.after" }
    ],
    "settings": [
      { "key": "specRoot", "title": "Spec root", "type": "string", "default": "" },
      {
        "key": "batchesDir",
        "title": "Batches dir",
        "type": "string",
        "default": "",
        "description": "批次根目录；空 = <specRoot>/spec"
      },
      { "key": "pythonPath", "title": "Python", "type": "string", "default": "python" },
      { "key": "activeBatch", "title": "Active batch", "type": "string", "default": "" },
      { "key": "strictGate", "title": "Strict gate", "type": "boolean", "default": false },
      {
        "key": "gateTimeoutMs",
        "title": "Gate timeout (ms)",
        "type": "integer",
        "default": 120000,
        "minimum": 5000,
        "maximum": 600000
      }
    ],
    "mcpServers": [
      { "name": "spec-runner", "command": "__PYTHON__", "args": ["-m", "spec_workflow_mcp"] }
    ]
  }
}
```

`scripts/prepare-manifest.mjs`：

- `node impl/scripts/prepare-manifest.mjs [--python <abs>]`；
- 读模板，替换 `__PYTHON__`，写 `orca-plugin.json`；
- 不传 `--python` 时写 `"python"`；幂等；不写任何密钥。

安装：

```bash
python -m pip install -e d:\orca-main\impl\mcp
node d:\orca-main\impl\scripts\prepare-manifest.mjs --python <python-with-package>
orca plugin validate d:\orca-main\impl\plugin --json
```

---

## 4. 接口实施

### 4.1 Python 服务 API

```python
@dataclass(frozen=True)
class SpecStatus:
    schemaVersion: int
    root: str
    batch: str
    batchDir: str
    step: int
    stepName: str
    gate: GateReading
    strict: bool
    evidenceCount: int
    warnings: list[str]
    updatedAt: str
```

`GateResult` / `EvidenceRecord` 字段与 DESIGN §6.2/§6.3 一致；新增可选 `runAt`、`batchDir`。`SpecStatus.strict` 来自便携 config `strictGate`（`paths.strict_gate()`）。

### 4.2 CLI

```text
python -m spec_workflow_mcp serve
python -m spec_workflow_mcp status [--root R] [--batches-dir D] [--batch B] [--active A] [--json]
python -m spec_workflow_mcp step [...]
python -m spec_workflow_mcp gate --name G [--timeout-ms N] [...] [--json]
python -m spec_workflow_mcp evidence [--limit N] [...] [--json]
python -m spec_workflow_mcp audit [--phase all|structure|reuse|namespace] [...] [--json]
python -m spec_workflow_mcp append-evidence --stdin [...]
```

- `serve` 是默认子命令（无参数时等价）；`__main__` 仅在 serve 路径惰性导入 `mcp_server`，CLI 子命令不加载 MCP SDK（Windows 下每次 spawn 约省 1s，PERF-5 收尾）；
- `status/step/gate/evidence/audit/append-evidence` 均可带 `--root` 与 `--batches-dir`；
- 所有命令 stdout 只输出 JSON（`--json`）或人类摘要；错误写 stderr 并 exit 2；
- `append-evidence` 从 stdin 读单条 JSON，避免命令行长度与转义问题。

### 4.3 MCP 工具

与 §3.6 一致；`spec_gate` 的 `gate` 只接受 `dc-validator|repo-stats`，`spec_audit` 的 `phase` 只接受四项白名单；`root` 覆盖 specRoot、`batches_dir` 覆盖批次根，均走 realpath 存在性/包含检查；MCP 侧超时固定 120000ms。

### 4.4 Worker 命令与 hook

| 类型          | ID/事件                                             | 行为                                                                                                    |
| ------------- | --------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| Command       | `spec.refresh`                                      | 重新发现 batch，刷新缓存与状态栏，返回摘要                                                              |
| Command       | `spec.runGate`                                      | 跑当前批量 + `dc-validator`，返回 `GateResult` 摘要                                                     |
| Command       | `spec.showStatus`                                   | 返回一行 `Spec: <batch> / Step <n> / gate <status>`                                                     |
| Panel request | `spec.status`                                       | 返回 `SpecStatus` JSON                                                                                  |
| Panel request | `spec.configure`                                    | 写入 `specRoot`/`batchesDir`/`pythonPath`/`activeBatch`/`strictGate`/`gateTimeoutMs` 并刷新；真机验收用 |
| Panel request | `spec.refresh` / `spec.runGate` / `spec.showStatus` | 与同名命令共享实现，供 `dev request` 验收                                                               |
| Hook          | `agent.prompt.before`                               | §3.8 规则 allow/deny                                                                                    |
| Hook          | `agent.tool.after`                                  | 追加 evidence，失败 fallback                                                                            |

> DESIGN §4.1 的 `spec.openConsole` 在 Orca Host API 无 `panels.open`，无法由命令打开面板；实施改为 `spec.showStatus`，面板由用户在 Plugins/面板 UI 打开。该偏差在 Step 8 回写 DESIGN。

### 4.5 清单

字段与 §3.11 一致；`mcpServers` 仅在 `prepare-manifest` 生成后写入绝对 Python 路径；仓库内的 `orca-plugin.json` 默认 `"python"`，便于 dev。

---

## 5. 兼容性

### 5.1 Python 版本

| Python    | 支持 | 说明                  |
| --------- | ---- | --------------------- |
| 3.10      | ✅   | `mcp`/`filelock` 下限 |
| 3.11–3.13 | ✅   | 本机 3.13.5 实测      |
| 3.9       | ❌   | `mcp` 2.x 要求 ≥3.10  |

### 5.2 依赖兼容

| 组合                                                   | 兼容           | 验证                                  |
| ------------------------------------------------------ | -------------- | ------------------------------------- |
| `mcp==2.3.0` + `pydantic 2.13.4` + `jsonschema 4.23.0` | ✅             | `Client`/`MCPServer` 冒烟             |
| `filelock==3.24.3` + Windows 10                        | ✅             | `FileLock` 加解锁                     |
| `filelock==3.24.3` + Linux/macOS                       | ✅（源码锚点） | `_unix.py` `fcntl.flock`；Step 9 实测 |

### 5.3 向后兼容

- Orca `<1.4.276` 不支持 `mcpServers`，清单校验会拒绝；本批不支持。
- `mcp` 1.x 的 `FastMCP` 导入在 2.x 已报错；实施只写 2.x 路径，不提供 1.x 兼容层。
- `filelock` 4.x 未采用；升级需重跑 Windows/POSIX 锁测试。
- `schemaVersion=1` 只增字段，不删不改语义。

---

## 6. 错误处理实施

| 错误场景（DESIGN §7）    | 异常类型                         | 处理代码                                                                      | 测试                                  |
| ------------------------ | -------------------------------- | ----------------------------------------------------------------------------- | ------------------------------------- |
| `SPEC_ROOT_MISSING`      | `SpecError`                      | `paths.resolve_root`                                                          | `test_paths.py`                       |
| `PYTHON_MISSING`         | `SpecError`                      | `spec-service-client` spawn error                                             | `worker.test.mjs`                     |
| `PYTHON_PACKAGE_MISSING` | `SpecError`                      | stderr 匹配 `No module named spec_workflow_mcp`                               | `worker.test.mjs`                     |
| `PYTHON_EXIT_NONZERO`    | `SpecError`                      | 非 0 且 stdout 无结构化错误 → stderr 尾部                                     | `worker.test.mjs`                     |
| `GATE_TIMEOUT`           | `SpecError`                      | `runner._run` 超时 + `_terminate_tree`                                        | `test_gate.py`                        |
| `GATE_PARSE_ERROR`       | `ServiceError`                   | worker 客户端：Python stdout 非 JSON（`spec-service-client.mjs`）；MCP 侧不抛 | `worker.test.mjs`                     |
| `GATE_EXIT_NONZERO`      | 正常返回                         | `ok=false` + findings                                                         | `test_gate.py`                        |
| `GATE_RUNNER_MISSING`    | `SpecError`                      | runner 不存在；结果仍返回                                                     | `test_gate.py`                        |
| `EVIDENCE_WRITE_FAILED`  | `SpecError`                      | `evidence.append` 捕获后抛                                                    | `test_evidence.py`                    |
| `EVIDENCE_READ_FAILED`   | `SpecError`                      | `evidence.read_report` OSError；坏行跳过并在 status warnings 报数             | `test_evidence.py` / `test_status.py` |
| `AUDIT_FAILED`           | `SpecError`                      | `runner.audit` 非 0 或解析失败                                                | `test_gate.py`                        |
| `HOOK_TIMEOUT`           | 无异常                           | hook 预算 1500ms，超时 allow + log                                            | `worker.test.mjs`                     |
| `MCP_INVALID_INPUT`      | `MCPError(-32602)` / `ToolError` | 严格参数 middleware / 工具白名单                                              | `test_mcp_protocol.py`                |
| `MCP_OUTPUT_TOO_LARGE`   | 正常返回                         | 截断 + `truncated=true`                                                       | `test_evidence.py`                    |
| `BATCH_NOT_FOUND`        | `SpecError`                      | `paths.resolve_batch`                                                         | `test_paths.py`                       |
| `BATCH_AMBIGUOUS`        | `SpecError`                      | `P-001` 匹配多个目录                                                          | `test_paths.py`                       |

原则：所有异常带错误码；不允许空 catch；MCP 侧 `ToolError` → `is_error=true`，不抛裸栈。

---

## 7. 不变式实施

| 不变式（DESIGN §8）                                 | 实施位置                                       | 验证方式                        |
| --------------------------------------------------- | ---------------------------------------------- | ------------------------------- |
| I-1 真值源                                          | 全部读写只走 `spec_service`；无流程 DB         | 代码审查 + `git diff` 无 `src/` |
| I-2 零核心改动                                      | `impl/` 独立目录                               | `git diff --stat src/` 为空     |
| I-3 禁止 shell 拼接                                 | `runner.py`/`spec-service-client` 只用 argv    | 单测断言无 `shell=True`         |
| I-4 realpath 包含（归属根 = batchesDir / specRoot） | `paths.py`                                     | 穿越/绝对路径/设备名单测        |
| I-5 固定子命令                                      | `GATES`/`AUDIT_PHASES` 白名单                  | 未知 gate/phase 单测            |
| I-6 失败不得 ok=true                                | `runner.gate`/`audit`                          | 非 0/超时/解析失败单测          |
| I-7 hook fail-open                                  | 清单 `onError:"pass"` + handler 预算           | 真机 `plugin dev emit` + 日志   |
| I-8 evidence 只追加                                 | `evidence.append` + `FileLock`                 | 并发追加单测                    |
| I-9 版本门禁                                        | 清单 `engines`/`pluginApi`                     | `plugin validate`               |
| I-10 卸载不删真值源                                 | 插件不写文档；fallback 只在插件存储            | 审查 + 卸载演练                 |
| I-11 输出上限                                       | tails 8KB / record 64KB / panel 50             | 截断单测                        |
| I-12 跨平台 Python                                  | 发现链 `pythonPath → python → python3 → py -3` | Windows 实测 + POSIX 单测       |

---

## 8. 测试策略

### 8.1 单元测试

> RULE-5 修复后实测：Python **30/30**、Node **6/6**（含发现链、GATE_PARSE_ERROR、64KB 对抗、limit 夹紧、穿越向量、坏行报数回归）。

| 模块           | 测试文件               | 覆盖                                                      | 覆盖率目标 |
| -------------- | ---------------------- | --------------------------------------------------------- | ---------- |
| `paths`        | `test_paths.py`        | root/batchesDir/batch/穿越/歧义                           | 90%        |
| `spec_service` | `test_status.py`       | step 解析、gate 读数（含 session 命名前缀闭环）、warnings | 85%        |
| `runner`       | `test_gate.py`         | 白名单、超时、非 0、runner 缺失、命令装配（含批次 files） | 85%        |
| `evidence`     | `test_evidence.py`     | 并发追加、坏行、64KB 截断、脱敏                           | 90%        |
| `tools`        | `test_tools.py`        | 六个工具正常/错误路径（含显式 evidence 追加与非法字段）   | 85%        |
| MCP 协议       | `test_mcp_protocol.py` | initialize/list_tools/call_tool/未知字段/未知工具         | 80%        |
| worker         | `test/worker.test.mjs` | 命令注册、hook deny/allow、缓存、fallback、错误码映射     | 80%        |

### 8.2 集成测试

- 启动真实 `python -m spec_workflow_mcp serve`，用 `mcp.Client` 完成 `initialize → tools/list → call_tool`（已冒烟）。
- 用临时 fixture Spec root（`SPEC_PROCESS.md` + `spec/p001-demo/`）跑 status/gate/audit/evidence 全链。
- 用假 runner（临时 `spec_runner.py`）验证 `gate-record` 入流；真实 runner 用 `F:\Spec_Workflow`。
- gate 入流闭环回归：`gate-record` 写入 `<batch_dir>-<gate>-<yyyymmdd>.jsonl` 后，`status` 按前缀读到该 gate 事件（F-I1-2 回归项）。

### 8.3 真机 E2E（Step 9）

```bash
orca plugin validate d:\orca-main\impl\plugin --json
orca plugin check d:\orca-main\impl\plugin --json
orca plugin dev load d:\orca-main\impl\plugin --json
orca mcp list --json
orca mcp connect <id> --agent claude --outside-workspace
orca plugin logs local.spec-workflow --json
```

判据：`valid=true`、面板 0 issues、插件 `running`、`spec-runner` 出现、initialize 成功、hook deny/allow 日志符合预期。所有 E1 读数注明所用 root/fixture（§2.2 冒烟 root 为本地临时 fixture；本步复跑自管理配置 `specRoot=F:\Spec_Workflow`、`batchesDir=D:\orca-main\spec` 并记录）。

---

## 9. 幻觉抑制审查（Step 6 Review）

### 9.1 依赖版本验证

- [x] 所有依赖版本已查询 PyPI 确认存在（`pip index versions mcp/filelock`；E1）
- [x] 无虚构的库或函数（`MCPServer`/`ToolError`/`FileLock` 均本机导入并冒烟）
- [x] 版本兼容性已验证（`mcp 2.3.0` + Python 3.13；`filelock 3.24.3` Windows）

### 9.2 接口签名验证

- [x] 接口签名与 DESIGN §4 一致；差异已登记（包布局、新增错误码、`spec.openConsole`）
- [x] 所有签名可实现（无不可能的类型组合）

### 9.3 实施与设计对齐

- [x] 每个模块对应 DESIGN §3.2 的一个模块（`impl/mcp` 收敛为包）
- [x] 每个接口对应 DESIGN §4 的一个接口（`spec.openConsole` 改为 `spec.showStatus`）
- [x] 无设计未覆盖的实施（新增错误码与 middleware 为已登记偏差）

**已登记偏差（回写状态）**：

| ID     | 偏差                                                                                              | 原因                                                                                                    | 回写状态                                  |
| ------ | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- | ----------------------------------------- |
| DEV-1  | `spec.openConsole` → `spec.showStatus`                                                            | Orca Host API 无 `panels.open`，命令不能打开插件面板                                                    | 已回写（DESIGN v1.4 §4.1）                |
| DEV-2  | `impl/mcp/*.py` → `impl/mcp/spec_workflow_mcp/*.py`                                               | 用 `python -m` 启动，避免 mcpServers 绝对路径                                                           | 已回写（DESIGN v1.4 §3.2）                |
| DEV-3  | batch 发现用文档 mtime，不用每 batch `PROGRESS.md`                                                | Spec_Workflow 的 `PROGRESS.md` 是仓库级 `docs/PROGRESS.md`                                              | 已回写（DESIGN v1.4 D-9）                 |
| DEV-4  | 新增 `PYTHON_PACKAGE_MISSING` / `PYTHON_EXIT_NONZERO` / `GATE_RUNNER_MISSING` / `BATCH_AMBIGUOUS` | 部署形态与进程错误需要可区分错误码                                                                      | 已回写（DESIGN v1.4 §7）                  |
| DEV-5  | `mcpServers` 用 `python -m spec_workflow_mcp` + 一次性 `pip install`                              | Orca 原样写 args，不做插件根解析（U-9）                                                                 | 已回写（DESIGN v1.4 §4.3/U-9）            |
| DEV-6  | 单根 → 双根：新增 `batchesDir`（批次归属根），gate files = 批次四文档，console-gen 移出 GATES     | 单根模型无法表达「工具在框架仓、批次文档在外部仓」的自管理（REVIEW-I1 F-I1-1）                          | 已回写（DESIGN v1.5 §4.1/§4.3/I-4/§10.1） |
| DEV-7  | worker client 物理路径 `worker/`（非 `src/worker/`）                                              | worker 模块与 `main.mjs` 同目录更自然                                                                   | 已回写（DESIGN v1.5 §3.2）                |
| DEV-8  | capabilities 去掉 `agent:read`                                                                    | hooks 无需能力（plugin-host-api.md L408）                                                               | 已回写（DESIGN v1.5 §4.1 注记/§10.1）     |
| DEV-9  | 坏行不抛码：跳过 + `SpecStatus.warnings` 报数 `evidence_bad_lines=N`                              | 「返回已读部分+错误码」对坏行过强；报数即可不伪造                                                       | 已回写（DESIGN v1.6 §7）                  |
| DEV-10 | `GATE_PARSE_ERROR` 仅 worker 客户端侧（Python stdout 非 JSON）                                    | Python 服务自身输出恒为 JSON；该码不可能来自 MCP 侧                                                     | 已回写（DESIGN v1.6 §4.2）                |
| DEV-11 | §7 补 `GATE_UNKNOWN` / `GATE_RECORD_FAILED` / `PYTHON_TIMEOUT`                                    | 实现期新增码未入设计表                                                                                  | 已回写（DESIGN v1.6 §7）                  |
| DEV-12 | 新增 `spec_record_evidence` MCP 工具（第 6 个工具）                                               | Bot/结构化会话删除 `ORCA_PANE_KEY`，`agent.tool.after` 不触发；需显式证据写入通道（P-003 §14.3 选项 A） | 已回写（DESIGN v1.7 §1.2/§1.3/§4.2）      |
| DEV-13 | `SpecStatus.strict` 改读便携 config `strictGate`（worker 写入）                                   | 原硬编码 false 不反映 worker 设置（P-003 §14.4）                                                        | 已回写（DESIGN v1.7 §4.3/§6.1）           |

### 9.4 低效操作排除

- [x] 无 O(n²) 可优化为 O(n log n) 的操作
- [x] 无不必要的 I/O（只读文档头部、session 尾部、evidence 流式计数）
- [x] 无重复计算（root/batch 5s 缓存）

---

## 10. 实施步骤

### Step 1：包骨架与依赖

- 文件：`impl/mcp/pyproject.toml`、`spec_workflow_mcp/__init__.py`
- 内容：包元数据、`mcp==2.3.0`、`filelock==3.24.3`
- 测试：`python -m pip install -e impl/mcp`；`python -c "import spec_workflow_mcp"`

### Step 2：路径与错误

- 文件：`paths.py`、`errors.py`、`test_paths.py`
- 内容：root/batch/realpath/设备名/白名单
- 测试：穿越、绝对路径、`P-001` 歧义

### Step 3：状态与 step

- 文件：`spec_service.py`、`test_status.py`
- 内容：batch 发现、step 解析、gate 读数、warnings
- 测试：fixture root 的 5 种 step 场景

### Step 4：证据

- 文件：`evidence.py`、`test_evidence.py`
- 内容：filelock 追加、脱敏、64KB 截断、坏行
- 测试：20 进程并发追加零丢失

### Step 5：门禁与审计

- 文件：`runner.py`、`test_gate.py`
- 内容：固定表、超时、`gate-record`、findings
- 测试：假 runner + 真实 runner

### Step 6：MCP server 与工具

- 文件：`mcp_server.py`、`tools.py`、`test_mcp_protocol.py`
- 内容：`MCPServer`、严格参数 middleware、`ToolError`
- 测试：stdio 协议冒烟、未知字段拒绝

### Step 7：Worker 与客户端

- 文件：`worker/main.mjs`、`worker/spec-service-client.mjs`、`test/worker.test.mjs`
- 内容：commands/hooks/statusBar/panel request
- 测试：mock `orca`、超时、fallback

### Step 8：面板

- 文件：`src/panel.tsx`、`src/protocol.ts`
- 内容：只读渲染、刷新按钮
- 测试：`orca plugin check`

### Step 9：清单与打包

- 文件：`orca-plugin.template.json`、`prepare-manifest.mjs`、`schemas/*.schema.json`
- 内容：capabilities、hooks、mcpServers、settings；从 §4.1/DESIGN §6 派生三个 JSON Schema 文档（运行时不加载）
- 测试：`plugin validate` + `plugin check`

### Step 10：真机验证

- 内容：v1.4.299 安装版加载、MCP connect、hook emit
- 测试：§8.3 命令全部通过

### Step 11：文档与回退

- 文件：`impl/docs/USAGE.md`
- 内容：安装、配置、排障、卸载
- 回退：删除 `impl/`、卸载插件、`pip uninstall spec_workflow_mcp`；Spec root 不变

---

## 11. 外部复用证据（P-187 / DC6）

### 11.1 外部方案扫描

| 仓库/包                                         | 版本或 commit                        | 许可证                        | 维护状态 | 成熟度证据                                 | 适配度 |
| ----------------------------------------------- | ------------------------------------ | ----------------------------- | -------- | ------------------------------------------ | ------ |
| `modelcontextprotocol/python-sdk`（PyPI `mcp`） | `2.3.0`（release 2026-10-02）        | MIT                           | active   | 官方 SDK；PyPI 连续发布至 2.3.0；本机安装  | 高     |
| `jlowin/fastmcp`（PyPI `fastmcp`）              | `4.2.7`                              | Apache-2.0（PyPI classifier） | active   | 独立 FastMCP 发行版；PyPI 连续发布         | 中     |
| `tox-dev/filelock`（PyPI `filelock`）           | `3.24.3`（latest 4.4.1, 2026-12-09） | MIT                           | active   | pip/virtualenv 生态广泛使用；PyPI 连续发布 | 高     |

> `filelock` 单候选说明：本批只需要跨平台文件锁；`filelock` 已覆盖 Windows `msvcrt` 与 POSIX `fcntl`，再引入 `portalocker` 属重复依赖，故不列第二候选。

### 11.2 算法/源码级锚点

- `modelcontextprotocol/python-sdk@v2.3.0` `mcp/server/mcpserver/server.py#L157`：`class MCPServer`；`#L669` `def tool(...)`；`#L404` `def run(transport='stdio')`；`#L516` `async def list_tools`；`#L533` `async def call_tool`。
- 同仓 `mcp/server/mcpserver/server.py#L446-L456`：捕获 `ToolError` → `CallToolResult(is_error=True)`；`mcp/server/mcpserver/exceptions.py#L43` `class ToolError`。
- 同仓 `mcp/server/stdio.py#L162`：`async def stdio_server(stdin=None, stdout=None)`；stdout 单写者、行分隔 JSON-RPC。
- 同仓 `mcp/server/context.py#L146-L176`：`ServerMiddleware` 在参数校验前运行，可读 `ctx.method`/`ctx.params`；本批用它在 `tools/call` 上拒绝未知字段。
- `tox-dev/filelock@3.24.3` `filelock/_windows.py#L48` `class WindowsFileLock`；`#L72` `msvcrt.locking(fd, LK_NBLCK, 1)`；`filelock/_unix.py#L18` `class UnixFileLock`；`#L70` `fcntl.flock(fd, LOCK_EX|LOCK_NB)`。
- `F:\Spec_Workflow\tools\spec_runner\spec_runner.py#L27` `VERSION = "1.11.1"`；`#L962-L967` `gate --name/--cmd/--session/--cwd`；`#L968-L974` `gate-record`。
- `F:\Spec_Workflow\scripts\dc_validator.py#L706-L717`：`--check-all/--check-frontmatter/--check-links/--check-reuse`；实测 `--check-links` 输出 `DC 契约校验通过：242 文件，0 结果，0 违规`（E1）。
- Orca `docs/reference/plugin-host-api.md#L408`：hook 处理器超过 **2 s** 视为通过；`#L420`：`agent.tool.after` 字段 `{agent, workspaceId, terminalId?, tool, input, callId?, output?}`；`#L202-L208`：`statusBar.update` 签名。
- Orca `docs/reference/plugin-manifest.md#L102`：`onError` 取 `pass`（默认）或 `deny`；`#L47/L205`：`settings:own`。
- Orca `src/main/plugins/contributions/plugin-mcp-server-sync.ts#L43-L47`：插件 MCP server 的 `command/args/env` **原样**写入 host 列表，不做插件根解析 → 必须用 `python -m` 或生成绝对路径。
- 复杂度：`MCPServer` 工具分发 O(1)；`FileLock` 加锁/释放 O(1)；`gate` 子进程开销 O(批次文档数)；evidence 追加 O(1)（append + fsync）、读取 O(limit)；status 的 gate 读数只读最近 session 尾部 64KB。

### 11.3 复用决策

决策: Adopt `mcp==2.3.0`（官方 Python MCP SDK）。

决策: Adopt `filelock==3.24.3`（跨平台文件锁）。

被拒候选: `fastmcp 4.2.7` —— 拒绝理由：官方 `mcp` 已内置 `MCPServer`，再引入独立 FastMCP 只增加一层依赖与版本耦合；代价：放弃其少量便捷封装，工具 schema 用 SDK 自带生成。

被拒候选: `portalocker 4.4.2` —— 拒绝理由：与 `filelock` 功能重叠，第二把锁增加平台差异面；代价：不采用其 `Lock` 超时回调等附加 API。

被拒候选: Build（stdlib JSON-RPC / `msvcrt` 手写锁）—— 拒绝理由：手写协议违反「不重复造轮子」，且 Windows/POSIX 双实现易漂移；代价：无。

### 11.4 集成与回退

- 版本 pin：`mcp==2.3.0`、`filelock==3.24.3`；`pyproject.toml` 与 `requirements.lock` 双写。
- API 映射：`mcp.server.mcpserver.MCPServer` ↔ 官方 2.x； `filelock.FileLock` ↔ 3.x；不使用 1.x `FastMCP`。
- 适配层边界：`mcp_server.py` 只做协议/参数守卫；`runner.py` 只做 Spec 工具调用；业务不泄漏到 SDK。
- 失败回退：MCP 启动失败 → Agent 看不到工具，插件 worker 仍可命令/面板工作；`filelock` 写失败 → evidence fallback 插件存储；`spec_runner` 缺失 → 门禁结果仍返回 + `GATE_RUNNER_MISSING`。
- 升级路径：`mcp` 2.x → 3.x 需重跑 `initialize/tools/list/call` 冒烟与 `ToolError` 映射；`filelock` 3.x → 4.x 需重跑 Windows/POSIX 锁测试。
- 安全/许可证：两包均 MIT；不引入 GPL/AGPL；不把密钥写入清单 `env`。

### 11.5 验证锚点

- 上游测试：`mcp` 官方仓库自带协议测试；本批未在本地执行其全量测试，采用协议级 golden vector 冒烟（`initialize → tools/list → call_tool`，E2，读数见 §2.2）。
- `filelock`：上游 Windows/POSIX 锁测试未本地执行；本批执行 Windows 加解锁冒烟（E2），POSIX 走源码锚点 + Step 9 实测。
- 无 Fork、无上游补丁，故无补丁清单与回馈计划。

---

**Review 签字**: _________ 日期: _________

---
id: p005-evidence-mapper-DESIGN
type: design
version: 1.0
status: verified
date: 2027-01-01
depends: [p005-evidence-mapper-RESEARCH v1.0, SPEC-PROCESS v1.8.2]
upstream: null
---

# P-005 设计：RPC 产物 → Spec evidence 转换器

> **Feature**: RPC `agent-out/<ts>/.agent-run.json` → Spec evidence 映射（`kind: cluster.task`）
> **创建日期**: 2027-01-01
> **状态**: verified（Step 3-4 完成；RULE-5 复审已回写）
> **Spec 步骤**: Step 3-4
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.0

---

## 1. 设计目标

1. 新增**纯映射模块** `rpc_evidence.py`：从 `.agent-run.json` 提取 `runId/station/model/digest/status/summary/files`，产出 `kind: cluster.task` 的 evidence 记录。
2. 新增**锁内幂等追加** `evidence.append_unique`：同一 `runId` 在 `agent-tool.jsonl` 至多一条 `cluster.task`，重复导入返回既有记录且不新增行。
3. 新增 **MCP 工具** `spec_import_rpc_evidence` 与 **CLI** `import-rpc-evidence`，并在 `EVIDENCE_KINDS` 加入 `cluster.task`，使 `spec_evidence` 可直接读取并行分片。
4. 保持既有证据链路与 Orca 核心边界：不改 `evidence.append` 语义、不改 `src/`、不新增第三方依赖。

---

## 2. 设计依据

### 2.1 调研结论

| 调研发现                                              | 设计决策                                                                           | 引用               |
| ----------------------------------------------------- | ---------------------------------------------------------------------------------- | ------------------ |
| `evidence.append` 透传附加字段，schema 需同步列新字段 | 记录附加 `runId/station/model/digest`，schema 增四个可选属性                       | RESEARCH §3.1/§4.1 |
| 顶层无 station；`loaded_snapshot.station` 仅 3/7      | station 优先级 `loaded_snapshot → egress_pick.route_station → --station → unknown` | RESEARCH §3.2/§4.1 |
| PowerShell 写出 UTF-8 BOM                             | `read_run` 以 `utf-8-sig` 解码                                                     | RESEARCH §3.2/§4.1 |
| 重复导入会重复计数；扫描+追加存在竞态                 | `append_unique` 在 FileLock 内完成「读-判重-写」                                   | RESEARCH §4.1/§6.3 |
| 批量样本中存在 failed/timeout/坏 JSON 风险            | 单 run 失败进 `errors` 继续；`ok = not errors`                                     | RESEARCH §3.2/§6.2 |
| 既有 MCP 白名单/错误码/CLI 模式                       | 复用 `SpecError` + `ALLOWED` + `_call` + argparse 子命令                           | RESEARCH §3.1      |

### 2.2 相关 ADR

| ADR                                                          | 关系                                             |
| ------------------------------------------------------------ | ------------------------------------------------ |
| `F:\Spec_Workflow\adr\ADR-0007-unified-document-contract.md` | DC1-DC6 文档契约；本批四文档遵循                 |
| `F:\Spec_Workflow\adr\ADR-0012`                              | E1 可复算变体；本批验收读数遵循                  |
| P-001 不变式 I-2（不改 Orca 核心）                           | 本批变更仅限 `examples/plugins/spec-workflow/**` |

**ADR-0010 三问（新增面：`rpc_evidence.py`、`spec_import_rpc_evidence`、`import-rpc-evidence`）**：

1. **放哪层**：Layer-1（插件 MCP 包与 CLI），不进入 Orca 核心，不改 `src/`。
2. **激活条件**：仅当显式调用 MCP 工具 `spec_import_rpc_evidence` 或 CLI `import-rpc-evidence` 时执行；不挂在 `spec_status`/`spec_evidence` 读路径上。
3. **未激活副作用 = 0**：不调用时无文件写入、无网络、无进程；既有工具/worker 行为不变。

判定：三问通过。

### 2.3 职责边界

| 组件                                       | 负责                                                             | 不负责                                       |
| ------------------------------------------ | ---------------------------------------------------------------- | -------------------------------------------- |
| `rpc_evidence.py`                          | 发现 run、读 `.agent-run.json`、字段映射/校验、station 优先级    | 不写文件、不解析 batch、不统计 evidenceCount |
| `evidence.py`（`append_unique`）           | 锁内判重 + 追加一行；复用既有脱敏/截断/64KB 校验                 | 不解释业务字段、不读业务语义                 |
| `spec_service.py`（`import_rpc_evidence`） | 解析 batch/step、遍历 run、调用映射与幂等追加、汇总结果与 errors | 不做 JSON 解析细节、不决定 station 优先级    |
| `tools.py` / `__main__.py`                 | 暴露 MCP 工具与 CLI 子命令；参数白名单                           | 不含业务逻辑                                 |
| `evidence-record.schema.json`              | 文档化记录字段（增 `runId/station/model/digest`）                | 运行时不加载                                 |

---

## 3. 架构设计

### 3.1 整体架构

```text
RPC agent-out/<ts>/.agent-run.json
        │  (utf-8-sig JSON)
        ▼
rpc_evidence.discover_runs(path) ──► [run_dir, ...]（按名排序）
        │
        ▼
rpc_evidence.map_run(run_dir, batch, step, station?) ──► record(cluster.task)
        │
        ▼
spec_service.import_rpc_evidence(...)
        │  evidence.append_unique(batch_dir, record, key="runId", value=runId)
        ▼
<batch>/evidence/agent-tool.jsonl ──► spec_evidence / spec_status / spec_status.evidenceCount
```

### 3.2 模块划分

| 模块                                | 职责                                                                | 输入                                            | 输出                                              | 依赖                                |
| ----------------------------------- | ------------------------------------------------------------------- | ----------------------------------------------- | ------------------------------------------------- | ----------------------------------- |
| `rpc_evidence.py`（新）             | run 发现、读取、映射、station 优先级、artifacts 列表                | `path` / `run_dir`、`batch`、`step`、`station?` | evidence record dict / `list[Path]` / `SpecError` | stdlib、`errors`                    |
| `evidence.py`（改）                 | `append_unique` 锁内判重追加；`_prepare/_write/_find_existing` 复用 | `batch_dir`、`record`、`key`、`value`           | `{ok,id,path,record,duplicate}`                   | `filelock`                          |
| `spec_service.py`（改）             | `EVIDENCE_KINDS` 加 `cluster.task`；编排导入与汇总                  | `root/batch/active/path/station/batches_dir`    | 导入汇总 dict / `SpecError`                       | `paths`、`evidence`、`rpc_evidence` |
| `tools.py`（改）                    | `spec_import_rpc_evidence` 工具 + `ALLOWED` 白名单                  | 工具参数                                        | `dict` / `ToolError`                              | `spec_service`                      |
| `__main__.py`（改）                 | `import-rpc-evidence` 子命令                                        | `--path/--station/--batch/...`                  | stdout JSON / exit code                           | `spec_service`                      |
| `evidence-record.schema.json`（改） | 文档化新增可选字段                                                  | —                                               | JSON Schema                                       | —                                   |

### 3.3 数据流

1. 调用方给出 `path`（单 run 目录、`agent-out` 父目录或 `.agent-run.json` 文件）。
2. `discover_runs(path)` 解析为 run 目录列表：文件仅接受 `.agent-run.json`；目录自身含 `.agent-run.json` 即单 run；否则取直接子目录中含 `.agent-run.json` 者并按目录名排序；无结果抛 `RPC_RUN_NOT_FOUND`。
3. 对每个 run：`map_run` 读取 `.agent-run.json`（≤512KB、`utf-8-sig`），校验 `status/model/content_digest`，按规则生成记录。
4. `append_unique` 以 `runId` 为键在锁内判重：已存在 → 返回 `duplicate: true`（不写行）；不存在 → 追加一行。
5. 汇总返回 `imported/skipped/failed/evidenceCount/records/errors`；单 run `SpecError` 记入 `errors` 并继续后续 run。

### 3.4 控制流

- 读路径（`spec_evidence`/`spec_status`）保持只读，不触发导入。
- 写路径仅在 `import_rpc_evidence` 内发生，且每 run 一次 `append_unique`。
- CLI 与 MCP 工具均委托 `spec_service.import_rpc_evidence`，无重复逻辑。

---

## 4. 接口定义

### 4.1 `rpc_evidence.py`

```python
KIND = "cluster.task"
TOOL = "rpc.agent-cli"
RUN_FILE = ".agent-run.json"
MAX_RUN_BYTES = 512 * 1024
MAX_STATION = 32

def discover_runs(path: Path) -> list[Path]: ...

def read_run(run_dir: Path) -> dict[str, Any]: ...

def map_run(
    run_dir: Path, *, batch: str, step: int, station: str | None = None
) -> dict[str, Any]: ...
```

### 4.2 `evidence.py`

```python
def append_unique(
    batch_dir: Path, record: dict[str, Any], *, key: str, value: str
) -> dict[str, Any]: ...
```

返回 `{ok, id, path, record, duplicate}`；重复时 `id/record` 为既有行，`duplicate: true`。

### 4.3 `spec_service.py`

```python
EVIDENCE_KINDS = {"agent.step", "agent.note", "gate", "audit", "tool.after", "cluster.task"}

def import_rpc_evidence(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    path: str = "",
    station: str | None = None,
    batches_dir: str | None = None,
) -> dict[str, Any]: ...
```

### 4.4 MCP 工具

```python
@mcp.tool()
def spec_import_rpc_evidence(
    path: str,
    batch: str | None = None,
    station: str | None = None,
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict: ...
```

`ALLOWED["spec_import_rpc_evidence"] = {"path", "batch", "station", "root", "batches_dir"}`。

### 4.5 CLI

```text
python -m spec_workflow_mcp import-rpc-evidence --path <run_dir|agent-out|.agent-run.json>
  [--station S] [--batch B] [--root R] [--batches-dir D] [--active A] [--json]
```

### 4.6 返回结构

```json
{
  "ok": true,
  "batch": "P-005",
  "step": 5,
  "path": "D:\\orca-main\\agent-out",
  "imported": 7,
  "skipped": 0,
  "failed": 0,
  "evidenceCount": 7,
  "records": [
    {
      "runId": "task-202701011410287554",
      "id": "ev-0123456789ab",
      "status": "ok",
      "station": "A",
      "duplicate": false
    }
  ],
  "errors": []
}
```

---

## 5. 替代方案

### 5.1 方案 A：MCP 包内映射模块 + service + MCP 工具 + CLI（选择）

- 描述：`rpc_evidence.py` 纯映射，`spec_service.import_rpc_evidence` 编排，MCP 工具与 CLI 双入口。
- 优点：复用既有白名单/错误码/路径解析；Agent（含结构化 Bot）与终端均可调用；逻辑单一实现。
- 缺点：MCP 包新增一个模块与一个工具（约 150 行）。
- 选择理由：与 P-003 P3 目标（`spec_evidence` 可见并行分片）和既有 MCP 架构一致。

### 5.2 方案 B：独立脚本 `impl/scripts/import_rpc_evidence.py`（否决）

- 描述：只提供 CLI 脚本，不接 MCP。
- 缺点：Bot/结构化会话无法通过 MCP 触发；需重复实现 batch 解析/错误码；与 `impl/scripts/` 文档契约校验器职责混杂。
- 否决理由：入口割裂且重复逻辑；代价：后续 MCP 化需重写。

### 5.3 方案 C：仅扩展 `spec_record_evidence` 手工填写（否决）

- 描述：不写转换器，人工把 run 字段填进 `spec_record_evidence`。
- 缺点：不满足 P3「转换器」要求；无幂等去重；字段易错；批量样本不可重复导入。
- 否决理由：不解决「RPC 产物 → evidence 映射」缺口。

### 5.4 方案 D：在 `spec_evidence` 读取时动态扫描 `agent-out`（否决）

- 描述：读取工具实时扫目录拼出 cluster 记录。
- 缺点：读路径变写入/扫描路径，破坏只读语义；无法持久化去重；`spec_status` 计数与文件不一致；依赖 `agent-out` 路径配置。
- 否决理由：违反「evidence 落盘单一真值」与最小改动。

---

## 6. 数据结构

### 6.1 cluster.task 证据记录（写入前）

```python
{
    "batch": "P-005",
    "step": 5,
    "kind": "cluster.task",
    "tool": "rpc.agent-cli",
    "status": "ok" | "failed",
    "summary": "RPC completed task-202701011410287554, exit=0, accept=passed, run_s=53, model=local/qwen3.8-flash-next, station=A",
    "files": ["agent-out/202701011410287554/agent-output.txt", ".../.agent-run.json"],
    "runId": "task-202701011410287554",
    "station": "A" | "unknown",
    "model": "local/qwen3.8-flash-next",
    "digest": "sha256:<64hex>",
}
```

写入后由 `evidence.append` 追加 `schemaVersion/id/ts`。

### 6.2 映射规则

| 目标字段  | 来源/规则                                                                                                                                                                    |
| --------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `runId`   | `task_id`（非空）否则 run 目录名                                                                                                                                             |
| `station` | `loaded_snapshot.station` → `egress_pick.route_station` → 显式 `station` 参数 → `"unknown"`（截 32 字符）                                                                    |
| `model`   | 顶层 `model`（必填）                                                                                                                                                         |
| `digest`  | 顶层 `content_digest`（必填）                                                                                                                                                |
| `status`  | `run.status == "completed"` 且 `accept.passed is not False` → `ok`；否则 `failed`                                                                                            |
| `summary` | `RPC <status> <runId>` + `exit=<int>` + `accept=passed/failed` + `run_s=<num>` + `model=` + `station=`；`exit/accept/run_s` 缺失或类型不符时省略对应段，`model/station` 恒在 |
| `files`   | `evidence_manifest.subjects` 中 `ephemeral != true`、路径为纯文件名（不含 `/`、`\`、不以 `.` 开头）且存在于 run 目录者 + `.agent-run.json`；前缀 `<父目录名>/<run目录名>/`   |
| `tool`    | 常量 `rpc.agent-cli`                                                                                                                                                         |

### 6.3 去重键

`append_unique(batch_dir, record, key="runId", value=runId)` 按任意行的 `row["runId"] == value` 判重（当前仅 `cluster.task` 记录携带 `runId`；实现比「同 kind」更严）；判重在 `FileLock(f"{target}.lock")` 内完成。

---

## 7. 错误处理

| 场景                                                                               | 错误码 / 行为                              | 用户可见信息                         |
| ---------------------------------------------------------------------------------- | ------------------------------------------ | ------------------------------------ |
| `path` 为空/空白                                                                   | `MCP_INVALID_INPUT`                        | `path is required`                   |
| `station` 传入空字符串/非字符串                                                    | `MCP_INVALID_INPUT`                        | `station must be a non-empty string` |
| `path` 不存在、无 `.agent-run.json`、非 `.agent-run.json` 文件                     | `RPC_RUN_NOT_FOUND`                        | 对应路径信息                         |
| `.agent-run.json` 非法 JSON / 非对象 / 缺 `status/model/content_digest` / 超 512KB | `RPC_RUN_INVALID`                          | 缺键名或解析错误摘要                 |
| 批量中单个 run 失败                                                                | 记入 `errors`，继续其余 run，`ok=false`    | `errors[].runDir/code/message`       |
| 写入失败/锁超时                                                                    | `EVIDENCE_WRITE_FAILED`                    | 底层异常信息                         |
| 判重读取失败                                                                       | `EVIDENCE_READ_FAILED`                     | 底层异常信息                         |
| MCP 工具层任意 `SpecError`                                                         | `ToolError("<CODE>: <message>")`           | 保留错误码前缀                       |
| batch 不存在/歧义                                                                  | 既有 `BATCH_NOT_FOUND` / `BATCH_AMBIGUOUS` | 沿用既有路径解析                     |

---

## 8. 不变式（Invariants）

| 编号 | 不变式                                                                                                                                           |
| ---- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| I-1  | evidence 文件只追加：导入不改写/不删除既有行                                                                                                     |
| I-2  | 同一 `runId` 在 `agent-tool.jsonl` 至多一条记录（判重按任意行 `runId` 匹配，当前仅 `cluster.task` 携带该字段）；判重与写入在 FileLock 内原子完成 |
| I-3  | 既有 `evidence.append` 行为不变（脱敏/500 摘要/50 files/64KB 截断/并发无丢失）                                                                   |
| I-4  | 诚实：station 缺失记 `unknown` 不猜站；坏 run 记 `errors` 且 `ok=false` 不静默跳过                                                               |
| I-5  | 边界：不改 Orca 核心 `src/` 与 `D:\RPC`；变更仅限 `examples/plugins/spec-workflow/**`                                                            |
| I-6  | 跨平台：`pathlib` 路径、`utf-8-sig` 读 `.agent-run.json`、无 `os.name`/平台分支                                                                  |
| I-7  | 零新增第三方依赖（stdlib + 既有 `filelock`）；Python ≥3.10                                                                                       |

---

## 9. 幻觉抑制审查（Step 4 Review）

### 9.1 设计基于已验证的调研结论

- [x] 所有设计决策可追溯到 RESEARCH.md（§2.1 映射表）
- [x] 无未经验证的假设（station 来源/字段/BOM 均有 T1 样本或源码锚点）
- [x] 无归因扭曲（明确 station 4/7 样本缺失，采用 `unknown` 而非推断）

### 9.2 替代方案审查

- [x] 至少列 2 个替代方案（A/B/C/D 共 4 个）
- [x] 每个替代方案有明确否决理由

### 9.3 职责边界审查

- [x] 职责边界清晰（§2.3）；不触碰 Orca 核心与 D:\RPC
- [x] 读路径保持只读，不隐式导入

> 自查结论：P1=0 / P2=0；Step 4 独立复审见 [REVIEWS.md](./REVIEWS.md)（RULE-4 单 Agent 自查声明）。

---

## 10. 对实施的输入

### 10.1 关键工程约束

1. 仅 stdlib + 既有 `filelock`；不新增依赖。
2. `evidence.py` 重构保持 `append`/`read_report`/`read` 行为逐项一致（既有测试为回归门）。
3. 去重键固定 `runId`，`append_unique` 需覆盖并发单行（10 线程测试）。
4. 记录字段严格对应 schema 新增的 `runId/station/model/digest`。
5. `tools.py` 的 `ALLOWED` 必须同步新增工具，否则 `StrictArgumentsMiddleware` 拒绝未知参数。
6. `test_mcp_protocol.py` 的工具列表断言需同步为 7 个工具。

### 10.2 风险与缓解

| 风险                                    | 缓解                                                   |
| --------------------------------------- | ------------------------------------------------------ |
| 重构 `evidence.append` 破坏既有截断行为 | 抽 `_prepare/_write` 复用原逻辑；既有 6 个证据测试回归 |
| 工具漏登记 `ALLOWED`                    | 协议测试调用新工具并断言 `imported=1`                  |
| 并发导入重复行                          | `append_unique` 锁内判重 + 并发测试                    |
| 旧记录无新字段影响读取                  | schema 新字段全部可选；`read_report` 不校验字段        |

---

## 11. 未决项登记与决策矩阵

### 11.1 未决项（四元块）

本批无阻塞未决项；跨批未决项 U-1（OCR JSON 转换器，E5）与 U-2（三站 station 全量覆盖，E3）见 [RESEARCH.md](./RESEARCH.md) §6.4。

### 11.2 决策矩阵

本批改动均为 Type-2（可逆：新增模块/工具/CLI，删除并回退 `EVIDENCE_KINDS` 与 schema 字段即可回退），不启动 Type-1 决策矩阵。

---

## 12. 修订记录

| 版本 | 日期       | 变更                                                              |
| ---- | ---------- | ----------------------------------------------------------------- |
| 1.0  | 2027-01-01 | 初稿：rpc_evidence 映射器 + append_unique 幂等追加 + MCP 工具/CLI |

---

**Review 签字**: _________ 日期: _________

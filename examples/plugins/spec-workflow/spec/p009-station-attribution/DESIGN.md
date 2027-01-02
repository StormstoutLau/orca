---
id: p009-station-attribution-DESIGN
type: design
version: 1.0
status: verified
date: 2027-01-02
depends: [p009-station-attribution-RESEARCH v1.0, SPEC-PROCESS v1.8.2]
upstream: null
---

# P-009 设计：RPC station 归属增强

> **Feature**: P-005 `cluster.task` 映射补 `stationSource`/`host`/`instance`/`traceId` 与 `--station` 语义
> **创建日期**: 2027-01-02
> **状态**: verified（Step 3-4 完成；RULE-5 复审见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)）
> **Spec 步骤**: Step 3-4
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.0

---

## 1. 设计目标

1. 在 `rpc_evidence.map_run` 产出的 `cluster.task` 记录中新增 `stationSource`（四档来源）、`host`（执行机）、`instance`（实例标识）、`traceId`（追踪标识）；缺失、空白或非字符串诚实写 `unknown`。
2. 修正 `egress_pick` 取值：优先实际派发站 `chosen`，缺失/空白回退 `route_station`（请求站），修掉多站轮转/降级时的误归属风险。
3. 明确 `--station` 语义：仅显式兜底（`stationSource=explicit`）；不覆盖 run 记录里的 station；不推导 host/instance；重复导入不改写既有归属，导入汇总 `records[]` 取落盘记录并增 `stationSource`。
4. 保持向后兼容与边界：旧 P-005 记录无需迁移、`summary` 文本格式不变、`append`/`append_unique` 行为不变、schema 新字段可选且 `additionalProperties: false` 保持；不改 `D:\RPC` 与 Orca 核心 `src/`。

---

## 2. 设计依据

### 2.1 调研结论

| 调研发现                                                                                               | 设计决策                                                                                                                                                                      | 引用                          |
| ------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------- |
| P-005 四档优先级 `loaded_snapshot → egress_pick.route_station → --station → unknown`                   | 保持四档顺序；`_station` 返回 `(station, source)`；`stationSource ∈ {loaded_snapshot, egress_pick, explicit, unknown}`                                                        | RESEARCH §3.1/§3.4            |
| `egress_pick.route_station` 是请求站、`chosen` 是实际派发站（`agent-cli.ps1` L2554-L2602/L5472-L5496） | `egress_pick` 档内 `chosen` 优先，缺失/空白回退 `route_station`（兼容仅 `route_station` 的旧形状）                                                                            | RESEARCH §3.2/§4.1            |
| `exec_host` 是执行机（站不可达时为空串，不回落裁决机；`arbiter_host` 是裁决机）                        | `host` 只取顶层 `exec_host`（trim，截 128）；空/非字符串 → `unknown`；不用 `arbiter_host` 顶替，不从 `exec_host` 反推 station                                                 | RESEARCH §3.2/§4.1            |
| RPC 无 `trace_id`/`instance_id` 写入；`session_id` 来自站上 opencode 会话库，claude 备路恒 `''`        | `instance` ← `instance_id` → `session_id` → `unknown`；`traceId` ← `trace_id` → `unknown`（均 trim、截 128、仅接受字符串）；为 RPC 未来注入预留读取位                         | RESEARCH §3.2/§3.3/§4.3       |
| 7/7 真实样本 `session_id=''`、无 `egress_pick`/`trace_id`/`instance_id`（E5 真实 B/C 覆盖缺失）        | 真实样本落 `host=scott-lau-NEX.local`、`instance/traceId=unknown`；`egress_pick`/`explicit`/`instance_id`/`trace_id` 由合成 fixture 验证并显式标注「合成，非真实 B/C 站派发」 | RESEARCH §3.3/§4.3            |
| P-005 导入汇总 `records[]` 取本次映射值；`append_unique` 重复返回既有 `record`                         | 汇总取 `stored.record` 并增 `stationSource`：重复导入（哪怕本次传不同 `--station`）返回落盘归属，不改写既有行                                                                 | RESEARCH §3.1/§4.1            |
| P-006 §4.2.2 锚点：OTel `service.instance.id`/`host.name`、W3C Trace Context、SLSA、K8s Downward API   | 只借字段语义（station + host/instance + 来源 + trace 四元归属）；不引入 OTel/K8s/SLSA 栈，不改 RPC 写出点                                                                     | RESEARCH §4.1（P-006 §4.2.2） |

### 2.2 相关 ADR

| ADR                                                          | 关系                                              |
| ------------------------------------------------------------ | ------------------------------------------------- |
| `F:\Spec_Workflow\adr\ADR-0007-unified-document-contract.md` | DC1-DC6 文档契约；本批四文档遵循                  |
| `F:\Spec_Workflow\adr\ADR-0012`                              | E1 可复算变体；本批验收读数遵循                   |
| P-001 不变式 I-2（不改 Orca 核心）                           | 本批变更仅限 `examples/plugins/spec-workflow/**`  |
| P-005 不变式（只追加、按 `runId` 幂等、诚实降级）            | 沿用；`append_unique` 与 `evidence._prepare` 不改 |

**ADR-0010 三问（扩展面：`cluster.task` 记录字段、导入汇总 `records[]`、CLI `--station` 语义）**：

1. **放哪层**：Layer-1（插件 MCP 包与 CLI），不进入 Orca 核心，不改 `src/`，不改 `D:\RPC`。
2. **激活条件**：仅当显式调用 MCP 工具 `spec_import_rpc_evidence` 或 CLI `import-rpc-evidence` 时执行；不挂在 `spec_status`/`spec_evidence` 读路径上。
3. **未激活副作用 = 0**：不调用时无文件写入、无网络、无进程；既有工具/worker/OCR 导入行为不变。

判定：三问通过。

### 2.3 职责边界

| 组件                                       | 负责                                                                                         | 不负责                                                        |
| ------------------------------------------ | -------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| `rpc_evidence.py`                          | 读 run、四档 station + 来源、`egress_pick.chosen` 优先、host/instance/trace 映射、记录构建   | 不写文件、不解析 batch、不统计 evidenceCount、不解析 RPC 源码 |
| `spec_service.py`（`import_rpc_evidence`） | 解析 batch/step、遍历 run、调用映射与幂等追加、汇总（取落盘记录 + `stationSource`）与 errors | 不做字段映射细节、不决定 station 优先级                       |
| `__main__.py`                              | CLI `import-rpc-evidence --station` 参数与 help 文案                                         | 不含业务逻辑                                                  |
| `tools.py`                                 | 既有第 7 工具 `spec_import_rpc_evidence`（签名/白名单不变）                                  | 不改参数面                                                    |
| `evidence-record.schema.json`              | 文档化新增可选字段 `stationSource`/`host`/`instance`（`traceId` 已有）                       | 运行时不加载                                                  |

---

## 3. 架构设计

### 3.1 整体架构

```text
RPC agent-out/<ts>/.agent-run.json（utf-8-sig, ≤512KB）
        │  loaded_snapshot.station / egress_pick.{chosen,route_station}
        │  exec_host / instance_id / session_id / trace_id
        ▼
rpc_evidence.map_run(run_dir, batch, step, station?)
        │  _station → (station, stationSource)
        │  _attribution → (host, instance, traceId)
        ▼
record(cluster.task): runId/station/stationSource/host/instance/traceId/model/digest...
        │
spec_service.import_rpc_evidence(...)
        │  evidence.append_unique(batch_dir, record, key="runId", value=runId)
        ▼
<batch>/evidence/agent-tool.jsonl ──► spec_evidence / spec_status.evidenceCount
```

### 3.2 模块划分

| 模块                                | 职责                                                                                                      | 输入                                         | 输出                                              | 依赖                                |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------- | -------------------------------------------- | ------------------------------------------------- | ----------------------------------- |
| `rpc_evidence.py`（改）             | 四档 station + `stationSource`、`egress_pick.chosen` 优先、host/instance/trace 映射、记录构建             | `run_dir`、`batch`、`step`、`station?`       | evidence record dict / `list[Path]` / `SpecError` | stdlib、`errors`                    |
| `spec_service.py`（改）             | `import_rpc_evidence` 汇总 `records[]` 取落盘记录并增 `stationSource`                                     | `root/batch/active/path/station/batches_dir` | 导入汇总 dict / `SpecError`                       | `paths`、`evidence`、`rpc_evidence` |
| `__main__.py`（改）                 | `--station` help 明确「run 记录无 station 时的兜底（记 `stationSource=explicit`）」                       | CLI 参数                                     | stdout JSON / exit code                           | `spec_service`                      |
| `tools.py`（不改）                  | 第 7 工具签名与 `ALLOWED` 白名单不变                                                                      | —                                            | —                                                 | —                                   |
| `evidence-record.schema.json`（改） | 增 `stationSource`（enum）/`host`/`instance` 可选属性；`traceId` 已有；`additionalProperties: false` 保持 | —                                            | JSON Schema                                       | —                                   |

### 3.3 数据流

1. 调用方给出 `path`（单个 run 目录、`agent-out` 父目录或 `.agent-run.json`）与可选 `station`（兜底站）。
2. `discover_runs` 按既有规则发现 run；`read_run` 读 `.agent-run.json`（`utf-8-sig`、512KB 上限）。
3. `map_run`：
   - `_station(data, station)` 按 `loaded_snapshot.station → egress_pick.chosen → egress_pick.route_station → 显式 station → unknown` 返回 `(station, stationSource)`，station 截 32。
   - `_attribution(data)` 返回 `(host, instance, traceId)`：`host=exec_host or unknown`；`instance=instance_id or session_id or unknown`；`traceId=trace_id or unknown`；均只接受字符串（trim、截 128）。
   - 记录增 `stationSource/host/instance/traceId`；`summary`、`files`、`status`、`runId`、`model`、`digest` 规则不变。
4. `import_rpc_evidence` 逐 run 调 `append_unique(key="runId")`；汇总 `records[]` 用落盘记录 `stored.record` 的 `runId/status/station/stationSource` 与 `stored.id`、`duplicate`。
5. 单 run `SpecError` 进 `errors` 并继续；`ok = not errors`。

### 3.4 控制流

- 读路径（`spec_evidence`/`spec_status`）保持只读，不触发导入。
- 写路径仅在 `import_rpc_evidence` 内发生，且每 run 一次 `append_unique`。
- CLI 与 MCP 工具均委托 `spec_service.import_rpc_evidence`，无重复逻辑。
- 重复导入：`append_unique` 锁内命中既有 `runId` → 不写行、返回既有 `id`/`record`；汇总报 `duplicate: true` 与落盘归属。

---

## 4. 接口定义

### 4.1 `rpc_evidence.py`

```python
KIND = "cluster.task"
TOOL = "rpc.agent-cli"
RUN_FILE = ".agent-run.json"
MAX_RUN_BYTES = 512 * 1024
MAX_STATION = 32
MAX_HOST = 128
MAX_INSTANCE = 128
MAX_TRACE = 128

def discover_runs(path: Path) -> list[Path]: ...
def read_run(run_dir: Path) -> dict[str, Any]: ...
def map_run(
    run_dir: Path, *, batch: str, step: int, station: str | None = None
) -> dict[str, Any]: ...
```

内部辅助（实现细节，非公共契约）：`_station(data, explicit) -> tuple[str, str]`、`_text(data, key, limit) -> str`、`_attribution(data) -> tuple[str, str, str]`、`_artifact_files(run_dir, data) -> list[str]`。

### 4.2 `spec_service.py`

```python
def import_rpc_evidence(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    path: str = "",
    station: str | None = None,
    batches_dir: str | None = None,
) -> dict[str, Any]: ...
```

签名不变；仅 `records[]` 增 `stationSource` 且取落盘记录字段。

### 4.3 MCP 工具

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

签名与 `ALLOWED` 白名单不变（第 7 工具，8 工具列表不变）；`station` 语义为显式兜底。

### 4.4 CLI

```text
python -m spec_workflow_mcp import-rpc-evidence --path <run|agent-out|.agent-run.json>
  [--station S] [--batch B] [--root R] [--batches-dir D] [--active A] [--json]
```

`--station` help：`fallback station when the run record has none (recorded as stationSource=explicit)`；参数面与退出码不变。

### 4.5 返回结构

```json
{
  "ok": true,
  "batch": "P-009",
  "step": 7,
  "path": "D:\\orca-main\\.build\\p009-station-fixtures\\agent-out-explicit",
  "imported": 1,
  "skipped": 0,
  "failed": 0,
  "evidenceCount": 10,
  "records": [
    {
      "runId": "task-202701020900000002",
      "id": "ev-c1854654fa48",
      "status": "ok",
      "station": "C",
      "stationSource": "explicit",
      "duplicate": false
    }
  ],
  "errors": []
}
```

`records[]` 字段 `runId/status/station/stationSource` 取自落盘记录（新写入行或既有行），`id` 为落盘 `id`，`duplicate` 表示是否命中既有 `runId`。

---

## 5. 替代方案

### 5.1 方案 A：扩展现有 `rpc_evidence.py` + schema/service/CLI 语义（选择）

- 描述：`_station` 返回 `(station, source)` 并修正 `egress_pick.chosen` 优先；`_attribution` 取 host/instance/trace；`map_run` 增 4 字段；service 汇总取落盘记录并增 `stationSource`；schema 增 3 字段；`--station` help 说明兜底语义。
- 优点：复用 P-005 四档优先级、`append_unique`、错误码与路径解析；改动集中在既有模块与既有测试；向后兼容。
- 缺点：`rpc_evidence.py` 略增辅助函数（约 +30 行）。
- 选择理由：与 P-005/P-007 架构一致，满足 P-006 §6.2 第 3 项。

### 5.2 方案 B：新建 `station_attribution.py` 独立模块（否决）

- 描述：把归属逻辑拆新模块。
- 缺点：与 `rpc_evidence.py` 强耦合（读同一 run 记录、同一 `map_run` 输出）；调用方要跨两模块拼记录；无复用收益。
- 否决理由：增加间接层且无独立演化需求。

### 5.3 方案 C：仅靠 `spec_record_evidence` 手工补字段（否决）

- 描述：不改映射器，人工补 `stationSource` 等。
- 缺点：导入路径仍丢归属；手工判定来源易错；无法从 `.agent-run.json` 自动取 `exec_host`/`session_id`。
- 否决理由：不解决「RPC 产物 → 归属字段」缺口。

### 5.4 方案 D：从 `exec_host`/`arbiter_host` 反推 station（否决）

- 描述：用主机名猜站。
- 缺点：违反 P-006 §4.2.2「不从 `exec_host` 猜站（`exec_host` 是执行机，station 是路由站）」；主机名会随拓扑变化；`arbiter_host` 是裁决机更非执行站。
- 否决理由：必致误归属，且违反诚实原则。

---

## 6. 数据结构

### 6.1 `cluster.task` 证据记录（写入前）

```python
{
    "batch": "P-009",
    "step": 7,
    "kind": "cluster.task",
    "tool": "rpc.agent-cli",
    "status": "ok" | "failed",
    "summary": "RPC completed task-202701011410287554, exit=0, accept=passed, run_s=53, model=local/qwen3.8-flash-next, station=A",
    "files": ["agent-out/202701011410287554/agent-output.txt", "...", "agent-out/202701011410287554/.agent-run.json"],
    "runId": "task-202701011410287554",
    "station": "A" | "B" | "C" | "unknown",
    "stationSource": "loaded_snapshot" | "egress_pick" | "explicit" | "unknown",
    "host": "scott-lau-NEX.local" | "unknown",
    "instance": "sess-abc" | "worker-7" | "unknown",
    "traceId": "4bf92f3577b34da6a3ce929d0e0e4736" | "unknown",
    "model": "local/qwen3.8-flash-next",
    "digest": "sha256:<64hex>",
}
```

写入后由 `evidence.append` 追加 `schemaVersion/id/ts`。`summary` 保持 P-005 格式不变（`RPC <status> <runId>, exit=..., accept=..., run_s=..., model=..., station=...`）。

### 6.2 映射规则

| 目标字段         | 来源/规则                                                                                                                                                                                      |
| ---------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `station`        | `loaded_snapshot.station`（非空白，`str(...)` 后 trim，截 32）→ `egress_pick.chosen` → `egress_pick.route_station`（均 `str(...)` 后 trim，截 32）→ 显式 `station`（trim，截 32）→ `"unknown"` |
| `stationSource`  | 与 `station` 命中档位一一对应：`"loaded_snapshot"` / `"egress_pick"` / `"explicit"` / `"unknown"`；`egress_pick` 的 `chosen` 与 `route_station` 同记 `"egress_pick"`                           |
| `host`           | 顶层 `exec_host`（仅字符串；trim，截 128）；缺失/空白/非字符串 → `"unknown"`；**不**用 `arbiter_host` 回退；**不**从 `exec_host` 反推 station                                                  |
| `instance`       | 顶层 `instance_id` → 顶层 `session_id`（均仅字符串；trim，截 128）；均缺失/空白/非字符串 → `"unknown"`                                                                                         |
| `traceId`        | 顶层 `trace_id`（仅字符串；trim，截 128）；缺失/空白/非字符串 → `"unknown"`                                                                                                                    |
| `runId`          | `task_id`（trim）否则 `run_dir.name`（不变）                                                                                                                                                   |
| `status`         | `status == "completed"` 且 `accept.passed is not False` → `"ok"`，否则 `"failed"`（不变）                                                                                                      |
| `summary`        | `RPC <status> <runId>` + `exit=<int>` + `accept=passed/failed` + `run_s=<num>` + `model=<model>` + `station=<station>`（条件段缺失省略；格式不变）                                             |
| `files`          | 既有 `evidence_manifest.subjects` 规则不变（ephemeral 跳过、拒绝 `/`/`\`/`.` 开头、去重、补 `.agent-run.json`）                                                                                |
| `model`/`digest` | 既有规则不变（必填校验不变）                                                                                                                                                                   |

### 6.3 去重键与重复导入

`append_unique(batch_dir, record, key="runId", value=runId)` 按任意行 `row["runId"] == value` 判重（当前 `cluster.task` 与 `ocr.review` 携带该字段）；判重在 `FileLock(f"{target}.lock")` 内完成。

- 首次导入：写一行，`records[]` 的 `runId/status/station/stationSource` 取落盘行。
- 重复导入：不写行、返回既有 `id`/`record`；`records[]` 取既有落盘行的归属，`duplicate: true`。因此即使重复导入时传入不同的 `--station`，也不会把既有记录改写或把汇总显示成另一个站。

### 6.4 已知限制

1. **真实 B/C 站覆盖缺失（E5）**：7/7 真实样本为 A 站本地引擎 run（`exec_host=scott-lau-NEX.local`、无 `egress_pick`）；`egress_pick.chosen`/`explicit`/`instance_id`/`trace_id` 分支由合成 fixture 验证（按 `agent-cli.ps1` L2545-L2604/L5472-L5496 形状构造），不代表真实 B/C 站派发。
2. **RPC 当前不写 `trace_id`/`instance_id`**：`agent-cli.ps1` grep 0 命中；真实样本 `traceId=unknown`；`instance` 回退 `session_id` 但 7/7 样本为空 → `unknown`。跨跳 trace 传播（W3C Trace Context）与实例标识注入（K8s Downward API 模式）需 RPC 侧后续批次。
3. **`loaded_snapshot` 仅 A 站样本出现**：3/7 真实样本带 `loaded_snapshot.station=A`；B/C 站派发是否写该段未实测（E5）。
4. **旧 P-005 证据无新字段**：schema 新属性可选，旧 7 行记录保持原样可读（无 `stationSource`/`host`/`instance`/`traceId`）；不迁移、不重写。旧记录重复导入时汇总 `stationSource` 按落盘记录缺失记 `"unknown"`。
5. **`station`/`stationSource` 对快照/出网段沿用 P-005 的 `str(...)` 宽松取值**：仅新字段 `host`/`instance`/`traceId` 严格只接受字符串。

---

## 7. 错误处理

| 场景                                                     | 错误码 / 行为                              | 用户可见信息                         |
| -------------------------------------------------------- | ------------------------------------------ | ------------------------------------ |
| `path` 为空/空白                                         | `MCP_INVALID_INPUT`                        | `path is required`                   |
| `station` 传入空白/非字符串                              | `MCP_INVALID_INPUT`                        | `station must be a non-empty string` |
| 路径不存在、非 `.agent-run.json` 文件、目录无 run        | `RPC_RUN_NOT_FOUND`                        | 对应路径信息                         |
| `.agent-run.json` 超 512KB / 非法 JSON / 非对象 / 缺必填 | `RPC_RUN_INVALID`                          | 解析错误摘要或缺键名                 |
| `host`/`instance`/`traceId` 缺失/空白/非字符串           | 不报错，记 `"unknown"`                     | —                                    |
| 批量中单个 run 失败                                      | 记入 `errors`，继续其余 run，`ok=false`    | `errors[].runDir/code/message`       |
| 写入失败/锁超时                                          | `EVIDENCE_WRITE_FAILED`                    | 底层异常信息                         |
| 判重读取失败                                             | `EVIDENCE_READ_FAILED`                     | 底层异常信息                         |
| MCP 工具层任意 `SpecError`                               | `ToolError("<CODE>: <message>")`           | 保留错误码前缀                       |
| batch 不存在/歧义                                        | 既有 `BATCH_NOT_FOUND` / `BATCH_AMBIGUOUS` | 沿用既有路径解析                     |

---

## 8. 不变式（Invariants）

| 编号 | 不变式                                                                                                                                                                                                            |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| I-1  | evidence 文件只追加：导入不改写/不删除既有行                                                                                                                                                                      |
| I-2  | 同一 `runId` 在 `agent-tool.jsonl` 至多一条记录；重复导入返回落盘归属（不因本次 `--station` 改写）；判重与写入在 FileLock 内原子完成                                                                              |
| I-3  | 既有 `evidence.append`/`append_unique` 行为不变（脱敏/500 摘要/50 files/64KB 截断/并发无丢失）                                                                                                                    |
| I-4  | 诚实：`stationSource` 与四档命中一致；`host`/`instance`/`traceId` 缺失、空白或非字符串写 `unknown`；不从 `exec_host`/`arbiter_host` 推 station，不用 `arbiter_host` 顶替 `host`；坏 run 记 `errors` 且 `ok=false` |
| I-5  | 边界：不改 Orca 核心 `src/` 与 `D:\RPC`；变更仅限 `examples/plugins/spec-workflow/**`                                                                                                                             |
| I-6  | 跨平台：`pathlib` 路径、`utf-8-sig` 读文件、无 `os.name`/平台分支                                                                                                                                                 |
| I-7  | 零新增第三方依赖（stdlib + 既有 `filelock`）；Python ≥3.10                                                                                                                                                        |

---

## 9. 幻觉抑制审查（Step 4 Review）

### 9.1 设计基于已验证的调研结论

- [x] 所有设计决策可追溯到 RESEARCH.md（§2.1 七行映射表）
- [x] 无未经验证的假设（`egress_pick.chosen`/`route_station` 语义、`exec_host` 空串语义、`session_id` 来源、无 `trace_id`/`instance_id` 均有 `agent-cli.ps1` 行号锚点或样本统计）
- [x] 无归因扭曲（真实 B/C 覆盖 E5、RPC 未写 trace/instance、合成 fixture 标注均显式声明）

### 9.2 替代方案审查

- [x] 至少列 2 个替代方案（A/B/C/D 共 4 个）
- [x] 每个替代方案有明确否决理由

### 9.3 职责边界审查

- [x] 职责边界清晰（§2.3）；不触碰 Orca 核心与 RPC 仓
- [x] 读路径保持只读，不隐式导入

> 自查结论：P1=0 / P2=0；Step 4 独立复审见 [REVIEWS.md](./REVIEWS.md)（RULE-4 单 Agent 自查声明）。

---

## 10. 对实施的输入

### 10.1 关键工程约束

1. 仅 stdlib + 既有依赖；不新增依赖。
2. `evidence.py` 不改（`_prepare` 已透传附加字段；`append_unique` 行为不变，既有测试为回归门）。
3. `_station` 返回 `(station, source)`；`egress_pick` 档内 `chosen` → `route_station`；四档顺序与截断 32 保持。
4. `_text` 仅接受 `str`，trim 后截 128；`_attribution` 的 `instance` 顺序 `instance_id` → `session_id`。
5. `map_run` 记录新增 `stationSource`/`host`/`instance`/`traceId`，`summary` 不改。
6. `import_rpc_evidence` 汇总 `records[]` 增 `stationSource`，`runId/status/station/stationSource` 取 `stored.record`（缺失回退本次映射）。
7. schema 增 `stationSource`（enum 四值）/`host`/`instance` 可选属性，`additionalProperties: false` 保持；`traceId` 已存在无需重复添加。
8. `__main__.py` 的 `--station` help 明确兜底与 `stationSource=explicit`；参数面不变。
9. 测试只改既有 `test_rpc_evidence.py`（加断言 + 1 个新测试方法 `test_attribution_fallbacks_and_caps`）与 `test_tools.py`（fixture 加字段 + 断言）；不新建测试文件。

### 10.2 风险与缓解

| 风险                                            | 缓解                                                                                                                                  |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `egress_pick.chosen` 优先改变旧行为             | 旧形状仅 `route_station` 时仍回退；既有 `test_station_precedence` 的 `route_station=B` 用例保留并新增 `chosen=C,route_station=B` 断言 |
| 非字符串字段（int/list/dict）导致异常或脏值     | `_text` 严格 `isinstance(value, str)`，否则 `unknown`；单测覆盖 `exec_host=123`/`session_id=["s"]`/`trace_id={"id":"t"}`              |
| 重复导入传不同 `--station` 造成汇总与落盘不一致 | 汇总取 `stored.record`；单测断言重复导入（新 `--station=A`）仍报落盘 `C/explicit` 且 `duplicate=true`                                 |
| 旧记录缺 `stationSource` 导致汇总 KeyError      | `saved.get("stationSource", "unknown")`；旧记录读取不依赖新字段                                                                       |
| 合成 fixture 误当真实 B/C 样本                  | 放 `.build/`（本地 exclude）；三处文档显式标注「合成，非真实 B/C 站派发」；E5 保留                                                    |

---

## 11. 未决项登记与决策矩阵

### 11.1 未决项（四元块）

本批无阻塞未决项；跨批未决项 U-2（三站真实 station 覆盖，E5：真实 B/C 站派发样本仍待取得）见 [RESEARCH.md](./RESEARCH.md) §6.4。

### 11.2 决策矩阵

本批改动均为 Type-2（可逆：新增可选字段与汇总键，回退 `rpc_evidence.py`/`spec_service.py`/`__main__.py`/schema 与测试改动即可回退），不启动 Type-1 决策矩阵。

---

## 12. 修订记录

| 版本 | 日期       | 变更                                                                                                               |
| ---- | ---------- | ------------------------------------------------------------------------------------------------------------------ |
| 1.0  | 2027-01-02 | 初稿：`stationSource`/`host`/`instance`/`traceId` + `egress_pick.chosen` 优先 + `--station` 语义与重复导入落盘归属 |

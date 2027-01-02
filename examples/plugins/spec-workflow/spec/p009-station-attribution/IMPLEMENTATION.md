---
id: p009-station-attribution-IMPLEMENTATION
type: design
version: 1.0
status: verified
date: 2027-01-02
depends: [p009-station-attribution-DESIGN v1.0, p009-station-attribution-RESEARCH v1.0]
upstream: null
---

# P-009 实施：RPC station 归属增强

> **Feature**: P-005 `cluster.task` 映射补 `stationSource`/`host`/`instance`/`traceId` 与 `--station` 语义
> **创建日期**: 2027-01-02
> **状态**: verified（Step 5-6 实施文档；TDD 红→绿与样本导入读数见 §8）
> **Spec 步骤**: Step 5-6
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.0
> **判档**: **T1**——改 `cluster.task` 证据记录字段、导入汇总与 CLI `--station` 语义。

---

## 1. 实施概述

实施四件事：① `rpc_evidence.py` 的 `_station` 返回 `(station, stationSource)` 并让 `egress_pick` 优先实际派发站 `chosen`（回退 `route_station`）；新增 `_text`/`_attribution` 映射 `host`（`exec_host`）、`instance`（`instance_id` → `session_id`）、`traceId`（`trace_id`），缺失/空白/非字符串诚实 `unknown`；`map_run` 记录增四字段。② `spec_service.import_rpc_evidence` 汇总 `records[]` 增 `stationSource`，并改为取落盘记录字段（重复导入不改写/不误报归属）。③ `__main__.py` 的 `--station` help 明确「仅兜底，记 `stationSource=explicit`」。④ `schemas/evidence-record.schema.json` 增 `stationSource`（enum 四值）/`host`/`instance` 可选属性（`traceId` 已存在）。

不改 `evidence.py`、`tools.py`（第 7 工具签名与 `ALLOWED` 不变）；不改 `D:\RPC` 与 Orca 核心 `src/`；不新增第三方依赖。

---

## 2. 工程细节

### 2.1 技术栈

| 组件   | 技术                                          | 版本                | 验证状态                                                          |
| ------ | --------------------------------------------- | ------------------- | ----------------------------------------------------------------- |
| 语言   | Python（stdlib：json/pathlib/typing）         | ≥3.10               | CI matrix 存在但 fork workflow 已禁用（E3）；Windows 本机 3.13 E1 |
| 文件锁 | `filelock`（既有依赖，仅 `evidence.py` 使用） | 3.24.3（pyproject） | ✅ 既有 `evidence.py` 使用（本批未改）                            |
| 测试   | Python `unittest`                             | stdlib              | ✅ `tests/` discover                                              |
| Schema | JSON Schema 2020-12（文档化，运行时不加载）   | —                   | ✅ 既有 `impl/schemas/`                                           |

### 2.2 依赖版本验证

无新增第三方依赖（`外部复用: N/A`，见 §11）；仅使用既有 `filelock` 与 stdlib。

### 2.3 文件结构

```text
examples/plugins/spec-workflow/
├── impl/
│   ├── mcp/spec_workflow_mcp/
│   │   ├── rpc_evidence.py          # 修改：stationSource/host/instance/traceId + egress_pick.chosen 优先
│   │   ├── spec_service.py          # 修改：import_rpc_evidence 汇总取落盘记录 + stationSource
│   │   └── __main__.py              # 修改：--station help 语义
│   ├── mcp/tests/
│   │   ├── test_rpc_evidence.py     # 修改：7→8 测试（+test_attribution_fallbacks_and_caps；4 测试扩断言）
│   │   └── test_tools.py            # 修改：fixture 加 exec_host/session_id + 归属断言（10 测试不变）
│   └── schemas/evidence-record.schema.json  # 修改：+stationSource/host/instance
└── spec/p009-station-attribution/   # 本批四文档 + 评审/验收/进度 + evidence/agent-tool.jsonl
```

---

## 3. 模块实施

### 3.1 `rpc_evidence.py`

#### 职责

纯函数式映射层：发现/读取 run、四档 station + 来源、host/instance/trace 归属、生成 `cluster.task` 记录；不写文件、不解析 batch。

#### 接口签名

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

内部辅助：`_station(data, explicit) -> tuple[str, str]`、`_text(data, key, limit) -> str`、`_attribution(data) -> tuple[str, str, str]`。

#### 实施要点

- `_station`：保持 P-005 四档顺序 `loaded_snapshot.station → egress_pick.chosen → egress_pick.route_station → 显式 station → unknown`；命中即返回 `(值[:32], 来源)`；来源为 `loaded_snapshot`/`egress_pick`/`explicit`/`unknown`；快照/出网段沿用 P-005 的 `str(...)` 宽松取值。
- `_text`：仅接受 `str`（非字符串返回 `""`）；`value.strip()[:limit]`。
- `_attribution`：`host = _text(data,"exec_host",128) or "unknown"`；`instance = _text(data,"instance_id",128) or _text(data,"session_id",128) or "unknown"`；`trace = _text(data,"trace_id",128) or "unknown"`。
- `map_run`：`runId/status/summary/files/model/digest` 规则不变；返回记录增 `stationSource/host/instance/traceId`；`summary` 不改（`RPC ... station=<station>`）。
- 校验/发现/读取/错误码全部沿用 P-005（`RPC_RUN_NOT_FOUND`/`RPC_RUN_INVALID`/512KB/`utf-8-sig`）。

#### 低效操作排除

| 潜在低效              | 排除措施                                                 |
| --------------------- | -------------------------------------------------------- |
| 额外解析/多次遍历     | 单次 `read_run` + 常量级字段读取；无额外文件 IO          |
| 长字符串/异常类型拖累 | `_text` 单次 trim + 切片；非字符串直接返回空串，不抛异常 |
| 重复导入重复写盘      | 沿用 `append_unique` 锁内判重，命中不写行                |

### 3.2 `spec_service.py`

- `import_rpc_evidence` 签名与参数校验不变（`path` 空白、`station` 非字符串/空白 → `MCP_INVALID_INPUT`）。
- 汇总 `records[]` 改为从落盘记录取归属：
  - `saved = stored.get("record") if isinstance(stored.get("record"), dict) else {}`
  - `runId/status/station` 取 `saved` 回退本次 `record`；`stationSource` 取 `saved.get("stationSource", "unknown")`；`id=stored.get("id")`；`duplicate` 不变。
- 返回结构其余键（`ok/batch/step/path/imported/skipped/failed/evidenceCount/records/errors`）不变。

### 3.3 `__main__.py`

- `import-rpc-evidence` 的 `--station` 增 `help="fallback station when the run record has none (recorded as stationSource=explicit)"`；参数名/默认值/解析不变。

### 3.4 `evidence-record.schema.json`

`properties` 增加可选：`stationSource`（`string`，`enum` 四值 `loaded_snapshot`/`egress_pick`/`explicit`/`unknown`）、`host`（`string`）、`instance`（`string`）；`traceId` 已由 P-007 列入；顶层 `additionalProperties: false` 保持不变。

### 3.5 不改项

- `evidence.py`：`append`/`append_unique`/`read_report`/`read`/`read_all` 不改（`_prepare` 已透传附加字段）。
- `tools.py`：`spec_import_rpc_evidence` 签名与 `ALLOWED` 白名单不变（仍为 8 工具）。
- `ocr_evidence.py` / `ocr_quality.py`：不改。

---

## 4. 接口实施

### 4.1 服务层

```python
def import_rpc_evidence(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    path: str = "",
    station: str | None = None,
    batches_dir: str | None = None,
) -> dict[str, Any]:
    _, _, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    ...
    for run_dir in runs:
        record = rpc_evidence_mapper.map_run(run_dir, batch=label, step=current, station=station)
        stored = evidence_store.append_unique(batch_dir, record, key="runId", value=record["runId"])
        saved = stored.get("record") if isinstance(stored.get("record"), dict) else {}
        records.append(
            {
                "runId": saved.get("runId", record["runId"]),
                "id": stored.get("id"),
                "status": saved.get("status", record["status"]),
                "station": saved.get("station", record["station"]),
                "stationSource": saved.get("stationSource", "unknown"),
                "duplicate": duplicate,
            }
        )
```

**签名一致性**: 与 DESIGN.md §4.2 一致 ✅

### 4.2 MCP 工具

```python
@mcp.tool()
def spec_import_rpc_evidence(
    path: str,
    batch: str | None = None,
    station: str | None = None,
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict:
    """Import RPC agent-out runs (.agent-run.json) into batch evidence as cluster.task."""
    return _call(spec_service.import_rpc_evidence, root, batch, None, path, station, batches_dir)
```

**签名一致性**: 与 DESIGN.md §4.3 一致（未改） ✅

### 4.3 CLI

```text
python -m spec_workflow_mcp import-rpc-evidence --path D:\orca-main\.build\p009-station-fixtures\agent-out-explicit --station C --batch p009-station-attribution --json
```

**签名一致性**: 与 DESIGN.md §4.4 一致（`--station` help 明确兜底语义） ✅

---

## 5. 兼容性

### 5.1 Python 版本兼容

| Python 版本 | 支持 | 说明                                                                                                                    |
| ----------- | ---- | ----------------------------------------------------------------------------------------------------------------------- |
| 3.10 / 3.13 | ✅   | `from __future__ import annotations`；无 3.11+ 特性；CI matrix 3.10/3.13 既有但已禁用（当前提交 E3 读码），本机 3.13 E1 |
| Windows     | ✅   | 本机实测（E1）；`pathlib` 路径                                                                                          |
| Linux/macOS | ✅   | 仅 stdlib/`pathlib`/`utf-8-sig`，无平台分支（E3 读码）                                                                  |

### 5.2 向后兼容

- 新字段全部可选；旧 P-005 证据 7 行无新字段仍可读（`read_report` 不校验字段）；不迁移、不重写。
- `summary` 文本格式不变；`files`/`status`/`runId`/`model`/`digest` 规则不变。
- `evidence.append`/`append_unique` 行为不变；`spec_record_evidence` 既有 kind 不变。
- MCP 工具列表/签名与 CLI 参数面不变；`--station` 语义明确为显式兜底（与 P-005 行为一致，仅记录来源并修正重复导入汇总取落盘记录）。
- `egress_pick` 仅 `route_station` 的旧形状仍可用（`chosen` 缺失时回退）。

---

## 6. 错误处理实施

| 错误场景（来自 DESIGN §7）                            | 异常类型                                         | 处理代码                                                   | 测试                                                                    |
| ----------------------------------------------------- | ------------------------------------------------ | ---------------------------------------------------------- | ----------------------------------------------------------------------- |
| `path` 空白                                           | `SpecError(MCP_INVALID_INPUT)`                   | `spec_service.import_rpc_evidence` 参数校验                | `test_import_rpc_evidence_tool`                                         |
| `station` 空白/非字符串                               | `SpecError(MCP_INVALID_INPUT)`                   | `spec_service.import_rpc_evidence` 参数校验                | `test_import_rpc_evidence_tool`                                         |
| 路径不存在 / 非 `.agent-run.json` / 目录无 run        | `SpecError(RPC_RUN_NOT_FOUND)`                   | `rpc_evidence.discover_runs` / `read_run`                  | `test_discover_missing_raises`、`test_import_rpc_evidence_tool`         |
| 非法 JSON / 非对象 / 缺 `status/model/content_digest` | `SpecError(RPC_RUN_INVALID)`                     | `rpc_evidence.read_run` / `map_run`                        | `test_invalid_runs_raise`                                               |
| 超 512KB                                              | `SpecError(RPC_RUN_INVALID)`（含 `exceeds`）     | `rpc_evidence.read_run`                                    | `test_invalid_runs_raise`                                               |
| `host`/`instance`/`traceId` 缺失、空白、非字符串      | 不抛错 → `unknown`                               | `rpc_evidence._text` / `_attribution`                      | `test_attribution_fallbacks_and_caps`                                   |
| 批量中单 run 失败                                     | 记入 `errors`，`ok=false`                        | `spec_service.import_rpc_evidence` 循环 `except SpecError` | `test_import_dedupes_and_reports_errors`                                |
| 工具层错误                                            | `ToolError("<CODE>: ...")`                       | `tools._call`                                              | `test_import_rpc_evidence_tool`                                         |
| 写失败 / 判重读失败                                   | `EVIDENCE_WRITE_FAILED` / `EVIDENCE_READ_FAILED` | `evidence.append_unique`（既有，未改）                     | 未单独单测（权限注入跨平台不稳定），读码 E3 核对，与 P-005 共用同一路径 |

---

## 7. 不变式实施

| 不变式（来自 DESIGN §8） | 实施位置                                                                  | 验证方式                                                                                                                   |
| ------------------------ | ------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| I-1 只追加               | `evidence.append_unique` 仅 `open("a")`（未改）                           | `test_import_dedupes_and_reports_errors`（重复不新增行）；CLI 重跑 `skipped=7/2/1`、`evidenceCount=10`                     |
| I-2 同 runId 至多一条    | FileLock 内 `_find_existing` + `_write`（未改）；汇总取落盘记录           | `test_import_dedupes_and_reports_errors`（重复导入传 `--station A` 仍报落盘 `C/explicit`，`duplicate=true`）+ 既有并发测试 |
| I-3 既有 append 不变     | `evidence.py` 未改                                                        | 既有 `test_evidence.py` 9/9 回归 + 全量 75/75                                                                              |
| I-4 诚实降级             | `_station` 四档来源；`_text` 仅字符串、缺失 `unknown`；不猜站/不顶替 host | `test_station_precedence`、`test_attribution_fallbacks_and_caps`、`test_import_dedupes_and_reports_errors`                 |
| I-5 边界                 | 变更仅 `examples/plugins/spec-workflow/**`                                | `git diff --stat`（提交前复核）                                                                                            |
| I-6 跨平台               | `pathlib` + `utf-8-sig`；无平台分支                                       | 读码（E3）+ Windows 实测（E1）                                                                                             |
| I-7 零新增依赖           | `rpc_evidence.py` 仅 `json/pathlib/typing` + 包内 `errors`                | 读码（E3）                                                                                                                 |

---

## 8. 测试策略

### 8.1 单元测试

| 模块           | 测试文件                              | 测试数（本批变化） | 说明                                                                                                                                                                  |
| -------------- | ------------------------------------- | ------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `rpc_evidence` | `impl/mcp/tests/test_rpc_evidence.py` | 8（+1）            | 映射字段/station 优先级与来源/`egress_pick.chosen` 优先/归属回退与截断（含非字符串、`instance_id` 优先、`arbiter_host` 不顶替）/状态/坏输入/发现/服务层去重与落盘归属 |
| `tools`        | `impl/mcp/tests/test_tools.py`        | 10（不变）         | `spec_import_rpc_evidence` fixture 增 `exec_host`/`session_id` 并断言 `stationSource/host/instance/traceId` 与汇总 `records[].stationSource`                          |
| 协议           | `impl/mcp/tests/test_mcp_protocol.py` | 1（不变）          | 8 工具列表与调用回归（未改）                                                                                                                                          |
| 合计           | —                                     | 75（74→75，+1）    | `python -m unittest discover -s examples/plugins/spec-workflow/impl/mcp/tests -v`                                                                                     |

### 8.2 集成验证

- 真实样本导入：`python -m spec_workflow_mcp import-rpc-evidence --root F:\Spec_Workflow --batches-dir D:\orca-main\examples\plugins\spec-workflow\spec --batch p009-station-attribution --path D:\orca-main\agent-out --json`（7 个真实样本 → 7 条 `cluster.task`，277ms，读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1）。
- 合成 fixture 导入（**合成，非真实 B/C 站派发**）：`.build/p009-station-fixtures/agent-out-synth`（2 run，202ms）→ `agent-out-explicit --station C`（1 run，213ms）→ 共 10 行、`evidenceCount=10`。
- 复跑幂等：三路径重跑分别 `skipped=7/2/1`，`evidenceCount` 保持 10。
- 回归：Python `unittest` 全量、Node `node --test`、子集文档校验、F 盘 `dc_validator`、`corepack pnpm check:changed`。

### 8.3 TDD 红→绿记录（Step 9）

| 阶段                         | 读数                                                                                                                                                                                                                                                                                                                                                                                                      |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 基线（实现前）               | Python `Ran 74 tests in 3.251s OK`（`test_rpc_evidence.py` 7）；Node `tests 11 / pass 11 / fail 0`（2247.8ms）                                                                                                                                                                                                                                                                                            |
| 红 1（实现前，新断言）       | `test_rpc_evidence.py` → `Ran 8 tests in 0.217s FAILED (errors=4)`：`KeyError: 'stationSource'`（`test_map_run_maps_fields_and_artifacts`/`test_station_precedence`/`test_import_dedupes_and_reports_errors`）+ `KeyError: 'host'`（`test_attribution_fallbacks_and_caps`）；`test_tools.py` → `Ran 10 tests in 0.113s FAILED (errors=1)`：`KeyError: 'stationSource'`（`test_import_rpc_evidence_tool`） |
| 绿 1（初版）                 | `test_rpc_evidence.py` → `Ran 8 tests in 0.089s OK`；全量 → `Ran 75 tests in 2.994s OK`                                                                                                                                                                                                                                                                                                                   |
| 红 2（`egress_pick.chosen`） | 在 `test_station_precedence` 增 `chosen=C,route_station=B` 断言后 → `Ran 8 tests in 0.109s FAILED (failures=1)`：`('B', 'egress_pick') != ('C', 'egress_pick')`（确认 P-005 读的是请求站）                                                                                                                                                                                                                |
| 绿 2（终版）                 | `_station` 改为 `chosen` → `route_station` 后 → 全量 `Ran 75 tests in 3.017s OK`；`test_rpc_evidence.py` 8/8；Node `tests 11 / pass 11 / fail 0`                                                                                                                                                                                                                                                          |
| 绿（RULE-5 R1 补断言后）     | P3-1：`test_import_dedupes_and_reports_errors` 增第四次调用（explicit run 传 `--station A` 重导）并断言 `C/explicit`+`duplicate=true`（测试数不变 8 / 全量 75/75）→ 全量 `Ran 75 tests in 2.785s OK`                                                                                                                                                                                                      |

---

## 9. 幻觉抑制审查（Step 6 Review）

### 9.1 依赖版本验证

- [x] 无新增第三方依赖（stdlib + 既有 `filelock==3.24.3`）
- [x] 无虚构库/函数（`json/pathlib/typing` 均为既有或 stdlib）

### 9.2 接口签名验证

- [x] 与 DESIGN §4.1~§4.5 一致；`spec_service`/MCP/CLI 签名不变，仅记录字段与汇总键新增

### 9.3 实施与设计对齐

- [x] 模块一一对应 DESIGN §3.2；无设计未覆盖的实施
- [x] `evidence.py`/`tools.py` 未改（与 DESIGN §2.3 一致）

### 9.4 低效操作排除

- [x] 无额外文件 IO；单次读取；字段映射常量级；去重沿用锁内单次顺序读

> 自查结论：P1=0 / P2=0；Step 6 独立复审见 [REVIEWS.md](./REVIEWS.md)。

---

## 10. 实施步骤

### Step 1: 写失败测试（红）

- 文件：`test_rpc_evidence.py`（扩断言 + 新增 `test_attribution_fallbacks_and_caps`）、`test_tools.py`（fixture 加 `exec_host`/`session_id` + 断言）。
- 内容：`stationSource` 四档、`host`/`instance`/`traceId` 回退与 128 截断、非字符串 → `unknown`、`instance_id` 优先、`arbiter_host` 不顶替、`egress_pick.chosen` 优先、`--station` 显式来源与重复导入落盘归属。
- 读数：红 1（errors=4 + errors=1）与红 2（failures=1），见 §8.3。

### Step 2: 实现（绿）

- 文件：`rpc_evidence.py`、`spec_service.py`、`__main__.py`、`evidence-record.schema.json`。
- 读数：全量 75/75 OK；Node 11/11。

### Step 3: 样本导入与文档

- 建 P-009 批次目录（CHECKLIST 骨架含 `Spec 步骤: Step 7-8, 10` → 导入记 `step=7`）；导入 `D:\orca-main\agent-out` 真实 7 样本（7 行）+ 合成 fixture 3 run（3 行，**合成，非真实 B/C 站派发**，`.build/p009-station-fixtures/` 经本地 `.git/info/exclude` 排除）→ `evidence/agent-tool.jsonl` 10 行。
- 编写四文档 + 评审/验收/进度；回写 P-003 §6.3.4/§20、P-006 U-2、DEVLOG、USAGE、ENGINEERING_STANDARDS。

### Step 4: 门禁与复审

- 子集校验器 + F 盘 `dc_validator` + oxfmt + `check:changed` + Qwen RULE-5 复审。

---

## 11. 外部复用证据（P-187 / DC6）

> 外部复用: N/A（理由：本批仅使用既有 MCP 包内代码与 Python stdlib；`filelock` 为既有依赖，无新增外部依赖/上游代码/协议算法）

---

**Review 签字**: _________ 日期: _________

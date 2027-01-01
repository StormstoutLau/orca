---
id: p005-evidence-mapper-IMPLEMENTATION
type: design
version: 1.0
status: verified
date: 2027-01-01
depends: [p005-evidence-mapper-DESIGN v1.0, p005-evidence-mapper-RESEARCH v1.0]
upstream: null
---

# P-005 实施：RPC 产物 → Spec evidence 转换器

> **Feature**: RPC `agent-out/<ts>/.agent-run.json` → Spec evidence 映射（`kind: cluster.task`）
> **创建日期**: 2027-01-01
> **状态**: verified（Step 5-6 实施文档；TDD 红→绿与真机导入读数见 §8）
> **Spec 步骤**: Step 5-6
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.0
> **判档**: **T1**——新增 MCP 工具/CLI、证据 kind 白名单与映射模块。

---

## 1. 实施概述

实施五件事：① 新增 `impl/mcp/spec_workflow_mcp/rpc_evidence.py`（run 发现/读取/映射）；② 重构 `evidence.py` 抽出 `_prepare/_write/_find_existing` 并新增锁内幂等 `append_unique`（`append` 行为不变）；③ `spec_service.py` 扩展 `EVIDENCE_KINDS` 加 `cluster.task` 并新增 `import_rpc_evidence` 编排；④ `tools.py` 新增第 7 个 MCP 工具 `spec_import_rpc_evidence`（含 `ALLOWED` 白名单），`__main__.py` 新增 `import-rpc-evidence` 子命令；⑤ `schemas/evidence-record.schema.json` 增 `runId/station/model/digest` 可选字段。

不改 Orca 核心 `src/`；不新增第三方依赖；不改既有 `append`/`read_report`/`read` 语义。

---

## 2. 工程细节

### 2.1 技术栈

| 组件   | 技术                                        | 版本                | 验证状态                   |
| ------ | ------------------------------------------- | ------------------- | -------------------------- |
| 语言   | Python（stdlib：json/pathlib/argparse）     | ≥3.10               | ✅ 既有 CI 3.10/3.13       |
| 文件锁 | `filelock`（既有依赖）                      | 3.24.3（pyproject） | ✅ 既有 `evidence.py` 使用 |
| 测试   | Python `unittest`                           | stdlib              | ✅ `tests/` discover       |
| Schema | JSON Schema 2020-12（文档化，运行时不加载） | —                   | ✅ 既有 `impl/schemas/`    |

### 2.2 依赖版本验证

无新增第三方依赖（`外部复用: N/A`，见 §11）；仅使用既有 `filelock` 与 stdlib。

### 2.3 文件结构

```text
examples/plugins/spec-workflow/
├── impl/
│   ├── mcp/spec_workflow_mcp/
│   │   ├── rpc_evidence.py          # 新增：run 发现/读取/映射
│   │   ├── evidence.py              # 修改：_prepare/_write/_find_existing + append_unique
│   │   ├── spec_service.py          # 修改：EVIDENCE_KINDS + import_rpc_evidence
│   │   ├── tools.py                 # 修改：spec_import_rpc_evidence + ALLOWED
│   │   └── __main__.py              # 修改：import-rpc-evidence 子命令
│   ├── mcp/tests/
│   │   ├── test_rpc_evidence.py     # 新增：7 测试
│   │   ├── test_evidence.py         # 修改：+3 幂等/并发/64KB 超限测试
│   │   ├── test_tools.py            # 修改：+2 工具测试（含 cluster.task kind）
│   │   └── test_mcp_protocol.py     # 修改：工具列表 7 项 + 调用新工具
│   └── schemas/evidence-record.schema.json  # 修改：+runId/station/model/digest
└── spec/p005-evidence-mapper/       # 本批四文档 + 评审/验收/进度
```

---

## 3. 模块实施

### 3.1 `rpc_evidence.py`

#### 职责

纯函数式映射层：发现 run、读取 `.agent-run.json`、生成 `cluster.task` evidence 记录；不写文件、不解析 batch。

#### 接口签名

```python
KIND = "cluster.task"
TOOL = "rpc.agent-cli"
RUN_FILE = ".agent-run.json"
MAX_RUN_BYTES = 512 * 1024
MAX_STATION = 32

def discover_runs(path: Path) -> list[Path]: ...
def read_run(run_dir: Path) -> dict[str, Any]: ...
def map_run(run_dir: Path, *, batch: str, step: int, station: str | None = None) -> dict[str, Any]: ...
```

#### 实施要点

- `discover_runs`：文件仅接受 `.agent-run.json`（返回其父目录）；目录自身含 `.agent-run.json` 即单 run；否则取直接子目录中含该文件者按名排序；空结果抛 `RPC_RUN_NOT_FOUND`。
- `read_run`：`utf-8-sig` 解码（兼容 PowerShell BOM）；文件 >512KB、非法 JSON、非对象 → `RPC_RUN_INVALID`；缺文件 → `RPC_RUN_NOT_FOUND`。
- `_station` 优先级：`loaded_snapshot.station` → `egress_pick.route_station` → 显式 `station` → `"unknown"`；截断 32 字符。
- `_artifact_files`：取 `evidence_manifest.subjects` 中非 `ephemeral`、纯文件名且存在于 run 目录者，追加 `.agent-run.json`，前缀 `<父目录名>/<run目录名>/`。
- `map_run`：校验 `status/model/content_digest` 非空；`status` 映射 `completed` 且 `accept.passed is not False` → `ok`，否则 `failed`；生成 `summary` 含 `exit/accept/run_s/model/station`。

#### 低效操作排除

| 潜在低效                           | 排除措施                                                   |
| ---------------------------------- | ---------------------------------------------------------- |
| 每 run 重复扫目录                  | `discover_runs` 一次遍历、结果按名排序                     |
| 读取大文件                         | 先 `stat().st_size` 判 512KB 上限再读                      |
| 每次映射重读 manifest 不存在的文件 | 仅对 `(run_dir / name).is_file()` 命中者入列，逐项一次判断 |

### 3.2 `evidence.py`

- 抽出 `_prepare(record) -> (row, text)`：原 `append` 的必填校验、`schemaVersion/id/ts`、脱敏/截断/64KB 逻辑逐字迁移。
- 抽出 `_write(target, text)`：原追加+flush+fsync。
- 新增 `_find_existing(target, key, value)`：逐行解析，跳过坏行，返回首个 `row.get(key) == value` 的 dict。
- 新增 `append_unique(batch_dir, record, *, key, value)`：在 `FileLock(f"{target}.lock", timeout=2)` 内「`_find_existing` → 命中返回 `duplicate: True` 与既有 `id/record`；未命中 `_write` 并返回 `duplicate: False`」。
- `append` 保持返回 `{ok, id, path, record}`，不新增 `duplicate` 键（避免改变既有契约）。

### 3.3 `spec_service.py`

- `EVIDENCE_KINDS` 增 `"cluster.task"`（`spec_record_evidence` 同步接受该 kind）。
- 新增 `import_rpc_evidence(...)`：解析 batch/step → `discover_runs` → 逐 run `map_run` + `append_unique(key="runId")` → 汇总 `{ok, batch, step, path, imported, skipped, failed, evidenceCount, records, errors}`；单 run `SpecError` 进 `errors` 继续；`ok = not errors`。
- 参数校验：`path` 空白 → `MCP_INVALID_INPUT`；`station` 非空字符串否则 `MCP_INVALID_INPUT`。

### 3.4 `tools.py` / `__main__.py`

- `ALLOWED["spec_import_rpc_evidence"] = {"path", "batch", "station", "root", "batches_dir"}`。
- `@mcp.tool() def spec_import_rpc_evidence(path, batch=None, station=None, root=None, batches_dir=None) -> dict`，经 `_call` 将 `SpecError` 转 `ToolError`。
- CLI 子命令 `import-rpc-evidence`：`--path` 必填，`--station` 可选，复用 `_add_common`（`--root/--batches-dir/--batch/--active/--json`）。

### 3.5 `evidence-record.schema.json`

`properties` 增加可选：`runId`、`station`、`model`、`digest`（均为 `string`）；`additionalProperties: false` 保持不变。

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
    text = path.strip() if isinstance(path, str) else ""
    if not text:
        raise SpecError("MCP_INVALID_INPUT", "path is required")
    if station is not None and (not isinstance(station, str) or not station.strip()):
        raise SpecError("MCP_INVALID_INPUT", "station must be a non-empty string")
    target = Path(text).expanduser().resolve()
    runs = rpc_evidence_mapper.discover_runs(target)
    current, _ = parse_step(batch_dir)
    ...
```

**签名一致性**: 与 DESIGN.md §4.3 一致 ✅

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

**签名一致性**: 与 DESIGN.md §4.4 一致 ✅

### 4.3 CLI

```text
python -m spec_workflow_mcp import-rpc-evidence --path D:\orca-main\agent-out --json
```

**签名一致性**: 与 DESIGN.md §4.5 一致 ✅

---

## 5. 兼容性

### 5.1 Python 版本兼容

| Python 版本 | 支持 | 说明                                                   |
| ----------- | ---- | ------------------------------------------------------ |
| 3.10 / 3.13 | ✅   | `from __future__ import annotations`；无 3.11+ 特性    |
| Windows     | ✅   | 本机实测（E1）；`pathlib` 路径                         |
| Linux/macOS | ✅   | 仅 stdlib/`pathlib`/`utf-8-sig`，无平台分支（E3 读码） |

### 5.2 向后兼容

- `evidence.append` 返回键与行为不变；旧记录无新字段仍可被 `read_report/read/status` 读取。
- `spec_record_evidence` 仅白名单新增 `cluster.task`，既有 kind 不变。
- 未修改既有 P-001~P-004 结论（仅 P-003 回写 P3-2/3 完成记录）。

---

## 6. 错误处理实施

| 错误场景（来自 DESIGN §7）                 | 异常类型                                         | 处理代码                                                                   | 测试                                                                                                          |
| ------------------------------------------ | ------------------------------------------------ | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `path` 空白 / `station` 空白               | `SpecError(MCP_INVALID_INPUT)`                   | `spec_service.import_rpc_evidence` 参数校验                                | `test_import_rpc_evidence_tool`（含 `path="  "` 与 `station="  "` 反例）                                      |
| 路径不存在 / 无 run / 非 `.agent-run.json` | `SpecError(RPC_RUN_NOT_FOUND)`                   | `rpc_evidence.discover_runs` / `read_run`                                  | `test_discover_missing_raises`、`test_invalid_runs_raise`、`test_import_rpc_evidence_tool`                    |
| 非法 JSON / 非对象 / 缺必需键 / 超 512KB   | `SpecError(RPC_RUN_INVALID)`                     | `rpc_evidence.read_run` / `map_run`                                        | `test_invalid_runs_raise`（坏 JSON/缺 digest/非对象/超 512KB）、`test_import_dedupes_and_reports_errors`      |
| 批量中单 run 失败                          | 记入 `errors`，`ok=false`                        | `spec_service.import_rpc_evidence` 循环 `except SpecError`                 | `test_import_dedupes_and_reports_errors`                                                                      |
| 工具层错误                                 | `ToolError("<CODE>: ...")`                       | `tools._call`                                                              | `test_import_rpc_evidence_tool`                                                                               |
| 记录超 64KB（`append_unique` 共用校验）    | `MCP_OUTPUT_TOO_LARGE`                           | `evidence._prepare`                                                        | `test_append_unique_hard_limit_raises`（及既有 `test_hard_limit_raises`）                                     |
| 写失败 / 判重读失败                        | `EVIDENCE_WRITE_FAILED` / `EVIDENCE_READ_FAILED` | `evidence.append_unique` 的 `except (OSError, Timeout)` / `_find_existing` | 未单独单测（只读目录/权限注入跨平台不稳定）；读码 E3 核对，`append_unique` 与 `append` 共用 `_prepare/_write` |

---

## 7. 不变式实施

| 不变式（来自 DESIGN §8） | 实施位置                                                                  | 验证方式                                                            |
| ------------------------ | ------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| I-1 只追加               | `evidence.append_unique` 仅 `open("a")`                                   | `test_append_unique_returns_existing`（重复不新增行）               |
| I-2 同 runId 至多一条    | FileLock 内 `_find_existing` + `_write`                                   | `test_append_unique_concurrent_single_row`（10 线程仅 1 行）        |
| I-3 既有 append 不变     | `_prepare/_write` 迁移原逻辑                                              | 既有 6 项回归 + 全量 59/59（初版 57 → 补测 59）                     |
| I-4 诚实降级             | `_station` 兜底 `unknown`；`errors` + `ok=false`                          | `test_station_precedence`、`test_import_dedupes_and_reports_errors` |
| I-5 边界                 | 变更仅 `examples/plugins/spec-workflow/**`                                | `git diff --stat`（提交前复核）                                     |
| I-6 跨平台               | `pathlib` + `utf-8-sig`；无平台分支                                       | 读码（E3）+ Windows 实测（E1）                                      |
| I-7 零新增依赖           | `rpc_evidence.py` 仅 `json/pathlib/typing`；`evidence.py` 沿用 `filelock` | 读码（E3）                                                          |

---

## 8. 测试策略

### 8.1 单元测试

| 模块           | 测试文件                              | 测试数（本批新增） | 说明                                                                                           |
| -------------- | ------------------------------------- | ------------------ | ---------------------------------------------------------------------------------------------- |
| `rpc_evidence` | `impl/mcp/tests/test_rpc_evidence.py` | 7（+7）            | 映射字段/station 优先级与截断/状态映射/坏输入（含超 512KB）/发现/服务层去重与错误汇总          |
| `evidence`     | `impl/mcp/tests/test_evidence.py`     | 9（+3）            | 既有 6 项 + `append_unique` 幂等、并发单行、64KB 超限                                          |
| `tools`        | `impl/mcp/tests/test_tools.py`        | 8（+2）            | 新工具导入/重复/非法参数（含空 station）/缺失路径 + `spec_record_evidence` 接受 `cluster.task` |
| 协议           | `impl/mcp/tests/test_mcp_protocol.py` | 1（改）            | `tools/list` 7 工具 + 调用新工具 `imported=1`                                                  |
| 合计           | —                                     | 59（47→59，+12）   | `python -m unittest discover -s examples/plugins/spec-workflow/impl/mcp/tests -v`              |

### 8.2 集成验证

- 真机导入：`python -m spec_workflow_mcp import-rpc-evidence --root F:\Spec_Workflow --batches-dir D:\orca-main\examples\plugins\spec-workflow\spec --batch p005-evidence-mapper --path D:\orca-main\agent-out --json`（7 个真实样本 → `cluster.task` 记录，读数见 [CHECKLIST.md](./CHECKLIST.md) FUNC-6 / [ACCEPTANCE.md](./ACCEPTANCE.md) §1）。
- 复跑幂等：同命令第二次 → `imported=0, skipped=7`，`evidenceCount` 不变。
- 回归：Python `unittest` 全量、Node `node --test`、子集文档校验、F 盘 `dc_validator`、`corepack pnpm check:changed`。

### 8.3 TDD 红→绿记录（Step 9）

| 阶段                | 读数                                                                                                                                                                                                                                                                                                                                                                                              |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 红（实现前）        | `test_rpc_evidence.py` → `Ran 1 test in 0.000s FAILED (errors=1)`（模块缺失）；`test_evidence.py` → `Ran 1 test in 0.000s FAILED (errors=1)`（`append_unique` 缺失）；`test_tools.py` → `Ran 7 tests in 0.066s FAILED (errors=1)`（`AttributeError: ... spec_import_rpc_evidence`）；`test_mcp_protocol.py` → `Ran 1 test in 1.417s FAILED (failures=1)`（工具列表缺 `spec_import_rpc_evidence`） |
| 绿（初版）          | `test_rpc_evidence.py` → `Ran 7 tests in 0.121s OK`；`test_evidence.py` → `Ran 8 tests in 0.637s OK`；`test_tools.py` → `Ran 7 tests in 0.083s OK`；`test_mcp_protocol.py` → `Ran 1 test in 1.476s OK`；全量 → `Ran 57 tests in 3.015s OK`；Node → `tests 11 / pass 11 / fail 0`                                                                                                                  |
| 绿（RULE-5 补测后） | Qwen 首轮 F-Q1/F-Q5 补测：超 512KB 用例、`station="  "` 反例、`MAX_STATION=32` 截断断言、`spec_record_evidence(kind="cluster.task")`、`append_unique` 64KB 超限 → 全量 `Ran 59 tests ... OK`；Node `tests 11 / pass 11 / fail 0`（读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1）                                                                                                                    |

---

## 9. 幻觉抑制审查（Step 6 Review）

### 9.1 依赖版本验证

- [x] 无新增第三方依赖（stdlib + 既有 `filelock==3.24.3`）
- [x] 无虚构库/函数（`json/pathlib/typing/filelock` 均为既有或 stdlib）

### 9.2 接口签名验证

- [x] 与 DESIGN §4.1~§4.6 一致；所有签名可实现

### 9.3 实施与设计对齐

- [x] 模块一一对应 DESIGN §3.2；无设计未覆盖的实施

### 9.4 低效操作排除

- [x] 单次目录遍历；读取前判大小；`files` 逐项存在性检查；去重单次顺序读

> 自查结论：P1=0 / P2=0；Step 6 独立复审见 [REVIEWS.md](./REVIEWS.md)。

---

## 10. 实施步骤

### Step 1: 写失败测试（红）

- 文件：`test_rpc_evidence.py`、`test_evidence.py`、`test_tools.py`、`test_mcp_protocol.py`
- 内容：映射/发现/服务层去重、`append_unique` 幂等与并发、工具调用、协议工具列表。
- 读数：4 个测试模块红（errors/failures，见 §8.3）。

### Step 2: 实现（绿）

- 文件：`rpc_evidence.py`、`evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、`evidence-record.schema.json`
- 读数：4 模块绿；初版全量 57/57（补测后 59/59）；Node 11/11。

### Step 3: 真机样本导入与文档

- 导入 `D:\orca-main\agent-out` 7 样本至 P-005 evidence；编写四文档 + 评审/验收/进度；回写 P-003/DEVLOG/README/USAGE/规范。

### Step 4: 门禁与复审

- 子集校验器 + F 盘 `dc_validator` + oxfmt + `check:changed` + Qwen RULE-5 复审。

---

## 11. 外部复用证据（P-187 / DC6）

> 外部复用: N/A（理由：本批仅使用既有 MCP 包内代码与 Python stdlib；`filelock` 为既有依赖，无新增外部依赖/上游代码/协议算法）

---

**Review 签字**: _________ 日期: _________

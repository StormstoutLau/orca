---
id: p007-ocr-evidence-mapper-IMPLEMENTATION
type: design
version: 1.0
status: verified
date: 2027-01-01
depends: [p007-ocr-evidence-mapper-DESIGN v1.0, p007-ocr-evidence-mapper-RESEARCH v1.0]
upstream: null
---

# P-007 实施：OCR 产物 → Spec evidence 转换器

> **Feature**: OCR `ocr review --format json|sarif` → Spec evidence 映射（`kind: ocr.review`）
> **创建日期**: 2027-01-01
> **状态**: verified（Step 5-6 实施文档；TDD 红→绿与合成样本导入读数见 §8）
> **Spec 步骤**: Step 5-6
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.0
> **判档**: **T1**——新增 MCP 工具/CLI、证据 kind 白名单与 OCR 映射模块。

---

## 1. 实施概述

实施五件事：① 新增 `impl/mcp/spec_workflow_mcp/ocr_evidence.py`（输出发现/读取/JSON 与 SARIF 映射/状态归一化/指纹/告警脱敏）；② `evidence.py` 将 `_redact` 公开为 `redact`（`append`/`append_unique` 行为不变）；③ `spec_service.py` 扩展 `EVIDENCE_KINDS` 加 `ocr.review` 并新增 `import_ocr_evidence` 编排（复用 `append_unique`）；④ `tools.py` 新增第 8 个 MCP 工具 `spec_import_ocr_evidence`（含 `ALLOWED` 白名单），`__main__.py` 新增 `import-ocr-evidence` 子命令；⑤ `schemas/evidence-record.schema.json` 增 OCR 可选字段与嵌套结构。

不改 Orca 核心 `src/`；不改 `D:\open-code-review-main`；不新增第三方依赖；不改既有 `append`/`append_unique`/`read_report`/`read` 语义。

---

## 2. 工程细节

### 2.1 技术栈

| 组件   | 技术                                            | 版本                | 验证状态                                                          |
| ------ | ----------------------------------------------- | ------------------- | ----------------------------------------------------------------- |
| 语言   | Python（stdlib：json/hashlib/pathlib/argparse） | ≥3.10               | CI matrix 存在但 fork workflow 已禁用（E3）；Windows 本机 3.13 E1 |
| 文件锁 | `filelock`（既有依赖，仅 `evidence.py` 使用）   | 3.24.3（pyproject） | ✅ 既有 `evidence.py` 使用                                        |
| 测试   | Python `unittest`                               | stdlib              | ✅ `tests/` discover                                              |
| Schema | JSON Schema 2020-12（文档化，运行时不加载）     | —                   | ✅ 既有 `impl/schemas/`                                           |

### 2.2 依赖版本验证

无新增第三方依赖（`外部复用: N/A`，见 §11）；仅使用既有 `filelock` 与 stdlib。

### 2.3 文件结构

```text
examples/plugins/spec-workflow/
├── impl/
│   ├── mcp/spec_workflow_mcp/
│   │   ├── ocr_evidence.py          # 新增：OCR JSON/SARIF 发现/读取/映射
│   │   ├── evidence.py              # 修改：_redact → 公开 redact（行为不变）
│   │   ├── spec_service.py          # 修改：EVIDENCE_KINDS + import_ocr_evidence
│   │   ├── tools.py                 # 修改：spec_import_ocr_evidence + ALLOWED
│   │   └── __main__.py              # 修改：import-ocr-evidence 子命令
│   ├── mcp/tests/
│   │   ├── test_ocr_evidence.py     # 新增：9 测试
│   │   ├── test_tools.py            # 修改：+2 工具测试（含 ocr.review kind）
│   │   └── test_mcp_protocol.py     # 修改：工具列表 8 项 + 调用新工具
│   └── schemas/evidence-record.schema.json  # 修改：+OCR 可选字段与嵌套结构
└── spec/p007-ocr-evidence-mapper/   # 本批四文档 + 评审/验收/进度
```

---

## 3. 模块实施

### 3.1 `ocr_evidence.py`

#### 职责

纯函数式映射层：发现 OCR 输出文件、读取并解析 JSON/SARIF、生成 `ocr.review` evidence 记录；不写文件、不解析 batch。

#### 接口签名

```python
KIND = "ocr.review"
TOOL = "ocr.review"
MAX_FILE_BYTES = 512 * 1024
MAX_FINDINGS = 20
MAX_FILES = 50
MAX_WARNINGS = 10
MAX_PATH = 260
MAX_TEXT = 128
MAX_MESSAGE = 200
SUFFIXES = {".json", ".sarif"}
OK_STATUSES = {"success", "complete", "skipped", "completed_with_warnings"}
SARIF_SEVERITY = {"error": "high", "warning": "medium", "note": "low"}
SEVERITY_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1}
FINGERPRINT_KEY = "ocrFinding/v1"

def discover_outputs(path: Path) -> list[Path]: ...
def read_output(path: Path) -> tuple[dict[str, Any], bytes]: ...
def map_output(path: Path, *, batch: str, step: int) -> dict[str, Any]: ...
```

#### 实施要点

- `discover_outputs`：单文件仅接受 `.json`/`.sarif`（大小写不敏感）；目录取直接子文件中后缀合法且非 `.` 开头者按文件名排序；无结果/路径不存在抛 `OCR_RUN_NOT_FOUND`；`iterdir` 抛 `OSError` → `OCR_RUN_INVALID`。
- `read_output`：`stat().st_size > 512KB` 先抛 `OCR_RUN_INVALID`（`exceeds`）；`utf-8-sig` 解码（兼容 BOM）；非法 JSON/非对象 → `OCR_RUN_INVALID`；缺文件 → `OCR_RUN_NOT_FOUND`。
- `map_output`：`digest="sha256:" + sha256(raw)`；含 `runs` → `_map_sarif`；含 `status`/`manifest`/`comments` → `_map_json`；否则 `OCR_RUN_INVALID`。
- `_map_json`：`ocrStatus = status or manifest.terminal_state`（空 → `OCR_RUN_INVALID`）；`comments` 缺失/null 视为 `[]`，非 list → `OCR_RUN_INVALID`；`status ∈ OK_STATUSES → ok` 否则 `failed`；`llm.model/provider`、`trace_id`、`session_id` 缺失记 `unknown`；`runId = trace_id or ocr-<digest[7:23]>`；`findings` 由 `comments[]` 映射（非对象忽略）；`files` 去重保序截 50；`summary` 映射 `usage`（仅非 bool int + elapsed）与 `budgetExceeded`（仅 true）；`warnings[]` 格式化为 `file: message` 或纯 message 并脱敏截 200；`findingCount` 为映射后总数，`findings` 截 20。
- `_map_sarif`：`version == "2.1.0"` 否则 `OCR_RUN_INVALID`；`runs` 非空且元素均为对象；遍历全部 runs 汇总 `results`（某 run `results` 非 list → `OCR_RUN_INVALID`）；全部 run 的 `invocations[0].executionSuccessful is True` → `success/ok`，任一缺失/false → `failed/failed`；`region.startLine` 缺省默认 1、`region.endLine` 缺省回退 `startLine`；`ruleId` → `category`；`level` 映射 `error/warning/note → high/medium/low`，缺省/空默认 `warning`（→`medium`），其余 `unknown`；`partialFingerprints["ocrFinding/v1"]` 经 `_clean` 脱敏截 80，否则自算 16hex；`toolExecutionNotifications[].message.text` → `warnings[]`；`model/provider/traceId/sessionId` 恒 `unknown`；`runId=ocr-<digest[7:23]>`。
- `_build`：`disposition` 恒 `"unrecorded"`；`summary` 为 `OCR <ocrStatus> <runId>, findings=<n>, max=<sev|none>, files=<n>, model=<model>, provider=<provider>` + 可选 `, warnings=<总数>` + 可选 `, budget=exceeded`；最高严重度按 `critical > high > medium > low`。
- 脱敏：`message`/`warnings` 文本经 `evidence.redact`（`SECRET_RE` → `[REDACTED]`）。

#### 低效操作排除

| 潜在低效              | 排除措施                                             |
| --------------------- | ---------------------------------------------------- |
| 目录扫描重复遍历      | `discover_outputs` 一次 `iterdir` + 排序             |
| 读取超大文件          | 先 `stat().st_size` 判 512KB 上限再读                |
| 重复路径入 `files`    | `_files` 用列表去重（单批 findings 数量级小）        |
| 同一 `runId` 重复写盘 | `append_unique` 锁内判重，命中直接返回既有记录不写行 |

### 3.2 `evidence.py`

- `_redact` 重命名为公开 `redact`（函数体不变），`_prepare` 内调用同步改名。
- `append`/`append_unique`/`read_report`/`read` 逻辑与返回结构不变。

### 3.3 `spec_service.py`

- 导入 `ocr_evidence as ocr_evidence_mapper`；`EVIDENCE_KINDS` 增 `"ocr.review"`（`spec_record_evidence` 同步接受该 kind）。
- 新增 `import_ocr_evidence(...)`：解析 batch/step → `discover_outputs` → 逐文件 `map_output` + `append_unique(key="runId")` → 汇总 `{ok, batch, step, path, imported, skipped, failed, evidenceCount, records, errors}`；单文件 `SpecError` 进 `errors`（`{file, code, message}`）继续；`ok = not errors`。
- 参数校验：`path` 空白 → `MCP_INVALID_INPUT`（`path is required`）。

### 3.4 `tools.py` / `__main__.py`

- `ALLOWED["spec_import_ocr_evidence"] = {"path", "batch", "root", "batches_dir"}`。
- `@mcp.tool() def spec_import_ocr_evidence(path, batch=None, root=None, batches_dir=None) -> dict`，经 `_call` 将 `SpecError` 转 `ToolError`。
- CLI 子命令 `import-ocr-evidence`：`--path` 必填，复用 `_add_common`（`--root/--batches-dir/--batch/--active/--json`）。

### 3.5 `evidence-record.schema.json`

`properties` 增加可选：`provider`、`traceId`、`sessionId`、`ocrStatus`、`findingCount`（integer ≥0）、`disposition`、`findings`（array maxItems 20，items 对象含 `path/startLine/endLine/category/severity/message/fingerprint`，`additionalProperties: false`）、`usage`（对象含 7 个 int + `elapsed`，`additionalProperties: false`）、`budgetExceeded`（boolean）、`warnings`（array maxItems 10）；顶层 `additionalProperties: false` 保持不变。

---

## 4. 接口实施

### 4.1 服务层

```python
def import_ocr_evidence(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    path: str = "",
    batches_dir: str | None = None,
) -> dict[str, Any]:
    _, _, batch_dir = _resolve(root_arg, batches_dir, batch, active)
    text = path.strip() if isinstance(path, str) else ""
    if not text:
        raise SpecError("MCP_INVALID_INPUT", "path is required")
    target = Path(text).expanduser().resolve()
    outputs = ocr_evidence_mapper.discover_outputs(target)
    current, _ = parse_step(batch_dir)
    ...
```

**签名一致性**: 与 DESIGN.md §4.2 一致 ✅

### 4.2 MCP 工具

```python
@mcp.tool()
def spec_import_ocr_evidence(
    path: str,
    batch: str | None = None,
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict:
    """Import OCR review outputs (.json or .sarif) into batch evidence as ocr.review."""
    return _call(spec_service.import_ocr_evidence, root, batch, None, path, batches_dir)
```

**签名一致性**: 与 DESIGN.md §4.3 一致 ✅

### 4.3 CLI

```text
python -m spec_workflow_mcp import-ocr-evidence --path D:\orca-main\.build\p007-ocr-fixtures --batch p007-ocr-evidence-mapper --json
```

**签名一致性**: 与 DESIGN.md §4.4 一致 ✅

---

## 5. 兼容性

### 5.1 Python 版本兼容

| Python 版本 | 支持 | 说明                                                                                                                    |
| ----------- | ---- | ----------------------------------------------------------------------------------------------------------------------- |
| 3.10 / 3.13 | ✅   | `from __future__ import annotations`；无 3.11+ 特性；CI matrix 3.10/3.13 既有但已禁用（当前提交 E3 读码），本机 3.13 E1 |
| Windows     | ✅   | 本机实测（E1）；`pathlib` 路径                                                                                          |
| Linux/macOS | ✅   | 仅 stdlib/`pathlib`/`utf-8-sig`，无平台分支（E3 读码）                                                                  |

### 5.2 向后兼容

- `evidence.append`/`append_unique` 返回键与行为不变；旧记录无新字段仍可被 `read_report/read/status` 读取。
- `spec_record_evidence` 仅白名单新增 `ocr.review`，既有 kind 不变。
- `spec_import_rpc_evidence`/`import-rpc-evidence` 行为不变（仅 `EVIDENCE_KINDS` 集合扩大）。
- 未修改既有 P-001~P-006 结论（仅回写 P-003/DEVLOG/README/USAGE/规范）。

---

## 6. 错误处理实施

| 错误场景（来自 DESIGN §7）                                         | 异常类型                                         | 处理代码                                                                   | 测试                                                                                          |
| ------------------------------------------------------------------ | ------------------------------------------------ | -------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `path` 空白                                                        | `SpecError(MCP_INVALID_INPUT)`                   | `spec_service.import_ocr_evidence` 参数校验                                | `test_import_ocr_evidence_tool`                                                               |
| 路径不存在 / 目录无输出 / 非 `.json`/`.sarif` 文件                 | `SpecError(OCR_RUN_NOT_FOUND)`                   | `ocr_evidence.discover_outputs` / `read_output`                            | `test_discover_missing_raises`、`test_invalid_outputs_raise`、`test_import_ocr_evidence_tool` |
| 非法 JSON / 非对象 / 未识别结构 / 缺 `status` / `comments` 非 list | `SpecError(OCR_RUN_INVALID)`                     | `ocr_evidence.read_output` / `_map_json` / `map_output`                    | `test_invalid_outputs_raise`、`test_import_dedupes_and_reports_errors`                        |
| SARIF `version` 非 2.1.0 / `runs` 空 / `results` 非 list           | `SpecError(OCR_RUN_INVALID)`                     | `ocr_evidence._map_sarif`                                                  | `test_invalid_outputs_raise`                                                                  |
| 文件超 512KB                                                       | `SpecError(OCR_RUN_INVALID)`                     | `ocr_evidence.read_output`（`exceeds`）                                    | `test_invalid_outputs_raise`                                                                  |
| 批量中单文件失败                                                   | 记入 `errors`，`ok=false`                        | `spec_service.import_ocr_evidence` 循环 `except SpecError`                 | `test_import_dedupes_and_reports_errors`                                                      |
| 工具层错误                                                         | `ToolError("<CODE>: ...")`                       | `tools._call`                                                              | `test_import_ocr_evidence_tool`                                                               |
| 记录超 64KB（`append_unique` 共用校验）                            | `MCP_OUTPUT_TOO_LARGE`                           | `evidence._prepare`                                                        | 既有 `test_append_unique_hard_limit_raises`（OCR 映射层截断策略避免触发）                     |
| 写失败 / 判重读失败                                                | `EVIDENCE_WRITE_FAILED` / `EVIDENCE_READ_FAILED` | `evidence.append_unique` 的 `except (OSError, Timeout)` / `_find_existing` | 未单独单测（只读目录/权限注入跨平台不稳定）；读码 E3 核对，与 P-005 共用同一路径              |

---

## 7. 不变式实施

| 不变式（来自 DESIGN §8） | 实施位置                                                                               | 验证方式                                                                                                                             |
| ------------------------ | -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| I-1 只追加               | `evidence.append_unique` 仅 `open("a")`                                                | `test_import_dedupes_and_reports_errors`（重复不新增行）；CLI 重跑 `skipped=3`、`evidenceCount=3`                                    |
| I-2 同 runId 至多一条    | FileLock 内 `_find_existing` + `_write`（复用 P-005）                                  | `test_import_dedupes_and_reports_errors`（同 trace 第二文件 duplicate）+ 既有 `test_append_unique_concurrent_single_row`             |
| I-3 既有 append 不变     | `_redact` → `redact` 仅改名，`_prepare` 逻辑不变                                       | 既有 `test_evidence.py` 9/9 回归 + 全量 70/70                                                                                        |
| I-4 诚实降级             | 缺失字段 `unknown`；`disposition=unrecorded`；未知状态 `failed`；`errors` + `ok=false` | `test_status_mapping_fail_closed_and_warnings`、`test_sarif_invocation_status_fail_closed`、`test_import_dedupes_and_reports_errors` |
| I-5 边界                 | 变更仅 `examples/plugins/spec-workflow/**`                                             | `git diff --stat`（提交前复核）                                                                                                      |
| I-6 跨平台               | `pathlib` + `utf-8-sig`；无平台分支                                                    | 读码（E3）+ Windows 实测（E1，fixture 含 BOM）                                                                                       |
| I-7 零新增依赖           | `ocr_evidence.py` 仅 `hashlib/json/pathlib/typing` + 包内 `errors/evidence`            | 读码（E3）                                                                                                                           |

---

## 8. 测试策略

### 8.1 单元测试

| 模块           | 测试文件                              | 测试数（本批新增） | 说明                                                                                                                                   |
| -------------- | ------------------------------------- | ------------------ | -------------------------------------------------------------------------------------------------------------------------------------- |
| `ocr_evidence` | `impl/mcp/tests/test_ocr_evidence.py` | 9（+9）            | JSON 映射/状态 fail-closed/findings 上限与 runId 回退/SARIF 映射与指纹/SARIF invocation fail-closed/非法输入/发现/服务层去重与错误汇总 |
| `tools`        | `impl/mcp/tests/test_tools.py`        | 10（+2）           | 新工具导入/重复/非法参数/缺失路径 + `spec_record_evidence` 接受 `ocr.review`                                                           |
| 协议           | `impl/mcp/tests/test_mcp_protocol.py` | 1（改）            | `tools/list` 8 工具 + 调用新工具 `imported=1`                                                                                          |
| 合计           | —                                     | 70（59→70，+11）   | `python -m unittest discover -s examples/plugins/spec-workflow/impl/mcp/tests -v`                                                      |

### 8.2 集成验证

- 合成 fixture 导入：`python -m spec_workflow_mcp import-ocr-evidence --root F:\Spec_Workflow --batches-dir D:\orca-main\examples\plugins\spec-workflow\spec --batch p007-ocr-evidence-mapper --path D:\orca-main\.build\p007-ocr-fixtures --json`（3 个合成文件 → 3 条 `ocr.review` 记录，读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1）。
- 复跑幂等：同命令第二次 → `imported=0, skipped=3`，`evidenceCount` 不变。
- 回归：Python `unittest` 全量、Node `node --test`、子集文档校验、F 盘 `dc_validator`、`corepack pnpm check:changed`。

### 8.3 TDD 红→绿记录（Step 9）

| 阶段                   | 读数                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 红（实现前）           | `test_ocr_evidence.py` → `Ran 1 test in 0.000s FAILED (errors=1)`（`ImportError: cannot import name 'ocr_evidence'`）；`test_tools.py` → `Ran 10 tests in 0.116s FAILED (errors=2)`（`invalid kind: ocr.review` + `AttributeError: ... spec_import_ocr_evidence`）；`test_mcp_protocol.py` → `Ran 1 test in 1.479s FAILED (failures=1)`（工具列表缺 `spec_import_ocr_evidence`）                                                                                                                                                                                 |
| 绿（初版）             | `test_ocr_evidence.py` → `Ran 9 tests in 0.075s OK`；`test_tools.py` → `Ran 10 tests in 0.129s OK`；`test_mcp_protocol.py` → `Ran 1 test in 1.660s OK`；全量 → `Ran 70 tests in 3.481s OK`；Node → `tests 11 / pass 11 / fail 0`                                                                                                                                                                                                                                                                                                                                 |
| 绿（RULE-5 补断言后）  | 首轮 R5-3：在既有 3 个测试中补 `MAX_WARNINGS=10`（11 条 warnings → 10 条 + `warnings=11`）、`MAX_FILES=50`（55 findings → 50 files）、后缀大小写不敏感（`upper.JSON`）断言 → `test_ocr_evidence.py` `Ran 9 tests in 0.196s OK`；全量 `Ran 70 tests in 3.551s OK`；Node `tests 11 / pass 11 / fail 0`                                                                                                                                                                                                                                                             |
| 后续（2027-01-02）     | 真实 OCR 运行 findings 修复两处 SARIF 映射（`endLine` 缺省回退 `startLine`；多 run 汇总 + 全 run invocation fail-closed）；在既有 `test_sarif_invocation_status_fail_closed` 补断言（`endLine=7`、双 run `findingCount=3`/`files` 含第二 run、第二 run false → failed）→ `test_ocr_evidence.py` `Ran 9 tests in 0.100s OK`；全量 `Ran 70 tests in 3.299s OK`；Node 11/11                                                                                                                                                                                         |
| 后续（2027-01-02 low） | 修复 OCR findings 的 4 个 low：`discover_outputs` 包装 `iterdir` `OSError` → `OCR_RUN_INVALID`；SARIF 外部指纹经 `_clean` 脱敏；`level` 缺省/空默认 `warning`（→`medium`）；`region.startLine` 缺省默认 1；在既有 `test_sarif_invocation_status_fail_closed` / `test_discover_missing_raises` 补断言（缺 `level`→`medium`、`token=secret123`→`token=[REDACTED]`、region `{}`→`startLine=1`/`endLine=1`、无 region 仍 `0`、`iterdir` OSError→`OCR_RUN_INVALID`）→ `test_ocr_evidence.py` `Ran 9 tests in 0.100s OK`；全量 `Ran 70 tests in 3.249s OK`；Node 11/11 |

---

## 9. 幻觉抑制审查（Step 6 Review）

### 9.1 依赖版本验证

- [x] 无新增第三方依赖（stdlib + 既有 `filelock==3.24.3`）
- [x] 无虚构库/函数（`hashlib/json/pathlib/typing/filelock` 均为既有或 stdlib）

### 9.2 接口签名验证

- [x] 与 DESIGN §4.1~§4.5 一致；所有签名可实现

### 9.3 实施与设计对齐

- [x] 模块一一对应 DESIGN §3.2；无设计未覆盖的实施

### 9.4 低效操作排除

- [x] 单次目录遍历；读取前判大小；`files` 去重保序；去重单次顺序读

> 自查结论：P1=0 / P2=0；Step 6 独立复审见 [REVIEWS.md](./REVIEWS.md)。

---

## 10. 实施步骤

### Step 1: 写失败测试（红）

- 文件：`test_ocr_evidence.py`（新增）、`test_tools.py`、`test_mcp_protocol.py`
- 内容：JSON/SARIF 映射与状态、findings 上限与 runId 回退、非法输入、发现、服务层去重、工具调用、协议工具列表。
- 读数：3 个测试模块红（errors/failures，见 §8.3）。

### Step 2: 实现（绿）

- 文件：`ocr_evidence.py`、`evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、`evidence-record.schema.json`
- 读数：3 模块绿；全量 70/70；Node 11/11。

### Step 3: 合成样本导入与文档

- 生成 `.build/p007-ocr-fixtures/{result.json,partial.json,report.sarif}`（合成，经本地 `.git/info/exclude` 排除），CLI 导入 P-007 evidence（3 条 `ocr.review`）；编写四文档 + 评审/验收/进度；回写 P-003/DEVLOG/README/USAGE/规范。

### Step 4: 门禁与复审

- 子集校验器 + F 盘 `dc_validator` + oxfmt + `check:changed` + Qwen RULE-5 复审。

### Step 5: 后续变更（2027-01-02，真实产物导入 + SARIF 修复）

- 真实 OCR 产物：OCR v1.15.7 经 A 站 halogen Qwen（`127.0.0.1:18083`，`protocol=openai`，`model=qwen3.8-flash-next`，`timeout_sec=900`，`OCR_NO_UPDATE=1`）对 `fe1312f4` 运行 `ocr review --commit HEAD --format json --audience agent --concurrency 4 --timeout 30` → `status=complete`、5 findings、10m7s、1,032,916 tokens；产物 `.build/p007-real-ocr/result-qwen2.json`（本地 `.git/info/exclude` 排除）。
- 导入：`import-ocr-evidence` 追加第 4 行 `ev-90d109115c3e`（step=7，2,826 bytes），重跑 `skipped=1` 幂等，`evidenceCount=4`。
- 修复 OCR 指出的 2 个 medium：`_finding_sarif` `endLine` 缺省回退 `startLine`；`_map_sarif` 遍历全部 runs 且全 run invocation 成功才 `ok`；既有测试补断言，70/70 绿；文档同步（RESEARCH/DESIGN/CHECKLIST/ACCEPTANCE §7/PROGRESS/REVIEWS/P-003/P-006）。
- 真实 SARIF 取证（2 次运行）：`--commit HEAD`（`e3f389ab`，1 文件 112s，空 `results=[]`）→ 导入第 5 行 `ev-b75da6b55330`；`--commit fe1312f4`（2 findings：`warning→medium`/`note→low` + `ocrFinding/v1` 指纹）→ 导入第 6 行 `ev-f0ecc59f7fe8`；`evidenceCount=6`；详见 ACCEPTANCE §7.3。

### Step 6: 后续变更（2027-01-02，4 个 low 修复）

- `ocr_evidence.py`：`discover_outputs` 捕获 `iterdir` `OSError` → `OCR_RUN_INVALID`；`_finding_sarif` 指纹改经 `_clean` 脱敏截 80；`level` 缺省/空默认 `warning`；`region.startLine` 缺省默认 1。
- 测试：既有 `test_sarif_invocation_status_fail_closed` 与 `test_discover_missing_raises` 补断言（测试数不变 9 / 全量 70/70，3.249s；Node 11/11）。
- 文档同步：DESIGN §6.2/§6.4/§7、RESEARCH §3.2.3、ACCEPTANCE §7.2/§7.3/§7.4、CHECKLIST §8.2/§11、PROGRESS、REVIEWS、P-003 §19、DEVLOG。

### Step 7: 真实 SARIF `partial` 取证（2027-01-02，关闭剩余 E5）

- 运行：`OCR_NO_UPDATE=1 ocr review --commit fe1312f4 --format sarif --audience agent --concurrency 4 --timeout 30 --max-tokens-budget 600000` → `terminal_state=partial`（session `1b108fc1-ce5b-49f0-86b6-1b6431a1b51f`，6 selected/4 completed/2 failed budget，336.8s）；产物 `report-qwen-partial.sarif` 9,267 bytes：`executionSuccessful=true` + `toolExecutionNotifications` 3 条 warning + `results=3`。
- mapper 映射：`status=ok`、`ocrStatus=success`、`findingCount=3`、`warnings=3`（验证登记有损行为）；导入第 7 行 `ev-3ea8857d28b9`（`runId=ocr-c473128bdda848a5`，2,367 bytes），`evidenceCount=7`；E5 关闭（ACCEPTANCE §7.5）。
- 文档同步：ACCEPTANCE §7/§7.5、DESIGN §6.4/§11.1、RESEARCH §3.2.3/§4.3/§5.1/§6.4、CHECKLIST、PROGRESS、REVIEWS、P-003 §19、P-006 U-1、DEVLOG。

---

## 11. 外部复用证据（P-187 / DC6）

> 外部复用: N/A（理由：本批仅使用既有 MCP 包内代码与 Python stdlib；`filelock` 为既有依赖，无新增外部依赖/上游代码/协议算法）

---

**Review 签字**: _________ 日期: _________

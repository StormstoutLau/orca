---
id: p007-ocr-evidence-mapper-DESIGN
type: design
version: 1.0
status: verified
date: 2027-01-01
depends: [p007-ocr-evidence-mapper-RESEARCH v1.0, SPEC-PROCESS v1.8.2]
upstream: null
---

# P-007 设计：OCR 产物 → Spec evidence 转换器

> **Feature**: OCR `ocr review --format json|sarif` → Spec evidence 映射（`kind: ocr.review`）
> **创建日期**: 2027-01-01
> **状态**: verified（Step 3-4 完成；RULE-5 复审见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)）
> **Spec 步骤**: Step 3-4
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.0

---

## 1. 设计目标

1. 新增**纯映射模块** `ocr_evidence.py`：从 OCR JSON（`--format json`）或 SARIF 2.1.0（`--format sarif`）提取 `runId/digest/ocrStatus/status/model/provider/traceId/sessionId/findings/disposition/usage/warnings`，产出 `kind: ocr.review` 的 evidence 记录。
2. 复用 `evidence.append_unique`：同一 `runId` 在 `agent-tool.jsonl` 至多一条记录，重复导入返回既有记录且不新增行。
3. 新增 **MCP 工具** `spec_import_ocr_evidence` 与 **CLI** `import-ocr-evidence`，并在 `EVIDENCE_KINDS` 加入 `ocr.review`，使 `spec_evidence` 可直接读取 OCR 审查结果。
4. 保持既有证据链路与 Orca 核心边界：不改 `evidence.append` 语义（仅将 `_redact` 公开为 `redact`）、不改 `src/`、不新增第三方依赖。

---

## 2. 设计依据

### 2.1 调研结论

| 调研发现                                                                                | 设计决策                                                                                                                                                                                                    | 引用                 |
| --------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- |
| JSON/SARIF 字段锚点齐备；P-006 §4.2.1 字段表可逐项落地                                  | 新增 `ocr_evidence.py` 解析 JSON 与 SARIF 双格式，映射到统一 `ocr.review` 记录                                                                                                                              | RESEARCH §3.2/§3.3   |
| 状态语义：manifest terminal_state 或 warnings 派生；budget 不覆盖 status                | 归一化 `status`：`success/complete/skipped/completed_with_warnings`→`ok`；`partial/completed_with_errors/failed/未知`→`failed`（fail-closed）；保留 `ocrStatus`                                             | RESEARCH §3.2.1/§4.1 |
| `sarif.go` 中 partial/skipped 仍 `executionSuccessful=true`；`error` 合并 critical/high | SARIF 状态由全部 runs 的 `invocations[0].executionSuccessful is True` 推导（任一缺失/false→failed）；`runs[]` 全量汇总、`endLine` 缺省回退 `startLine`（2027-01-02 修复）；partial/skipped 与严重度有损登记 | RESEARCH §3.2.2/§4.3 |
| JSON `comments[]` 无指纹，SARIF 有 `ocrFinding/v1`                                      | JSON 自算 `sha256(path                                                                                                                                                                                      | startLine            | endLine | category | content)[:16]`；SARIF 取 `ocrFinding/v1` 缺失自算 | RESEARCH §3.2.2/§4.1 |
| OCR 产物无采纳信号；P-006 论文锚点要求 disposition 字段                                 | `disposition` 固定 `"unrecorded"`（诚实不伪造）                                                                                                                                                             | RESEARCH §3.3/§4.1   |
| `append_unique` 已按任意行 `runId` 锁内判重                                             | 复用 `append_unique(key="runId")`；`runId=trace_id` 否则 `ocr-<digest 前 16hex>`                                                                                                                            | RESEARCH §3.1/§4.1   |
| PowerShell/多来源文件可能带 UTF-8 BOM；无真实产物（E5）                                 | `utf-8-sig` 解码、512KB 上限、坏文件进 `errors`；合成 fixture 验收并在文档标注 E5                                                                                                                           | RESEARCH §3.2.3/§6.2 |

### 2.2 相关 ADR

| ADR                                                          | 关系                                             |
| ------------------------------------------------------------ | ------------------------------------------------ |
| `F:\Spec_Workflow\adr\ADR-0007-unified-document-contract.md` | DC1-DC6 文档契约；本批四文档遵循                 |
| `F:\Spec_Workflow\adr\ADR-0012`                              | E1 可复算变体；本批验收读数遵循                  |
| P-001 不变式 I-2（不改 Orca 核心）                           | 本批变更仅限 `examples/plugins/spec-workflow/**` |

**ADR-0010 三问（新增面：`ocr_evidence.py`、`spec_import_ocr_evidence`、`import-ocr-evidence`）**：

1. **放哪层**：Layer-1（插件 MCP 包与 CLI），不进入 Orca 核心，不改 `src/`。
2. **激活条件**：仅当显式调用 MCP 工具 `spec_import_ocr_evidence` 或 CLI `import-ocr-evidence` 时执行；不挂在 `spec_status`/`spec_evidence` 读路径上。
3. **未激活副作用 = 0**：不调用时无文件写入、无网络、无进程；既有工具/worker 行为不变。

判定：三问通过。

### 2.3 职责边界

| 组件                                       | 负责                                                                                                                             | 不负责                                       |
| ------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| `ocr_evidence.py`                          | 发现输出文件、读取/解析 JSON 与 SARIF、状态/字段/指纹映射、告警与脱敏                                                            | 不写文件、不解析 batch、不统计 evidenceCount |
| `evidence.py`（`redact`）                  | 公开既有脱敏函数供 `ocr_evidence` 复用 findings/warnings 文本                                                                    | 不改 `append`/`append_unique` 行为           |
| `spec_service.py`（`import_ocr_evidence`） | 解析 batch/step、遍历输出文件、调用映射与幂等追加、汇总结果与 errors                                                             | 不做 JSON/SARIF 解析细节、不决定字段映射     |
| `tools.py` / `__main__.py`                 | 暴露第 8 个 MCP 工具与 CLI 子命令；参数白名单                                                                                    | 不含业务逻辑                                 |
| `evidence-record.schema.json`              | 文档化 OCR 记录字段（增 `provider/traceId/sessionId/ocrStatus/findingCount/disposition/findings/usage/budgetExceeded/warnings`） | 运行时不加载                                 |

---

## 3. 架构设计

### 3.1 整体架构

```text
OCR result.json / *.sarif
        │  (utf-8-sig JSON, ≤512KB, sha256 digest)
        ▼
ocr_evidence.discover_outputs(path) ──► [file, ...]（按文件名排序）
        │
        ▼
ocr_evidence.map_output(file, batch, step) ──► record(ocr.review)
        │  JSON: status/comments/llm/summary/warnings/manifest
        │  SARIF: version/runs[].results/invocations
        ▼
spec_service.import_ocr_evidence(...)
        │  evidence.append_unique(batch_dir, record, key="runId", value=runId)
        ▼
<batch>/evidence/agent-tool.jsonl ──► spec_evidence / spec_status.evidenceCount
```

### 3.2 模块划分

| 模块                                | 职责                                                         | 输入                                 | 输出                                              | 依赖                                |
| ----------------------------------- | ------------------------------------------------------------ | ------------------------------------ | ------------------------------------------------- | ----------------------------------- |
| `ocr_evidence.py`（新）             | 输出发现、读取/解析、JSON/SARIF 映射、状态归一化、指纹、脱敏 | `path`、`batch`、`step`              | evidence record dict / `list[Path]` / `SpecError` | stdlib、`errors`、`evidence.redact` |
| `evidence.py`（改）                 | `_redact` 公开为 `redact`；`append`/`append_unique` 行为不变 | `text`                               | 脱敏文本                                          | `re`                                |
| `spec_service.py`（改）             | `EVIDENCE_KINDS` 加 `ocr.review`；编排导入与汇总             | `root/batch/active/path/batches_dir` | 导入汇总 dict / `SpecError`                       | `paths`、`evidence`、`ocr_evidence` |
| `tools.py`（改）                    | `spec_import_ocr_evidence` 工具 + `ALLOWED` 白名单           | 工具参数                             | `dict` / `ToolError`                              | `spec_service`                      |
| `__main__.py`（改）                 | `import-ocr-evidence` 子命令                                 | `--path/--batch/...`                 | stdout JSON / exit code                           | `spec_service`                      |
| `evidence-record.schema.json`（改） | 文档化 OCR 新增可选字段与嵌套结构                            | —                                    | JSON Schema                                       | —                                   |

### 3.3 数据流

1. 调用方给出 `path`（单个 `.json`/`.sarif` 文件，或包含输出文件的目录）。
2. `discover_outputs(path)` 解析为文件列表：单文件仅接受 `.json`/`.sarif`（大小写不敏感）；目录取直接子文件中后缀为 `.json`/`.sarif` 且非 `.` 开头者并按文件名排序；无结果抛 `OCR_RUN_NOT_FOUND`。
3. 对每个文件：`map_output` 读取原始字节（≤512KB、`utf-8-sig` 解码），计算 `digest=sha256:<64hex>`；按顶层键识别格式：含 `runs` → SARIF；含 `status`/`manifest`/`comments` → JSON；否则 `OCR_RUN_INVALID`。
4. JSON 映射：`status`（或回退 `manifest.terminal_state`）→ `ocrStatus` 与归一化 `status`；`llm` → `model/provider`；`trace_id`/`session_id` → `traceId/sessionId`；`comments` → `findings`/`files`/`findingCount`；`summary` → `usage` + `budgetExceeded`；`warnings` → `warnings[]`；`runId=trace_id` 否则 `ocr-<digest 前 16hex>`。
5. SARIF 映射：校验 `version=="2.1.0"` 与 `runs` 为非空对象列表；遍历全部 runs 汇总 `results` → `findings`/`files`（某 run 的 `results` 非 list → `OCR_RUN_INVALID`）；全部 run 的 `invocations[0].executionSuccessful is True` → `ok`/`success`，任一缺失/false → `failed`/`failed`（fail-closed）；各 run 的 `toolExecutionNotifications[].message.text` → `warnings[]`；`region.endLine` 缺省回退 `startLine`；`model/provider/traceId/sessionId` 记 `unknown`；`runId=ocr-<digest 前 16hex>`。
6. `append_unique` 以 `runId` 为键在锁内判重：已存在 → `duplicate: true`（不写行）；不存在 → 追加一行。汇总返回 `imported/skipped/failed/evidenceCount/records/errors`；单文件 `SpecError` 记入 `errors` 并继续后续文件。

### 3.4 控制流

- 读路径（`spec_evidence`/`spec_status`）保持只读，不触发导入。
- 写路径仅在 `import_ocr_evidence` 内发生，且每文件一次 `append_unique`。
- CLI 与 MCP 工具均委托 `spec_service.import_ocr_evidence`，无重复逻辑。

---

## 4. 接口定义

### 4.1 `ocr_evidence.py`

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

### 4.2 `spec_service.py`

```python
EVIDENCE_KINDS = {
    "agent.step", "agent.note", "gate", "audit", "tool.after", "cluster.task", "ocr.review",
}

def import_ocr_evidence(
    root_arg: str | None = None,
    batch: str | None = None,
    active: str | None = None,
    path: str = "",
    batches_dir: str | None = None,
) -> dict[str, Any]: ...
```

### 4.3 MCP 工具

```python
@mcp.tool()
def spec_import_ocr_evidence(
    path: str,
    batch: str | None = None,
    root: str | None = None,
    batches_dir: str | None = None,
) -> dict: ...
```

`ALLOWED["spec_import_ocr_evidence"] = {"path", "batch", "root", "batches_dir"}`。

### 4.4 CLI

```text
python -m spec_workflow_mcp import-ocr-evidence --path <file.json|file.sarif|dir>
  [--batch B] [--root R] [--batches-dir D] [--active A] [--json]
```

### 4.5 返回结构

```json
{
  "ok": true,
  "batch": "P-007",
  "step": 5,
  "path": "D:\\orca-main\\.build\\p007-ocr-fixtures",
  "imported": 3,
  "skipped": 0,
  "failed": 0,
  "evidenceCount": 3,
  "records": [
    {
      "runId": "4bf92f3577b34da6a3ce929d0e0e4736",
      "id": "ev-0123456789ab",
      "status": "ok",
      "ocrStatus": "success",
      "duplicate": false
    }
  ],
  "errors": []
}
```

---

## 5. 替代方案

### 5.1 方案 A：MCP 包内映射模块 + service + 第 8 工具 + CLI（选择）

- 描述：`ocr_evidence.py` 纯映射，`spec_service.import_ocr_evidence` 编排，MCP 工具与 CLI 双入口。
- 优点：复用既有白名单/错误码/`append_unique`/路径解析；Agent（含结构化 Bot）与终端均可调用；逻辑单一实现。
- 缺点：MCP 包新增一个模块与一个工具（约 300 行）。
- 选择理由：与 P-005 架构一致，满足 P-006 §6.2 建议第 1 项。

### 5.2 方案 B：独立脚本 `impl/scripts/import_ocr_evidence.py`（否决）

- 描述：只提供 CLI 脚本，不接 MCP。
- 缺点：Bot/结构化会话无法通过 MCP 触发；需重复实现 batch 解析/错误码；与 `impl/scripts/` 文档契约校验器职责混杂。
- 否决理由：入口割裂且重复逻辑；代价：后续 MCP 化需重写。

### 5.3 方案 C：仅扩展 `spec_record_evidence` 手工填写（否决）

- 描述：不写转换器，人工把 OCR 字段填进 `spec_record_evidence`。
- 缺点：不满足 P-006 §6.2「转换器」要求；无幂等去重；字段易错；JSON/SARIF 不可重复导入。
- 否决理由：不解决「OCR 产物 → evidence 映射」缺口。

### 5.4 方案 D：在 `spec_evidence` 读取时动态扫描 OCR 产物（否决）

- 描述：读取工具实时扫目录拼出 `ocr.review` 记录。
- 缺点：读路径变扫描路径，破坏只读语义；无法持久化去重；`spec_status` 计数与文件不一致。
- 否决理由：违反「evidence 落盘单一真值」与最小改动。

---

## 6. 数据结构

### 6.1 `ocr.review` 证据记录（写入前）

```python
{
    "batch": "P-007",
    "step": 5,
    "kind": "ocr.review",
    "tool": "ocr.review",
    "status": "ok" | "failed",
    "summary": "OCR success 4bf92f3577b34da6a3ce929d0e0e4736, findings=2, max=high, files=2, model=claude-opus-4-6, provider=anthropic",
    "files": ["src/foo.go", "src/bar.go"],
    "runId": "4bf92f3577b34da6a3ce929d0e0e4736",
    "digest": "sha256:<64hex>",
    "ocrStatus": "success" | "partial" | "completed_with_errors" | ...,
    "model": "claude-opus-4-6" | "unknown",
    "provider": "anthropic" | "unknown",
    "traceId": "4bf92f3577b34da6a3ce929d0e0e4736" | "unknown",
    "sessionId": "sess-20270101-001" | "unknown",
    "findingCount": 2,
    "findings": [
        {
            "path": "src/foo.go",
            "startLine": 42,
            "endLine": 47,
            "category": "bug",
            "severity": "high",
            "message": "Concurrent map access without a lock — wrap with sync.RWMutex.",
            "fingerprint": "f27b2f3b047c66ea",
        }
    ],
    "disposition": "unrecorded",
    "usage": {
        "filesReviewed": 9, "comments": 2, "totalTokens": 21344, "inputTokens": 18012,
        "outputTokens": 3332, "cacheReadTokens": 1024, "cacheWriteTokens": 256, "elapsed": "1m12s",
    },
    "budgetExceeded": True,
    "warnings": ["src/big.go: stopped after final round"],
}
```

`usage`/`budgetExceeded`/`warnings` 仅在有值时写入（`budgetExceeded` 仅 true 时写入）。写入后由 `evidence.append` 追加 `schemaVersion/id/ts`。

### 6.2 映射规则

| 目标字段              | JSON 来源/规则                                                                                                                                                                                                                                                                                          | SARIF 来源/规则                                                                                                             |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| 格式识别              | 顶层无 `runs` 且含 `status`/`manifest`/`comments`                                                                                                                                                                                                                                                       | 顶层含 `runs`；`version` 必须 `"2.1.0"`；`runs` 非空且元素均为对象                                                          |
| `ocrStatus`           | 顶层 `status`（trim）；缺失时回退 `manifest.terminal_state`；仍空 → `OCR_RUN_INVALID`                                                                                                                                                                                                                   | 全部 run 的 `invocations[0].executionSuccessful is True` → `"success"`；任一缺失/false → `"failed"`（fail-closed）          |
| `status`              | `ocrStatus ∈ {success, complete, skipped, completed_with_warnings}` → `ok`；其余（`partial`/`completed_with_errors`/`failed`/未知）→ `failed`                                                                                                                                                           | 全部 run 成功 → `ok`；否则 `failed`                                                                                         |
| `runId`               | `trace_id`（非空）否则 `ocr-<digest 去掉 "sha256:" 后前 16hex>`                                                                                                                                                                                                                                         | `ocr-<digest 去掉 "sha256:" 后前 16hex>`                                                                                    |
| `digest`              | 原始文件字节 sha256：`sha256:<64hex>`                                                                                                                                                                                                                                                                   | 同左                                                                                                                        |
| `model`/`provider`    | `llm.model`/`llm.provider`（trim，截 128/64）；缺失 → `unknown`                                                                                                                                                                                                                                         | 恒 `unknown`                                                                                                                |
| `traceId`/`sessionId` | `trace_id`/`session_id`（trim，截 128）；缺失 → `unknown`                                                                                                                                                                                                                                               | 恒 `unknown`                                                                                                                |
| `findings[]`          | `comments[]` 中对象项（非对象忽略）：`path`(截 260)、`startLine/endLine`(非负 int 否则 0)、`category`(默认 `other`，截 128)、`severity`(小写，默认 `unknown`)、`message`=`content` 脱敏截 200、`fingerprint`=`sha256(path                                                                               | start                                                                                                                       | end                                   | category | content)[:16]` | `results[]` 对象项：`ruleId`→`category`；`level` 映射 `error→high`/`warning→medium`/`note→low`，缺省/空默认 `warning`（→`medium`），存在但未识别 `unknown`；`message.text`→`message`；`locations[0].physicalLocation.artifactLocation.uri` + `region`→路径/行（`startLine` 缺省默认 1、`endLine` 缺省回退 `startLine`）；`fingerprint`=`partialFingerprints["ocrFinding/v1"]` 经 `_clean` 脱敏截 80，否则同 JSON 规则自算 |
| `findingCount`        | 映射后 findings 总数（含被截断者）                                                                                                                                                                                                                                                                      | 同左                                                                                                                        |
| `findings` 上限       | 最多 20 条；`findingCount` 保留总数；不置 `truncated`                                                                                                                                                                                                                                                   | 同左                                                                                                                        |
| `files`               | findings 的 `path` 去重保序（忽略空），上限 50                                                                                                                                                                                                                                                          | 同左                                                                                                                        |
| `usage`               | `summary` 中 `files_reviewed/comments/total_tokens/input_tokens/output_tokens/cache_read_tokens/cache_write_tokens`（仅非 bool int）→ `filesReviewed/comments/totalTokens/inputTokens/outputTokens/cacheReadTokens/cacheWriteTokens`；`elapsed` 截 32 → `elapsed`；`summary` 缺失或空对象则不写 `usage` | 不写                                                                                                                        |
| `budgetExceeded`      | `summary.budget_exceeded is True` 时写 `true`（否则不写该键）                                                                                                                                                                                                                                           | 不写                                                                                                                        |
| `warnings`            | `warnings[]` 每项：对象取 `file: message`（二者仅一非空时取其一），字符串则脱敏截 200；空串忽略；最多写 10 条；`summary` 记 `warnings=<总数>`                                                                                                                                                           | `invocations[0].toolExecutionNotifications[].message.text` 脱敏截 200；空串忽略；最多 10 条；`summary` 记 `warnings=<总数>` |
| `disposition`         | 恒 `"unrecorded"`（OCR 产物无采纳信号）                                                                                                                                                                                                                                                                 | 同左                                                                                                                        |
| `summary`             | `OCR <ocrStatus> <runId>, findings=<n>, max=<最高严重度                                                                                                                                                                                                                                                 | none>, files=<n>, model=<model>, provider=<provider>`+ 可选`, warnings=<总数>`+ 可选`, budget=exceeded`                     | 同左（`model/provider` 为 `unknown`） |
| `tool`                | 常量 `ocr.review`                                                                                                                                                                                                                                                                                       | 同左                                                                                                                        |

最高严重度按 `critical > high > medium > low` 排序；无 findings 记 `none`；未知 severity 不参与排序。

### 6.3 去重键

`append_unique(batch_dir, record, key="runId", value=runId)` 按任意行的 `row["runId"] == value` 判重（当前 `cluster.task` 与 `ocr.review` 携带该字段）；判重在 `FileLock(f"{target}.lock")` 内完成。同一 `trace_id` 的重复/重跑产物只保留首条（后续 `duplicate: true`）；无 `trace_id` 时由内容 digest 前 16hex 区分不同内容、相同内容幂等。

### 6.4 已知限制

1. SARIF 状态有损：`partial` 与 `skipped` 均 `executionSuccessful=true`（`sarif.go` L314-L332）→ 分别映射为 `ok` + warnings 与 `ok`（`ocrStatus=success`）；状态敏感场景优先导入 JSON（P-006 §4.2.1 已建议）；2027-01-02 真实 `partial` 样本已验证该行为（ACCEPTANCE §7.5）。
2. SARIF 严重度有损：`level=error` 合并 critical/high（`sarif.go` L174-L185），映射为 `high` 会丢失 critical 区分；严重度敏感场景优先导入 JSON。
3. `disposition` 固定 `unrecorded`：OCR 产物不含采纳/忽略信号，不伪造 acted/ignored。
4. 真实 OCR JSON 与 SARIF 产物已于 2027-01-02 取证并导入（[`ACCEPTANCE.md`](./ACCEPTANCE.md) §7）；真实 SARIF `partial` 场景已取证验证（`executionSuccessful=true` → `ok`+`warnings`，ACCEPTANCE §7.5）；4 个 low（`iterdir` OSError、SARIF 外部指纹脱敏、`level` 缺省 `warning`、`region.startLine` 缺省 1）已于 2027-01-02 修复（ACCEPTANCE §7.4）。

---

## 7. 错误处理

| 场景                                                                                   | 错误码 / 行为                              | 用户可见信息                           |
| -------------------------------------------------------------------------------------- | ------------------------------------------ | -------------------------------------- |
| `path` 为空/空白                                                                       | `MCP_INVALID_INPUT`                        | `path is required`                     |
| `path` 不存在、目录无 `.json`/`.sarif`、单文件后缀非 `.json`/`.sarif`                  | `OCR_RUN_NOT_FOUND`                        | 对应路径信息                           |
| 目录不可读（`iterdir` 抛 `OSError`）                                                   | `OCR_RUN_INVALID`                          | `cannot read OCR output directory ...` |
| 文件非法 JSON / 非 UTF-8 / 非对象 / 未识别结构 / JSON 缺 `status` / `comments` 非 list | `OCR_RUN_INVALID`                          | 解析错误摘要或缺键名                   |
| SARIF `version != "2.1.0"` / `runs` 非非空对象 list / 某 run `results` 非 list         | `OCR_RUN_INVALID`                          | 版本或结构错误摘要                     |
| 文件超 512KB                                                                           | `OCR_RUN_INVALID`                          | `<name> exceeds 524288 bytes`          |
| 批量中单个文件失败                                                                     | 记入 `errors`，继续其余文件，`ok=false`    | `errors[].file/code/message`           |
| 写入失败/锁超时                                                                        | `EVIDENCE_WRITE_FAILED`                    | 底层异常信息                           |
| 判重读取失败                                                                           | `EVIDENCE_READ_FAILED`                     | 底层异常信息                           |
| MCP 工具层任意 `SpecError`                                                             | `ToolError("<CODE>: <message>")`           | 保留错误码前缀                         |
| batch 不存在/歧义                                                                      | 既有 `BATCH_NOT_FOUND` / `BATCH_AMBIGUOUS` | 沿用既有路径解析                       |

---

## 8. 不变式（Invariants）

| 编号 | 不变式                                                                                                                      |
| ---- | --------------------------------------------------------------------------------------------------------------------------- |
| I-1  | evidence 文件只追加：导入不改写/不删除既有行                                                                                |
| I-2  | 同一 `runId` 在 `agent-tool.jsonl` 至多一条记录（判重按任意行 `runId` 匹配）；判重与写入在 FileLock 内原子完成              |
| I-3  | 既有 `evidence.append`/`append_unique` 行为不变（脱敏/500 摘要/50 files/64KB 截断/并发无丢失）                              |
| I-4  | 诚实：缺失字段写 `unknown`、`disposition` 写 `unrecorded`、未知状态 fail-closed、坏文件记 `errors` 且 `ok=false` 不静默跳过 |
| I-5  | 边界：不改 Orca 核心 `src/` 与 `D:\open-code-review-main`；变更仅限 `examples/plugins/spec-workflow/**`                     |
| I-6  | 跨平台：`pathlib` 路径、`utf-8-sig` 读文件、无 `os.name`/平台分支                                                           |
| I-7  | 零新增第三方依赖（stdlib + 既有 `filelock`）；Python ≥3.10                                                                  |

---

## 9. 幻觉抑制审查（Step 4 Review）

### 9.1 设计基于已验证的调研结论

- [x] 所有设计决策可追溯到 RESEARCH.md（§2.1 七行映射表）
- [x] 无未经验证的假设（JSON/SARIF 字段与状态语义均有 T1 源码/官方文档锚点；真实产物 E5 已登记）
- [x] 无归因扭曲（SARIF partial 限制、`disposition=unrecorded`、`unknown` 兜底均显式声明）

### 9.2 替代方案审查

- [x] 至少列 2 个替代方案（A/B/C/D 共 4 个）
- [x] 每个替代方案有明确否决理由

### 9.3 职责边界审查

- [x] 职责边界清晰（§2.3）；不触碰 Orca 核心与 OCR 仓
- [x] 读路径保持只读，不隐式导入

> 自查结论：P1=0 / P2=0；Step 4 独立复审见 [REVIEWS.md](./REVIEWS.md)（RULE-4 单 Agent 自查声明）。

---

## 10. 对实施的输入

### 10.1 关键工程约束

1. 仅 stdlib + 既有 `filelock`；不新增依赖。
2. `evidence.py` 仅将 `_redact` 改名为公开 `redact`，`append`/`append_unique`/`read_report`/`read` 行为逐项不变（既有测试为回归门）。
3. 去重键固定 `runId`，复用 `append_unique`（锁内判重）。
4. 记录字段严格对应 schema 新增字段；schema 保持 `additionalProperties: false`。
5. `tools.py` 的 `ALLOWED` 必须同步新增工具，否则 `StrictArgumentsMiddleware` 拒绝未知参数。
6. `test_mcp_protocol.py` 的工具列表断言需同步为 8 个工具并调用新工具。
7. `findings` 截 20、`message` 截 200、`warnings` 截 10，确保记录远小于 64KB。

### 10.2 风险与缓解

| 风险                            | 缓解                                                                                                                                 |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| 真实 OCR 产物字段与预期不一致   | 只依赖必需面（JSON `status`/`comments`；SARIF `version`/`runs`），其余容错；真实 JSON 样本已复核（2027-01-02），SARIF 真实样本留 U-1 |
| 工具漏登记 `ALLOWED`            | 协议测试调用新工具并断言 `imported=1`                                                                                                |
| findings 过大导致 64KB 超限     | 截断策略（§6.2）+ 合成样本实测记录大小                                                                                               |
| 旧记录无新字段影响读取          | schema 新字段全部可选；`read_report` 不校验字段                                                                                      |
| 敏感信息经 finding message 落盘 | 复用 `evidence.redact` 脱敏 message/warnings                                                                                         |

---

## 11. 未决项登记与决策矩阵

### 11.1 未决项（四元块）

本批无阻塞未决项；跨批未决项 U-1（真实 OCR 产物复核：JSON 与 SARIF（含 partial）已于 2027-01-02 全部取证，真实样本 E5 关闭）见 [RESEARCH.md](./RESEARCH.md) §6.4。

### 11.2 决策矩阵

本批改动均为 Type-2（可逆：新增模块/工具/CLI，删除并回退 `EVIDENCE_KINDS` 与 schema 字段即可回退），不启动 Type-1 决策矩阵。

---

## 12. 修订记录

| 版本 | 日期       | 变更                                                                       |
| ---- | ---------- | -------------------------------------------------------------------------- |
| 1.0  | 2027-01-01 | 初稿：ocr_evidence 映射器（JSON/SARIF）+ append_unique 复用 + MCP 工具/CLI |

---

**Review 签字**: _________ 日期: _________

---
id: p007-ocr-evidence-mapper-CHECKLIST
type: design
version: 1.0
status: accepted
date: 2027-01-01
depends: [p007-ocr-evidence-mapper-IMPLEMENTATION v1.0, p007-ocr-evidence-mapper-DESIGN v1.0]
upstream: null
---

# P-007 审查验收 Checklist：OCR 产物 → Spec evidence 转换器

> **Feature**: OCR `ocr review --format json|sarif` → Spec evidence 映射（`kind: ocr.review`）
> **创建日期**: 2027-01-01
> **状态**: 已验收（44/44 通过；RULE-5 五轮复审最终 **PASS（P1=P2=P3=0，J-Q=0）**，累计 13 项 P3 全部回写并翻转最终状态，见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)）
> **Spec 步骤**: Step 7-8, 10
> **基于实施**: [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.0
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.0

---

## 1. 文档一致性验收（Step 8）

| 编号  | 检查项                                                   | 状态 | 说明 / 证据                                                                                                                                                                                                                                                        |
| ----- | -------------------------------------------------------- | ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| DOC-1 | DESIGN.md 设计决策可追溯到 RESEARCH.md                   | 通过 | DESIGN §2.1 七行映射表对应 RESEARCH §3.1/§3.2/§3.3/§4.1/§4.3                                                                                                                                                                                                       |
| DOC-2 | DESIGN.md 模块/接口/不变式在 IMPLEMENTATION 有对应       | 通过 | DESIGN §3.2/§4/§8 ↔ IMPLEMENTATION §3/§4/§7 逐项对应                                                                                                                                                                                                               |
| DOC-3 | IMPLEMENTATION 功能点在 CHECKLIST 有验收项               | 通过 | FUNC-1~7、API-1~6、INV-1~7、ERR-1~6 覆盖 §3~§7 全部条目                                                                                                                                                                                                            |
| DOC-4 | 术语一致（ocr.review / runId / ocrStatus / disposition） | 通过 | 四文档与代码同名；`runId` 与 `trace_id`/digest 关系在 RESEARCH §3.3 / DESIGN §6.2 一致                                                                                                                                                                             |
| DOC-5 | 四文档 DC1/DC2/DC5/DC6 子集校验 0 违规                   | 通过 | `check_spec_docs.py` → 0 违规；F 盘 `dc_validator` 0 违规（读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1）                                                                                                                                                            |
| DOC-6 | M5 相对链接可解析                                        | 通过 | 子集校验器与 F 盘 `dc_validator` 均 0 链接违规                                                                                                                                                                                                                     |
| DOC-7 | RULE-5 异基座复审 PASS                                   | 通过 | Qwen 3.8 Flash Next 五轮复审最终 **PASS（P1=P2=P3=0，J-Q=0）**：首轮 PASS-WITH-FIXES（9 P3，R5-1~R5-9）→ 第二轮（1 P3，G-Q1）→ 第三轮（1 P3，H-Q1）→ 第四轮（2 P3，I-Q1/I-Q2）→ 第五轮 PASS；累计 13 项 P3 全部回写（见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)） |

### 1.1 RESEARCH.md ↔ DESIGN.md 对齐

| 检查项                   | 状态 | 说明                                                           |
| ------------------------ | ---- | -------------------------------------------------------------- |
| 设计决策可追溯到调研发现 | 通过 | DESIGN §2.1 七条映射均指向 RESEARCH 具体章节                   |
| 调研关键发现被设计使用   | 通过 | JSON/SARIF 字段、状态表、指纹、disposition、runId、E5 全部落地 |
| 无文档间矛盾             | 通过 | 方案空间 A/B/C/D 与选择一致；U-1 引用一致                      |

### 1.2 DESIGN.md ↔ IMPLEMENTATION.md 对齐

| 检查项                                  | 状态 | 说明                                                                                        |
| --------------------------------------- | ---- | ------------------------------------------------------------------------------------------- |
| DESIGN 模块在 IMPLEMENTATION 有对应实施 | 通过 | `ocr_evidence.py` / `evidence.py` / `spec_service.py` / `tools.py` / `__main__.py` / schema |
| 接口签名与 DESIGN 一致                  | 通过 | DESIGN §4.1~§4.4 ↔ IMPLEMENTATION §3/§4 签名逐项一致                                        |
| 不变式在 IMPLEMENTATION 有实施          | 通过 | IMPLEMENTATION §7 I-1~I-7 全部有实施位置与验证方式                                          |
| 无设计未覆盖的实施                      | 通过 | 代码改动集合 = DESIGN §3.2 模块集合                                                         |

### 1.3 IMPLEMENTATION.md ↔ CHECKLIST.md 对齐

| 检查项                                     | 状态 | 说明                                             |
| ------------------------------------------ | ---- | ------------------------------------------------ |
| IMPLEMENTATION 功能点在 checklist 有验收项 | 通过 | §3~§7 条目与 IMPLEMENTATION §3/§4/§6/§7 一一对应 |
| checklist 验收项可追溯到 IMPLEMENTATION    | 通过 | 每条含测试名或命令读数                           |

### 1.4 术语一致性

| 术语          | RESEARCH.md          | DESIGN.md              | IMPLEMENTATION.md        | 一致 |
| ------------- | -------------------- | ---------------------- | ------------------------ | ---- |
| `ocr.review`  | 目标 kind            | 常量/记录 kind         | `EVIDENCE_KINDS`         | 通过 |
| `runId`       | §3.3 `trace_id` 优先 | §6.2 `trace_id`/digest | 记录字段/去重键          | 通过 |
| `ocrStatus`   | 原始状态保留         | §6.2 归一化表          | `_map_json`/`_map_sarif` | 通过 |
| `disposition` | §3.3 不伪造          | §6.2 恒 `unrecorded`   | `_build`                 | 通过 |

---

## 2. 功能验收

| 编号   | 验收项                                           | 测试方法                                                       | 通过条件                                                                                                                                                                                      | 状态 | 证据                                                                                                                                                                                                                                                                                                        |
| ------ | ------------------------------------------------ | -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| FUNC-1 | JSON 字段/findings/usage 映射与 message 脱敏     | `test_map_json_maps_fields_findings_and_usage`                 | kind/tool/status/runId/digest/model/provider/traceId/sessionId/files/findings/fingerprint/usage/summary 全部断言；secret 脱敏                                                                 | 通过 | E1：`test_ocr_evidence.py` 9/9（全量 70/70）                                                                                                                                                                                                                                                                |
| FUNC-2 | 状态归一化 fail-closed、warnings、budget         | `test_status_mapping_fail_closed_and_warnings`                 | partial/completed_with_errors/failed/未知→failed；success/skipped/completed_with_warnings→ok；manifest 回退；warnings/budget 入记录与摘要                                                     | 通过 | E1：同上                                                                                                                                                                                                                                                                                                    |
| FUNC-3 | findings 上限 20、findingCount 总数、runId 回退  | `test_findings_cap_and_runid_fallback`                         | 21 条→findings 20、findingCount 21、不置 truncated；无 trace→`ocr-<digest16>`、traceId=unknown                                                                                                | 通过 | E1：同上                                                                                                                                                                                                                                                                                                    |
| FUNC-4 | SARIF 映射（ruleId/level/位置/指纹/告警）        | `test_map_sarif_maps_findings_fingerprints_and_invocation`     | error→high、note→low、ocrFinding/v1 指纹、无指纹自算 16hex、uri/region、notifications→warnings、model/provider/traceId/sessionId=unknown                                                      | 通过 | E1：同上                                                                                                                                                                                                                                                                                                    |
| FUNC-5 | SARIF invocation fail-closed                     | `test_sarif_invocation_status_fail_closed`                     | executionSuccessful=false→failed；invocations 缺失→failed                                                                                                                                     | 通过 | E1：同上                                                                                                                                                                                                                                                                                                    |
| FUNC-6 | `discover_outputs` 文件/目录发现                 | `test_discover_files_and_dirs`、`test_discover_missing_raises` | 目录取 `.json`/`.sarif` 非隐藏文件按名排序；单文件可用；缺失/空目录/非后缀→OCR_RUN_NOT_FOUND                                                                                                  | 通过 | E1：同上                                                                                                                                                                                                                                                                                                    |
| FUNC-7 | 合成 JSON/SARIF 导入、`spec_evidence` 可见与幂等 | 真机 CLI 导入两次 + 读 `evidence/agent-tool.jsonl`             | run1 `imported=3/evidenceCount=3`；run2 `skipped=3`；3 条 `ocr.review` 带 runId/digest/ocrStatus/findings/disposition（JSON 行另带 usage/budgetExceeded；SARIF 行无 usage，符合 DESIGN §6.2） | 通过 | E1：[`evidence/agent-tool.jsonl`](./evidence/agent-tool.jsonl)（3 行，合成 fixture；2027-01-02 后续追加真实 JSON 第 4 行 `ev-90d109115c3e`、真实 SARIF 第 5/6 行 `ev-b75da6b55330`/`ev-f0ecc59f7fe8` 与真实 partial SARIF 第 7 行 `ev-3ea8857d28b9`，共 7 行，见 ACCEPTANCE §7/§7.5）；读数见 ACCEPTANCE §1 |

---

## 3. 接口验收

| 编号  | 验收项                                                                          | 通过条件                                                                     | 状态 | 证据                                                                  |
| ----- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- | ---- | --------------------------------------------------------------------- |
| API-1 | MCP 工具 `spec_import_ocr_evidence(path, batch?, root?, batches_dir?)`          | `tools/list` 含该工具；调用 `imported=1`；未声明参数被 `-32602` 拒           | 通过 | E1：`test_mcp_protocol.py`（8 工具列表 + call_tool）、`test_tools.py` |
| API-2 | CLI `import-ocr-evidence --path [--batch/--root/--batches-dir/--active/--json]` | 真机命令可执行并输出 JSON 汇总                                               | 通过 | E1：真机导入命令（ACCEPTANCE §1）                                     |
| API-3 | 服务层 `import_ocr_evidence` 返回结构                                           | 含 `ok/batch/step/path/imported/skipped/failed/evidenceCount/records/errors` | 通过 | E1：`test_import_dedupes_and_reports_errors`、真机输出                |
| API-4 | 复用 `evidence.append_unique(batch_dir, record, *, key, value)` 按 `runId` 去重 | 同 `trace_id` 第二文件 `duplicate: true` 不新增行；重复返回既有 id           | 通过 | E1：`test_import_dedupes_and_reports_errors`、既有 `test_evidence.py` |
| API-5 | `spec_record_evidence` 接受 `kind=ocr.review`                                   | 校验通过并写入 `kind=ocr.review`                                             | 通过 | E1：`test_record_evidence_accepts_ocr_review_kind`                    |
| API-6 | schema 含 OCR 新字段且 `additionalProperties:false` 保持                        | 新字段与嵌套结构存在；证据行字段均在 properties 内                           | 通过 | E3：读 `impl/schemas/evidence-record.schema.json`；E1：证据行字段对读 |

---

## 4. 不变式验收

| 编号  | 不变式（DESIGN §8）                        | 验证方法                                                    | 状态 | 证据                                                                                                 |
| ----- | ------------------------------------------ | ----------------------------------------------------------- | ---- | ---------------------------------------------------------------------------------------------------- |
| INV-1 | 只追加，不改写既有行                       | `test_import_dedupes_and_reports_errors` + 读码 `open("a")` | 通过 | E1：重跑 `skipped=3` 后 `evidenceCount=3`、3 行不变                                                  |
| INV-2 | 同一 `runId` 至多一条记录（锁内判重）      | `test_import_dedupes_and_reports_errors` + 既有并发测试     | 通过 | E1：同 trace 第二文件 duplicate；既有 `test_append_unique_concurrent_single_row` 回归 10 线程 1 行   |
| INV-3 | 既有 `evidence.append` 行为不变            | 既有 9 项 evidence 测试 + 全量回归                          | 通过 | E1：`test_evidence.py` 9/9；全量 70/70                                                               |
| INV-4 | 诚实降级（unknown/unrecorded/fail-closed） | 状态/回退/服务层测试 + 真机 partial 行                      | 通过 | E1：partial→failed（`ev-eb8f0a0257ac`）、SARIF 字段 unknown、disposition=unrecorded、坏文件进 errors |
| INV-5 | 不改 Orca 核心 `src/`、不改 OCR 仓         | `git diff --stat` 提交前复核                                | 通过 | E1：变更仅 `examples/plugins/spec-workflow/**`（见 ACCEPTANCE §1）                                   |
| INV-6 | 跨平台（pathlib/utf-8-sig/无平台分支）     | 读码 + Windows 实测                                         | 通过 | E1：fixture 含 BOM 读取成功；E3：无 `os.name`/平台分支                                               |
| INV-7 | 零新增第三方依赖                           | 读码 `ocr_evidence.py`/`evidence.py`                        | 通过 | E3：仅 stdlib + 既有 `filelock`                                                                      |

---

## 5. 错误处理验收

| 编号  | 错误场景（DESIGN §7）                            | 触发方式                                     | 预期行为                                                               | 状态 | 证据                                                                                              |
| ----- | ------------------------------------------------ | -------------------------------------------- | ---------------------------------------------------------------------- | ---- | ------------------------------------------------------------------------------------------------- |
| ERR-1 | `path` 空白                                      | `spec_import_ocr_evidence(path="  ")`        | `MCP_INVALID_INPUT`（ToolError）                                       | 通过 | E1：`test_import_ocr_evidence_tool`                                                               |
| ERR-2 | 路径不存在/无输出/非 `.json`/`.sarif` 文件       | `discover_outputs` 三类输入 + 工具缺失路径   | `OCR_RUN_NOT_FOUND`                                                    | 通过 | E1：`test_discover_missing_raises`、`test_invalid_outputs_raise`、`test_import_ocr_evidence_tool` |
| ERR-3 | 坏 JSON/非对象/未识别/缺 status/comments 非 list | 构造坏 JSON 文件                             | `OCR_RUN_INVALID`                                                      | 通过 | E1：`test_invalid_outputs_raise`                                                                  |
| ERR-4 | SARIF 非法 version/runs                          | 构造 version=1.0.0 与 runs=[]                | `OCR_RUN_INVALID`                                                      | 通过 | E1：`test_invalid_outputs_raise`                                                                  |
| ERR-5 | 文件超 512KB                                     | 构造 >512KB JSON                             | `OCR_RUN_INVALID`（含 `exceeds`）                                      | 通过 | E1：`test_invalid_outputs_raise`                                                                  |
| ERR-6 | 批量中单文件失败 + 工具层错误映射                | 4 文件中 1 个坏 JSON；工具调用触发 SpecError | `failed=1`、`ok=false`、`errors[0]` 有 file/code；ToolError 保留错误码 | 通过 | E1：`test_import_dedupes_and_reports_errors`、`test_import_ocr_evidence_tool`                     |

---

## 6. 性能验收

| 编号   | 性能指标                 | 目标      | 实测                                       | 状态 | 证据                                                  |
| ------ | ------------------------ | --------- | ------------------------------------------ | ---- | ----------------------------------------------------- |
| PERF-1 | 3 个合成样本首次导入耗时 | < 1000 ms | 244 ms（run1）；重复导入 230 ms（run2）    | 通过 | E1：真机 `Stopwatch` 读数（ACCEPTANCE §1）            |
| PERF-2 | 去重扫描复杂度           | 单次 O(n) | 每文件单次顺序读，无全量重写；证据行约 1KB | 通过 | E3：读 `_find_existing`；E1：run2 3 条 skipped 230 ms |

---

## 7. 兼容性验收

| 编号     | 环境/场景                | 状态 | 说明                                                                                                                                |
| -------- | ------------------------ | ---- | ----------------------------------------------------------------------------------------------------------------------------------- |
| COMPAT-1 | Python 3.10+ 语法        | 通过 | E3：`from __future__ import annotations`，无 3.11+ 特性；CI matrix 3.10/3.13 既有                                                   |
| COMPAT-2 | Windows/Linux/macOS      | 通过 | E1：本机 Windows 合成 fixture 导入；E3：`pathlib` + `utf-8-sig`，无平台分支（fork workflow 已 disabled，Linux/macOS 无当前提交 E1） |
| COMPAT-3 | 既有测试回归             | 通过 | E1：Python 70/70（3.481s）；Node 11/11                                                                                              |
| COMPAT-4 | 旧证据记录可读、计数不变 | 通过 | E3：`read_report` 不校验新字段；E1：既有 P-001/P-005 证据仍可读（全量测试回归）                                                     |

---

## 8. ADD 审计（Step 10）

### 8.1 Spec 质量门（Phase 0）

| 维度       | 得分（0-1） | 依据                                                           |
| ---------- | ----------- | -------------------------------------------------------------- |
| 可测试约束 | 0.9         | I-1~I-7 均有单测/实跑/读码对应                                 |
| 模块映射   | 0.9         | DESIGN §3.2 ↔ IMPLEMENTATION §3 一一对应                       |
| 接口契约   | 0.9         | MCP/CLI/service/`append_unique` 签名与 DESIGN §4 一致          |
| 修正项     | 0.8         | 自查 F-R2/F-D1/F-I1/F-A1~F-A3 + RULE-5 首轮 R5-1~R5-9 全部处置 |
| 跨模块契约 | 0.9         | 记录字段与 schema、`EVIDENCE_KINDS`、`ALLOWED` 同步            |
| **总分**   | **4.4 / 5** | **档位 B**（阈值 A≥4.5 / B≥3.5）                               |

### 8.2 ADD 审计发现

| 编号    | 严重性 | 发现                                                                                                                          | 证据              | 处置                                                                                                                                                                            |
| ------- | ------ | ----------------------------------------------------------------------------------------------------------------------------- | ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F-A1    | P3     | 跨平台 Linux/macOS 无当前提交 E1                                                                                              | COMPAT-2          | 读码降级 E3（pathlib/utf-8-sig/无平台分支）；Windows 实测 E1；在 ACCEPTANCE §1 如实标注                                                                                         |
| F-A2    | P3     | 写失败/判重读失败（`EVIDENCE_WRITE_FAILED`/`EVIDENCE_READ_FAILED`）未单独单测                                                 | IMPLEMENTATION §6 | 如实标注「未单独单测（权限注入跨平台不稳定），读码 E3」；与 P-005 共用同一路径                                                                                                  |
| F-A3    | P3     | 真实 OCR 产物未取证（E5），合成 fixture 不能替代真实样本验收                                                                  | RESEARCH §3.2.3   | 显式标注「合成 fixture」；真实产物复核留 P-006 U-1；`disposition=unrecorded` 不伪造；2027-01-02 已取得真实 JSON 与 SARIF（含 partial）产物并导入（ACCEPTANCE §7/§7.5），E5 关闭 |
| L-1~L-4 | P3     | OCR 真实运行 findings 的 4 个 low：iterdir OSError 未包装、SARIF 外部指纹未脱敏、level 缺省默认 unknown、startLine 缺省默认 0 | ACCEPTANCE §7.4   | 已全部修复并补断言（2027-01-02）：`OCR_RUN_INVALID` 包装 / `_clean` 脱敏 / 缺省 `warning`→medium / 缺省 1；70/70 绿                                                             |
| R5-1    | P3     | SARIF `critical`→`error`→`high` 严重度有损未登记                                                                              | Qwen 首轮 R5-1    | DESIGN §6.4/ RESEARCH §4.3 补登记「SARIF 无法区分 critical/high，记 high；敏感场景优先 JSON」                                                                                   |
| R5-2    | P3     | SARIF `skipped` 亦映射为 `success`/ok 未登记                                                                                  | Qwen 首轮 R5-2    | DESIGN §6.4/ RESEARCH §4.3 补登记 skipped 亦 `executionSuccessful=true` → `ok`                                                                                                  |
| R5-3    | P3     | Iron Law 勾选过度：`MAX_WARNINGS=10`/`MAX_FILES=50`/后缀大小写无测试                                                          | Qwen 首轮 R5-3    | 在既有 3 个测试补断言（11 warnings→10、55 findings→50 files、`upper.JSON`）；全量 70/70（3.551s）                                                                               |
| R5-4    | P3     | IMPLEMENTATION §2.1/§5.1「既有 CI ✅」与禁用事实矛盾                                                                          | Qwen 首轮 R5-4    | 改为「CI matrix 存在但已禁用（E3）；Windows 本机 E1」                                                                                                                           |
| R5-5    | P3     | REVIEWS Step 2/4 方法行提到 Step 9 才创建的 `ocr_evidence.py`（时间倒挂）                                                     | Qwen 首轮 R5-5    | REVIEWS 头部补复盘说明；Step 2/4 方法改为当时可及对照物 + 「实现后 Step 9 复核补记」                                                                                            |
| R5-6    | P3     | step=5 读数依赖导入时点文档状态，重放将为 step=7                                                                              | Qwen 首轮 R5-6    | ACCEPTANCE §1 注明 step=5 为 CHECKLIST 落盘前读数，重放新记录记 step=7（既有 3 行不变）                                                                                         |
| R5-7    | P3     | FUNC-7 称 3 行都带 `usage`，SARIF 行实际无 `usage`                                                                            | Qwen 首轮 R5-7    | FUNC-7 改为「JSON 行另带 usage/budgetExceeded；SARIF 行无 usage，符合 DESIGN §6.2」                                                                                             |
| R5-8    | P3     | fixture「gitignore」仅 `.git/info/exclude` 本地排除                                                                           | Qwen 首轮 R5-8    | RESEARCH §2.1/PROGRESS 改口「经本地 `.git/info/exclude` 排除」（不改仓库 `.gitignore`，遵守插件边界）                                                                           |
| R5-9    | P3     | 来源清单含未使用 `acp/internal/contract/result.go`；基线括注仅 25/59                                                          | Qwen 首轮 R5-9    | 删除未用来源锚点；基线括注列全 8 个测试文件（7+9+8+1+11+13+5+5=59）；`cli-reference` 行号改 L256-L338                                                                           |
| G-Q1    | P3     | R5-8 口径残留：IMPLEMENTATION §10 Step 3 仍写「合成，gitignore」                                                              | Qwen 第二轮 G-Q1  | 改为「合成，经本地 `.git/info/exclude` 排除」；全仓 grep 无其他 P-007 残留                                                                                                      |
| I-Q1    | P3     | CHECKLIST §9 文档完整性表残留「待 RULE-5」（§9 不计入 44 项）                                                                 | Qwen 第四轮 I-Q1  | 改为「是（RULE-5 复审完成）」                                                                                                                                                   |
| I-Q2    | P3     | round1~3 bundle 哈希/字节数为 LF 字符串值，与磁盘 UTF-8+CRLF 实值不符                                                         | Qwen 第四轮 I-Q2  | 按盘上实值回填 round1~4 哈希/字节数并注明口径；bundle 脚本改为按写入字节计算哈希                                                                                                |

### 8.3 ADD Iron Law 检查

- [x] 断言恒真式：测试均断言具体字段值/错误码/行数/摘要子串（如 `exceeds`、`duplicate`、`budgetExceeded`），无恒真断言
- [x] 单文件检查盲区：新模块 `ocr_evidence.py` 9 测试 + `evidence.py` 9 回归 + `tools.py` 10 测试 + 协议 1 测试
- [x] 设计文档独有约束无测试：I-2/I-4/I-6 有测试或读码；`MAX_FINDINGS`/`MAX_WARNINGS=10`/`MAX_FILES=50` 截断、后缀大小写不敏感、脱敏、runId 回退、SARIF 指纹/level 映射、unknown/unrecorded、非法 SARIF 版本/runs 均已断言（R5-3 补断言）；写/读失败 E3 读码
- [x] 修正阻断项无测试：F-R2/F-D1/F-I1 与 R5-1~R5-9、G-Q1、H-Q1、I-Q1/I-Q2 已回写设计/实施/文档并落地测试；F-A1~F-A3 如实标注 E3/E5

| 编号  | 审计项                                | 状态 | 说明                                                                                              |
| ----- | ------------------------------------- | ---- | ------------------------------------------------------------------------------------------------- |
| ADD-1 | Phase 0 质量门评分 ≥ B                | 通过 | 4.4/5 B（§8.1）                                                                                   |
| ADD-2 | Phase 1 发现全部处置（无 P1/P2 遗留） | 通过 | F-A1~F-A3 如实标注；RULE-5 R5-1~R5-9、G-Q1、H-Q1、I-Q1/I-Q2 全部回写并复测 70/70（无 P1/P2 遗留） |
| ADD-3 | Iron Law 四类盲区检查                 | 通过 | §8.3 四项全部勾选并附证据                                                                         |
| ADD-4 | 取证矩阵 E1/E3 双向映射（RULE-6）     | 通过 | [ACCEPTANCE.md](./ACCEPTANCE.md) §1：取证手段 ↔ 覆盖项双向列出                                    |
| ADD-5 | TDD 红→绿记录                         | 通过 | IMPLEMENTATION §8.3：3 模块红 → 70/70 绿（基线 59→70，+11）                                       |

---

## 9. 文档完整性

| 文档                              | 存在 | 与实现一致                                  |
| --------------------------------- | ---- | ------------------------------------------- |
| RESEARCH.md                       | 是   | 是                                          |
| DESIGN.md                         | 是   | 是                                          |
| IMPLEMENTATION.md                 | 是   | 是                                          |
| CHECKLIST.md（本文件）            | 是   | 是                                          |
| REVIEWS.md / REVIEW-R5-QWEN.md    | 是   | 是（RULE-5 复审完成，见 REVIEW-R5-QWEN.md） |
| ACCEPTANCE.md / PROGRESS.md       | 是   | 是                                          |
| DEVLOG（p001-orca-spec-workflow） | 是   | 是                                          |

> 统计口径说明：§9 文档完整性不另计数，由 DOC-1~DOC-6 覆盖；§10.1 的「文档一致性」类只计 DOC-1~DOC-7。

---

## 10. 验收结论

### 10.1 验收统计

| 类别       | 总数 | 通过 | 失败 | 待办 |
| ---------- | ---- | ---- | ---- | ---- |
| 文档一致性 | 7    | 7    | 0    | 0    |
| 功能       | 7    | 7    | 0    | 0    |
| 接口       | 6    | 6    | 0    | 0    |
| 不变式     | 7    | 7    | 0    | 0    |
| 错误处理   | 6    | 6    | 0    | 0    |
| 性能       | 2    | 2    | 0    | 0    |
| 兼容性     | 4    | 4    | 0    | 0    |
| ADD 审计   | 5    | 5    | 0    | 0    |
| **总计**   | 44   | 44   | 0    | 0    |

> **统计口径（RULE-2）**：上表来自本文件逐项核对（每一项均有独立编号与状态），非事后汇总推算。
> RULE-5 五轮复审（首轮 9 P3 → 第二轮 1 P3 → 第三轮 1 P3 → 第四轮 2 P3 → 第五轮 PASS，J-Q=0）全部回写并复测 70/70；44 项全部通过（44/44/0/0），CHECKLIST 置 `accepted`。

### 10.2 验收决定

- [x] **验收通过**：所有 P1 项通过，无阻塞性问题（RULE-5 五轮复审最终 PASS，P1=P2=P3=0）
- [ ] **有条件通过**：—
- [ ] **验收失败**：—

### 10.3 签字

| 角色                    | 签字                                                                                          | 日期       |
| ----------------------- | --------------------------------------------------------------------------------------------- | ---------- |
| 实施者                  | DeepSeek-V4.1-Flash 会话                                                                      | 2027-01-01 |
| 审查者（RULE-4 自查）   | DeepSeek-V4.1-Flash 会话                                                                      | 2027-01-01 |
| 审查者（RULE-5 异基座） | Qwen 3.8 Flash Next（opencode CLI · local/qwen3.8-flash-next；五轮复审最终 PASS，P1=P2=P3=0） | 2027-01-01 |

## 11. 后续行动

| 行动                                     | 责任人 | 期限 | 状态                      |
| ---------------------------------------- | ------ | ---- | ------------------------- |
| Qwen RULE-5 复审并回写                   | 实施者 | 当日 | 已完成                    |
| 更新 PROGRESS.md                         | 实施者 | 当日 | 已完成                    |
| 记录开发日志（DEVLOG）                   | 实施者 | 当日 | 已完成                    |
| 回写 P-003 §9/§19                        | 实施者 | 当日 | 已完成                    |
| 2027-01-02 真实产物导入 + SARIF 两处修复 | 实施者 | 当日 | 已完成（ACCEPTANCE §7）   |
| 2027-01-02 4 个 low 修复                 | 实施者 | 当日 | 已完成（ACCEPTANCE §7.4） |
| 2027-01-02 真实 SARIF partial 取证       | 实施者 | 当日 | 已完成（ACCEPTANCE §7.5） |

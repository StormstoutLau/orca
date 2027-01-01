---
id: p005-evidence-mapper-CHECKLIST
type: design
version: 1.0
status: accepted
date: 2027-01-01
depends: [p005-evidence-mapper-IMPLEMENTATION v1.0, p005-evidence-mapper-DESIGN v1.0]
upstream: null
---

# P-005 审查验收 Checklist：RPC 产物 → Spec evidence 转换器

> **Feature**: RPC `agent-out/<ts>/.agent-run.json` → Spec evidence 映射（`kind: cluster.task`）
> **创建日期**: 2027-01-01
> **状态**: 已验收（44/44 通过；RULE-5 三轮复审最终 PASS，P1=P2=P3=0）
> **Spec 步骤**: Step 7-8, 10
> **基于实施**: [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.0
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.0

---

## 1. 文档一致性验收（Step 8）

| 编号  | 检查项                                                     | 状态 | 说明 / 证据                                                                                                                                                                                                                                 |
| ----- | ---------------------------------------------------------- | ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| DOC-1 | DESIGN.md 设计决策可追溯到 RESEARCH.md                     | 通过 | DESIGN §2.1 五行映射表对应 RESEARCH §3.1/§3.2/§4.1/§4.2/§6.3                                                                                                                                                                                |
| DOC-2 | DESIGN.md 模块/接口/不变式在 IMPLEMENTATION 有对应         | 通过 | DESIGN §3.2/§4/§8 ↔ IMPLEMENTATION §3/§4/§7 逐项对应                                                                                                                                                                                        |
| DOC-3 | IMPLEMENTATION 功能点在 CHECKLIST 有验收项                 | 通过 | FUNC-1~7、API-1~6、INV-1~7、ERR-1~6 覆盖 §3~§7 全部条目                                                                                                                                                                                     |
| DOC-4 | 术语一致（cluster.task / runId / station / append_unique） | 通过 | 四文档与代码同名；`runId` 与 `task_id` 关系在 RESEARCH §3.2 / DESIGN §6.2 一致                                                                                                                                                              |
| DOC-5 | 四文档 DC1/DC2/DC5/DC6 子集校验 0 违规                     | 通过 | `check_spec_docs.py` → 0 违规；F 盘 `dc_validator` 0 违规（读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1）                                                                                                                                     |
| DOC-6 | M5 相对链接可解析                                          | 通过 | 子集校验器与 F 盘 `dc_validator` 均 0 链接违规                                                                                                                                                                                              |
| DOC-7 | RULE-5 异基座复审 PASS                                     | 通过 | Qwen 3.8 Flash Next 三轮复审最终 **PASS（P1=P2=P3=0）**：首轮 PASS-WITH-FIXES（P1=0/P2=1/P3=6，F-Q1~F-Q7）→ 第二轮 PASS-WITH-FIXES（P1=0/P2=0/P3=4，G-Q1~G-Q4）→ 第三轮 PASS；全部发现已回写（见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)） |

### 1.1 RESEARCH.md ↔ DESIGN.md 对齐

| 检查项                   | 状态 | 说明                                                  |
| ------------------------ | ---- | ----------------------------------------------------- |
| 设计决策可追溯到调研发现 | 通过 | DESIGN §2.1 五条映射均指向 RESEARCH 具体章节          |
| 调研关键发现被设计使用   | 通过 | 字段透传/station 缺失/BOM/去重竞态/坏样本五项全部落地 |
| 无文档间矛盾             | 通过 | 方案空间 A/B/C/D 与选择一致；U-1/U-2 两处引用一致     |

### 1.2 DESIGN.md ↔ IMPLEMENTATION.md 对齐

| 检查项                                  | 状态 | 说明                                                                                        |
| --------------------------------------- | ---- | ------------------------------------------------------------------------------------------- |
| DESIGN 模块在 IMPLEMENTATION 有对应实施 | 通过 | `rpc_evidence.py` / `evidence.py` / `spec_service.py` / `tools.py` / `__main__.py` / schema |
| 接口签名与 DESIGN 一致                  | 通过 | DESIGN §4.1~§4.5 ↔ IMPLEMENTATION §3/§4 签名逐项一致                                        |
| 不变式在 IMPLEMENTATION 有实施          | 通过 | IMPLEMENTATION §7 I-1~I-7 全部有实施位置与验证方式                                          |
| 无设计未覆盖的实施                      | 通过 | 代码改动集合 = DESIGN §3.2 模块集合                                                         |

### 1.3 IMPLEMENTATION.md ↔ CHECKLIST.md 对齐

| 检查项                                     | 状态 | 说明                                             |
| ------------------------------------------ | ---- | ------------------------------------------------ |
| IMPLEMENTATION 功能点在 checklist 有验收项 | 通过 | §3~§7 条目与 IMPLEMENTATION §3/§4/§6/§7 一一对应 |
| checklist 验收项可追溯到 IMPLEMENTATION    | 通过 | 每条含测试名或命令读数                           |

### 1.4 术语一致性

| 术语            | RESEARCH.md | DESIGN.md           | IMPLEMENTATION.md | 一致 |
| --------------- | ----------- | ------------------- | ----------------- | ---- |
| `cluster.task`  | 目标 kind   | 常量/记录 kind      | `EVIDENCE_KINDS`  | 通过 |
| `runId`         | §3.3 要求   | §6.2 `task_id` 优先 | 记录字段          | 通过 |
| `station`       | 优先级四档  | §6.2 优先级四档     | `_station` 实现   | 通过 |
| `append_unique` | §4.2 幂等   | §4.2 接口           | §3.2 实施         | 通过 |

---

## 2. 功能验收

| 编号   | 验收项                                    | 测试方法                                                                          | 通过条件                                                                                               | 状态 | 证据                                                                                                               |
| ------ | ----------------------------------------- | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ | ---- | ------------------------------------------------------------------------------------------------------------------ |
| FUNC-1 | `map_run` 字段与 artifacts 映射           | `test_map_run_maps_fields_and_artifacts`                                          | kind/tool/status/runId/station/model/digest/summary/files 全部断言                                     | 通过 | E1：`Ran 59 tests ... OK`（`test_rpc_evidence.py` 7 项）                                                           |
| FUNC-2 | 状态映射（completed/timeout/accept 缺失） | `test_status_mapping`                                                             | timeout→failed；accept=False→failed；accept 缺失+completed→ok                                          | 通过 | E1：同上                                                                                                           |
| FUNC-3 | station 优先级与截断                      | `test_station_precedence`                                                         | snapshot→egress→显式→unknown；超 32 截断                                                               | 通过 | E1：同上                                                                                                           |
| FUNC-4 | `discover_runs` 三种入参与排序            | `test_discover_single_parent_and_file`、`test_discover_missing_raises`            | 父目录/单 run/文件均可；非 run 目录忽略；按名排序                                                      | 通过 | E1：同上                                                                                                           |
| FUNC-5 | 幂等去重与并发                            | `test_append_unique_returns_existing`、`test_append_unique_concurrent_single_row` | 重复返回 `duplicate:true` 不新增行；10 线程仅 1 行且恰 1 非重复                                        | 通过 | E1：`test_evidence.py` 9 项通过                                                                                    |
| FUNC-6 | 真实 7 样本导入与 `spec_evidence` 可见    | 真机 CLI 导入两次 + 读 `evidence/agent-tool.jsonl`                                | run1 `imported=7/evidenceCount=7`；run2 `skipped=7`；7 条 `cluster.task` 带 runId/station/model/digest | 通过 | E1：[`evidence/agent-tool.jsonl`](./evidence/agent-tool.jsonl)（7 行）；读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1 |
| FUNC-7 | 批量中坏 run 不中断并报错                 | `test_import_dedupes_and_reports_errors`                                          | `ok=false`、`failed=1`、`errors[0].code=RPC_RUN_INVALID`、其余 2 条导入                                | 通过 | E1：`Ran 59 tests ... OK`                                                                                          |

---

## 3. 接口验收

| 编号  | 验收项                                                                                      | 通过条件                                                                     | 状态 | 证据                                                                  |
| ----- | ------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- | ---- | --------------------------------------------------------------------- |
| API-1 | MCP 工具 `spec_import_rpc_evidence(path, batch?, station?, root?, batches_dir?)`            | `tools/list` 含该工具；调用 `imported=1`；未声明参数被 `-32602` 拒           | 通过 | E1：`test_mcp_protocol.py`（7 工具列表 + call_tool）                  |
| API-2 | CLI `import-rpc-evidence --path [--station] [--batch/--root/--batches-dir/--active/--json]` | 真机命令可执行并输出 JSON 汇总                                               | 通过 | E1：真机导入命令（ACCEPTANCE §1）                                     |
| API-3 | 服务层 `import_rpc_evidence` 返回结构                                                       | 含 `ok/batch/step/path/imported/skipped/failed/evidenceCount/records/errors` | 通过 | E1：`test_import_dedupes_and_reports_errors`、真机输出                |
| API-4 | `evidence.append_unique(batch_dir, record, *, key, value)`                                  | 返回 `{ok,id,path,record,duplicate}`；重复返回既有 id                        | 通过 | E1：`test_append_unique_returns_existing`                             |
| API-5 | `spec_record_evidence` 接受 `kind=cluster.task`                                             | 校验通过并写入 `kind=cluster.task`                                           | 通过 | E1：`test_record_evidence_accepts_cluster_task_kind`                  |
| API-6 | schema 含 `runId/station/model/digest` 且 `additionalProperties:false` 保持                 | 4 个可选 string 属性存在；记录字段均在 properties 内                         | 通过 | E3：读 `impl/schemas/evidence-record.schema.json`；E1：证据行字段对读 |

---

## 4. 不变式验收

| 编号  | 不变式（DESIGN §8）                      | 验证方法                                                            | 状态 | 证据                                                               |
| ----- | ---------------------------------------- | ------------------------------------------------------------------- | ---- | ------------------------------------------------------------------ |
| INV-1 | 只追加，不改写既有行                     | `test_append_unique_returns_existing` + 读码 `open("a")`            | 通过 | E1：重复调用后 7 行不变（run2 `skipped=7`、`evidenceCount=7`）     |
| INV-2 | 同一 `runId` 至多一条记录（锁内判重）    | `test_append_unique_concurrent_single_row`                          | 通过 | E1：10 线程 → 1 行、1 非重复                                       |
| INV-3 | 既有 `evidence.append` 行为不变          | 既有 6 项 evidence 测试 + 全量回归                                  | 通过 | E1：`test_evidence.py` 9/9；全量 59/59                             |
| INV-4 | 诚实降级（station=unknown；坏 run 报错） | `test_station_precedence`、`test_import_dedupes_and_reports_errors` | 通过 | E1：样本 4/7 记 `unknown`；坏 JSON 进 `errors`                     |
| INV-5 | 不改 Orca 核心 `src/`、不改 D:\RPC       | `git diff --stat` 提交前复核                                        | 通过 | E1：变更仅 `examples/plugins/spec-workflow/**`（见 ACCEPTANCE §1） |
| INV-6 | 跨平台（pathlib/utf-8-sig/无平台分支）   | 读码 + Windows 实测                                                 | 通过 | E1：7 样本含 BOM 读取成功；E3：无 `os.name`/平台分支               |
| INV-7 | 零新增第三方依赖                         | 读码 `rpc_evidence.py`/`evidence.py`                                | 通过 | E3：仅 stdlib + 既有 `filelock`                                    |

---

## 5. 错误处理验收

| 编号  | 错误场景（DESIGN §7）                  | 触发方式                                           | 预期行为                                                  | 状态 | 证据                                                                                           |
| ----- | -------------------------------------- | -------------------------------------------------- | --------------------------------------------------------- | ---- | ---------------------------------------------------------------------------------------------- |
| ERR-1 | `path` 空白                            | `spec_import_rpc_evidence(path="  ")`              | `MCP_INVALID_INPUT`（ToolError）                          | 通过 | E1：`test_import_rpc_evidence_tool`                                                            |
| ERR-2 | `station` 空白                         | `spec_import_rpc_evidence(path=run, station="  ")` | `MCP_INVALID_INPUT`                                       | 通过 | E1：`test_import_rpc_evidence_tool`                                                            |
| ERR-3 | 路径不存在/无 run/非 `.agent-run.json` | `discover_runs` 三类输入                           | `RPC_RUN_NOT_FOUND`                                       | 通过 | E1：`test_discover_missing_raises`、`test_invalid_runs_raise`、`test_import_rpc_evidence_tool` |
| ERR-4 | 坏 JSON/非对象/缺必需键/超 512KB       | 构造坏 `.agent-run.json`                           | `RPC_RUN_INVALID`                                         | 通过 | E1：`test_invalid_runs_raise`（含 `exceeds` 断言）                                             |
| ERR-5 | 批量中单 run 失败                      | 3 目录中 1 个坏 JSON                               | `failed=1`、`ok=false`、`errors` 有 code/runDir，其余导入 | 通过 | E1：`test_import_dedupes_and_reports_errors`                                                   |
| ERR-6 | 工具层错误映射                         | 工具调用触发 `SpecError`                           | `ToolError("<CODE>: ...")` 保留错误码                     | 通过 | E1：`test_import_rpc_evidence_tool`、`test_unknown_gate_maps_to_tool_error`                    |

---

## 6. 性能验收

| 编号   | 性能指标                 | 目标      | 实测                                    | 状态 | 证据                                                  |
| ------ | ------------------------ | --------- | --------------------------------------- | ---- | ----------------------------------------------------- |
| PERF-1 | 7 个真实样本首次导入耗时 | < 1000 ms | 247 ms（run1）；重复导入 210 ms（run2） | 通过 | E1：真机 `Stopwatch` 读数（ACCEPTANCE §1）            |
| PERF-2 | 去重扫描复杂度           | 单次 O(n) | 每 run 单次顺序读，无全量重写           | 通过 | E3：读 `_find_existing`；E1：run2 7 条 skipped 210 ms |

---

## 7. 兼容性验收

| 编号     | 环境/场景                | 状态 | 说明                                                                                                                         |
| -------- | ------------------------ | ---- | ---------------------------------------------------------------------------------------------------------------------------- |
| COMPAT-1 | Python 3.10+ 语法        | 通过 | E3：`from __future__ import annotations`，无 3.11+ 特性；CI matrix 3.10/3.13 既有                                            |
| COMPAT-2 | Windows/Linux/macOS      | 通过 | E1：本机 Windows 7 样本导入；E3：`pathlib` + `utf-8-sig`，无平台分支（fork workflow 已 disabled，Linux/macOS 无当前提交 E1） |
| COMPAT-3 | 既有测试回归             | 通过 | E1：Python 59/59（3.142s）；Node 11/11                                                                                       |
| COMPAT-4 | 旧证据记录可读、计数不变 | 通过 | E3：`read_report` 不校验新字段；E1：P-001 既有 6 行 evidence 仍可读（全量测试回归）                                          |

---

## 8. ADD 审计（Step 10）

### 8.1 Spec 质量门（Phase 0）

| 维度       | 得分（0-1） | 依据                                                       |
| ---------- | ----------- | ---------------------------------------------------------- |
| 可测试约束 | 0.9         | I-1~I-7 均有单测/实跑/读码对应                             |
| 模块映射   | 0.9         | DESIGN §3.2 ↔ IMPLEMENTATION §3 一一对应                   |
| 接口契约   | 0.9         | MCP/CLI/service/append_unique 签名与 DESIGN §4 一致        |
| 修正项     | 0.8         | Qwen 首轮 F-Q1~F-Q6 全部处置；F-Q1 三处过度声明已补测/改实 |
| 跨模块契约 | 0.9         | 记录字段与 schema、EVIDENCE_KINDS、ALLOWED 同步            |
| **总分**   | **4.4 / 5** | **档位 B**（阈值 A≥4.5 / B≥3.5）                           |

### 8.2 ADD 审计发现

| 编号 | 严重性 | 发现                                                                          | 证据              | 处置                                                                                                               |
| ---- | ------ | ----------------------------------------------------------------------------- | ----------------- | ------------------------------------------------------------------------------------------------------------------ |
| F-A1 | P3     | 跨平台 Linux/macOS 无当前提交 E1                                              | COMPAT-2          | 读码降级 E3（pathlib/utf-8-sig/无平台分支）；Windows 实测 E1；在 ACCEPTANCE §1 如实标注                            |
| F-A2 | P3     | 写失败/判重读失败（`EVIDENCE_WRITE_FAILED`/`EVIDENCE_READ_FAILED`）未单独单测 | IMPLEMENTATION §6 | 如实标注「未单独单测（权限注入跨平台不稳定），读码 E3」；`append_unique` 共用 `_prepare/_write` 且有 64KB 超限测试 |
| F-Q1 | P2     | IMPLEMENTATION §6 错误表三处测试列过度声明（512KB、空 station、写/读失败）    | Qwen 首轮 F-Q1    | 补测超 512KB、`station="  "`、`append_unique` 64KB 超限；写/读失败分支改标注「未单独单测，读码 E3」                |
| F-Q2 | P3     | DESIGN §6.3 去重键措辞与实现不一致（实现按任意行 runId 更严）                 | Qwen 首轮 F-Q2    | DESIGN §6.3 与 §8 I-2 改为按任意行 `runId` 判重                                                                    |
| F-Q3 | P3     | DESIGN §6.2 summary 未注明条件段                                              | Qwen 首轮 F-Q3    | DESIGN §6.2 补「`exit/accept/run_s` 缺失时省略对应段」                                                             |
| F-Q4 | P3     | `_artifact_files` 拒绝 `.` 开头文件名未入设计                                 | Qwen 首轮 F-Q4    | DESIGN §6.2 补「路径为纯文件名（不含 `/`、`\`、不以 `.` 开头）」                                                   |
| F-Q5 | P3     | `MAX_STATION=32` 与 `spec_record_evidence(cluster.task)` 无测试               | Qwen 首轮 F-Q5    | 补 `station` 截断断言与 `test_record_evidence_accepts_cluster_task_kind`                                           |
| F-Q6 | P3     | 头部状态超前、交叉引用文档未落盘                                              | Qwen 首轮 F-Q6    | 已补齐 CHECKLIST/ACCEPTANCE/REVIEWS/PROGRESS；第二轮/第三轮复核确认                                                |
| F-Q7 | P3     | bundle 未附外部断言佐证（pyproject/样本/git diff）                            | Qwen 首轮 F-Q7    | 信息性登记；第二轮 bundle 补 pyproject、样本摘要、`git diff --stat`                                                |

### 8.3 ADD Iron Law 检查

- [x] 断言恒真式：测试均断言具体字段值/错误码/行数/摘要子串（如 `exceeds`、`duplicate`、`evidenceCount`），无恒真断言
- [x] 单文件检查盲区：新模块 `rpc_evidence.py` 7 测试 + `evidence.py` 9 测试 + `tools.py` 8 测试 + 协议 1 测试
- [x] 设计文档独有约束无测试：I-2/I-4/I-6 有测试或读码；`MAX_STATION`、`cluster.task` kind（F-Q5）与 dotfile/路径分隔符拒绝、runId 回退、summary 条件段（G-Q4）均已补测
- [x] 修正阻断项无测试：F-Q1 三处已补测/改实；F-Q2~F-Q6 已回写；G-Q1~G-Q4 已回写并第三轮确认

| 编号  | 审计项                                | 状态 | 说明                                                                                               |
| ----- | ------------------------------------- | ---- | -------------------------------------------------------------------------------------------------- |
| ADD-1 | Phase 0 质量门评分 ≥ B                | 通过 | 4.4/5 B（§8.1）                                                                                    |
| ADD-2 | Phase 1 发现全部处置（无 P1/P2 遗留） | 通过 | 首轮 P2×1/P3×6（F-Q1~F-Q7）与第二轮 P3×4（G-Q1~G-Q4）全部处置；第三轮 Qwen 确认 PASS（P1=P2=P3=0） |
| ADD-3 | Iron Law 四类盲区检查                 | 通过 | §8.3 四项全部勾选并附证据                                                                          |
| ADD-4 | 取证矩阵 E1/E3 双向映射（RULE-6）     | 通过 | [ACCEPTANCE.md](./ACCEPTANCE.md) §1：取证手段 ↔ 覆盖项双向列出                                     |
| ADD-5 | TDD 红→绿记录                         | 通过 | IMPLEMENTATION §8.3：4 模块红 → 57/57 绿 → 补测 59/59 绿                                           |

---

## 9. 文档完整性

| 文档                              | 存在 | 与实现一致 |
| --------------------------------- | ---- | ---------- |
| RESEARCH.md                       | 是   | 是         |
| DESIGN.md                         | 是   | 是         |
| IMPLEMENTATION.md                 | 是   | 是         |
| CHECKLIST.md（本文件）            | 是   | 是         |
| REVIEWS.md / REVIEW-R5-QWEN.md    | 是   | 是         |
| ACCEPTANCE.md / PROGRESS.md       | 是   | 是         |
| DEVLOG（p001-orca-spec-workflow） | 是   | 是         |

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
> RULE-5 三轮复审最终 PASS（P1=P2=P3=0）；44 项全部通过（44/44/0/0），CHECKLIST 置 `accepted`。

### 10.2 验收决定

- [x] **验收通过**：所有 P1 项通过，无阻塞性问题（RULE-5 三轮复审最终 PASS）
- [ ] **有条件通过**：—
- [ ] **验收失败**：—

### 10.3 签字

| 角色                    | 签字                                                                              | 日期       |
| ----------------------- | --------------------------------------------------------------------------------- | ---------- |
| 实施者                  | DeepSeek-V4.1-Flash 会话                                                          | 2027-01-01 |
| 审查者（RULE-4 自查）   | DeepSeek-V4.1-Flash 会话                                                          | 2027-01-01 |
| 审查者（RULE-5 异基座） | Qwen 3.8 Flash Next（opencode CLI · local/qwen3.8-flash-next；三轮复审最终 PASS） | 2027-01-01 |

## 11. 后续行动

| 行动                       | 责任人 | 期限 | 状态   |
| -------------------------- | ------ | ---- | ------ |
| 第三轮 Qwen 增量确认并回写 | 实施者 | 当日 | 已完成 |
| 更新 PROGRESS.md           | 实施者 | 当日 | 已完成 |
| 记录开发日志（DEVLOG）     | 实施者 | 当日 | 已完成 |
| 回写 P-003 §7/§9 与 §17    | 实施者 | 当日 | 已完成 |

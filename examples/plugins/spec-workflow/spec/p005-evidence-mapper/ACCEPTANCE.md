---
id: p005-evidence-mapper-ACCEPTANCE
type: discovery
version: 1.0
status: resolved
date: 2027-01-01
depends: 'p005-evidence-mapper-CHECKLIST v1.0, p005-evidence-mapper-IMPLEMENTATION v1.0, p005-evidence-mapper-DESIGN v1.0, p005-evidence-mapper-REVIEW-R5 v1.0'
upstream: null
---

# P-005 Step 10 审查验收报告（ADD 四阶段 + 取证矩阵）

> **执行日**: 2027-01-01（v1.0：三轮 RULE-5 复审完成并回写；最终通过）
> **验收结论**: **通过**（44/44 通过、0 失败、0 待办）
> **本文件角色**: Step 10 审计报告——ADD 四阶段、Iron Law、取证矩阵（RULE-6）
> **审查者声明**: 实施者 DeepSeek-V4.1-Flash 自查（RULE-4 已声明）；RULE-5 异基座复审由 Qwen 3.8 Flash Next（opencode CLI · `local/qwen3.8-flash-next`，Qwen 家族）执行，报告见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。

---

## 1. 取证矩阵（RULE-6）

| 取证手段（等级）                      | 覆盖项                                                       | 结果                                                                                                                                                                                                                                                                |
| ------------------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Python `unittest`（E1）               | FUNC-1~5/7、API-1/3/4/5、INV-1~4、ERR-1~6、COMPAT-3/4、ADD-5 | `Ran 59 tests in 2.773s OK`（首轮补测后 3.142s；基线 47 → 初版 57 → Qwen 补测 59；`test_rpc_evidence.py` 7、`test_evidence.py` 9、`test_tools.py` 8、`test_mcp_protocol.py` 1）                                                                                     |
| Node `node --test`（E1）              | 既有插件 worker 回归（COMPAT-3）                             | `tests 11 / pass 11 / fail 0`（2156ms）                                                                                                                                                                                                                             |
| 真机 CLI 导入（E1）                   | FUNC-6、API-2、PERF-1/2、INV-1/4、COMPAT-2（Windows）        | run1：`imported=7, skipped=0, failed=0, evidenceCount=7`（247ms）；run2：`imported=0, skipped=7, failed=0, evidenceCount=7`（210ms）；[`evidence/agent-tool.jsonl`](./evidence/agent-tool.jsonl) 7 行（ok=5/failed=2；station A=3/unknown=4；`ev-0a5d582be918` 等） |
| 文档对读（E3）                        | DOC-1~DOC-4（RESEARCH↔DESIGN↔IMPLEMENTATION↔CHECKLIST）      | 三对对读 + 术语表见 [REVIEWS.md](./REVIEWS.md) Step 8 与 CHECKLIST §1.1~§1.4；无文档间矛盾                                                                                                                                                                          |
| 子集文档契约校验（E1）                | DOC-5、DOC-6、M4 §10.1                                       | `DC subset check passed: 34 files`（含本文件与 `ENGINEERING_STANDARDS.md`）；0 违规                                                                                                                                                                                 |
| F 盘 `dc_validator --check-all`（E1） | DOC-5、DOC-6                                                 | `34 文件，2 结果(skip 无 front-matter：DEVLOG/poc README)，0 违规`                                                                                                                                                                                                  |
| `spec_gate` / `spec_audit`（E1）      | Step 10 门禁链                                               | `dc-validator` ok=true exit=0；`audit all` ok=true exit=0（记录见 `F:\Spec_Workflow\tools\spec_runner\sessions/p005-evidence-mapper-*`）                                                                                                                            |
| `git diff --stat`（E1）               | INV-5 边界                                                   | 变更仅 `examples/plugins/spec-workflow/**`（提交前复核；无 `src/`、无 `D:\RPC` 改动）                                                                                                                                                                               |
| 读码/读文件（E3）                     | API-6、INV-6/7、COMPAT-1/2、F-Q1 写/读失败分支               | schema 4 字段可选；`rpc_evidence.py` 仅 stdlib + `pathlib` + `utf-8-sig`；无平台分支；`append_unique` 的 `EVIDENCE_WRITE_FAILED`/`EVIDENCE_READ_FAILED` 包装分支未单独单测（权限注入跨平台不稳定）                                                                  |
| RULE-5 异基座复审（E1/E3）            | DOC-7、F-Q1~F-Q7、G-Q1~G-Q4                                  | Qwen 3.8 Flash Next 三轮复审：首轮 **PASS-WITH-FIXES**（P1=0 / P2=1 / P3=6，F-Q1~F-Q7 全部回写）→ 第二轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=4，G-Q1~G-Q4 全部回写）→ 第三轮 **PASS（P1=P2=P3=0，新发现 H-Q=0）**；见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)    |
| CI matrix（E3 降级）                  | COMPAT-1/2                                                   | fork `spec-workflow-plugin` workflow 自 2026-12-31 为 `disabled_manually`，当前提交无 CI E1；Linux/macOS 按 P-004 同口径降级 E3 读码（stdlib/pathlib/utf-8-sig/无平台分支），Windows 本机 E1 实测                                                                   |

> 三校验器说明：`dc_validator` 通过（四文档 0 违规 + 全量 34 文件 0 违规）；`repo-stats` 未在本批门禁链调用（外部批次非对账作用域）；`m7_stats` 不适用（本仓无 M7 账本）。
> F 盘全量复核命令（可重放）：`& 'C:\ProgramData\Anaconda3\python.exe' F:\Spec_Workflow\scripts\dc_validator.py --check-all (Get-ChildItem D:\orca-main\examples\plugins\spec-workflow\spec -Recurse -Filter *.md | ForEach-Object FullName) D:\orca-main\examples\plugins\spec-workflow\ENGINEERING_STANDARDS.md`。

---

## 2. ADD Phase 0：Spec 质量门

| 维度       | 得分（0-1） | 依据                                                       |
| ---------- | ----------- | ---------------------------------------------------------- |
| 可测试约束 | 0.9         | I-1~I-7 均有单测/实跑/读码对应                             |
| 模块映射   | 0.9         | DESIGN §3.2 ↔ IMPLEMENTATION §3 一一对应                   |
| 接口契约   | 0.9         | MCP/CLI/service/`append_unique` 签名与 DESIGN §4 一致      |
| 修正项     | 0.8         | Qwen 首轮 F-Q1~F-Q6 全部处置；F-Q1 三处过度声明已补测/改实 |
| 跨模块契约 | 0.9         | 记录字段与 schema、`EVIDENCE_KINDS`、`ALLOWED` 同步        |
| **总分**   | **4.4 / 5** | **档位 B**（阈值 A≥4.5 / B≥3.5）                           |

---

## 3. ADD Phase 1：审计发现

| 编号 | 严重性 | 发现                                                                          | 证据                               | 处置                                                                                                                                                                                                  |
| ---- | ------ | ----------------------------------------------------------------------------- | ---------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F-A1 | P3     | 跨平台 Linux/macOS 无当前提交 E1（fork workflow 已禁用）                      | CHECKLIST COMPAT-2 / ACCEPTANCE §1 | 按 P-004 同口径降级 E3 读码（stdlib/pathlib/utf-8-sig/无平台分支）；Windows 本机 E1 实测；如实标注                                                                                                    |
| F-A2 | P3     | 写失败/判重读失败（`EVIDENCE_WRITE_FAILED`/`EVIDENCE_READ_FAILED`）未单独单测 | IMPLEMENTATION §6                  | 如实标注「未单独单测（权限注入跨平台不稳定），读码 E3」；`append_unique` 共用 `_prepare/_write` 且有 64KB 超限测试                                                                                    |
| F-Q1 | P2     | IMPLEMENTATION §6 错误表三处测试列过度声明（512KB、空 station、写/读失败）    | Qwen 首轮 F-Q1                     | 已补超 512KB（`test_invalid_runs_raise` 增 `exceeds` 断言）、`station="  "`（`test_import_rpc_evidence_tool`）、`append_unique` 64KB 超限（`test_append_unique_hard_limit_raises`）；写/读失败改标 E3 |
| F-Q2 | P3     | DESIGN §6.3 去重键措辞与实现不一致                                            | Qwen 首轮 F-Q2                     | 已改 DESIGN §6.3 与 §8 I-2 为按任意行 `runId` 判重                                                                                                                                                    |
| F-Q3 | P3     | DESIGN §6.2 summary 未注明条件段                                              | Qwen 首轮 F-Q3                     | 已补「`exit/accept/run_s` 缺失或类型不符时省略对应段」                                                                                                                                                |
| F-Q4 | P3     | `_artifact_files` 拒绝 `.` 开头文件名未入设计                                 | Qwen 首轮 F-Q4                     | 已补 DESIGN §6.2 规则                                                                                                                                                                                 |
| F-Q5 | P3     | `MAX_STATION=32` 与 `spec_record_evidence(cluster.task)` 无测试               | Qwen 首轮 F-Q5                     | 已补截断断言与 `test_record_evidence_accepts_cluster_task_kind`                                                                                                                                       |
| F-Q6 | P3     | 头部状态超前、交叉引用文档未落盘                                              | Qwen 首轮 F-Q6                     | 已补齐 CHECKLIST/ACCEPTANCE/REVIEWS/PROGRESS；第二轮/第三轮复核确认                                                                                                                                   |
| F-Q7 | P3     | bundle 未附外部断言佐证                                                       | Qwen 首轮 F-Q7                     | 信息性登记；第二轮 bundle 补 `pyproject.toml`、样本字段摘要、`git diff --stat`                                                                                                                        |

> RULE-5 第二轮发现 G-Q1~G-Q4（P3×4：CHECKLIST 补 F-A2、ACCEPTANCE 矩阵补 DOC-1~4/API-2、IMPLEMENTATION 清初版数字、3 组设计约束断言）已全部回写并复测 59/59；第三轮 Qwen 增量确认 **PASS（P1=P2=P3=0）**，详见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) 与 [REVIEWS.md](./REVIEWS.md) Step 10。

无未解决 P1/P2 发现（首轮唯一 P2 F-Q1 已修复并复测 59/59）。

---

## 4. ADD Phase 2/3：修复与 Iron Law

- Phase 2：F-Q1 补测 + 改实并复测（57→59 绿）；F-Q2~F-Q5 回写 DESIGN/测试；F-Q6 补齐文档；F-Q7 在第二轮 bundle 补证；G-Q1~G-Q4 回写文档/补断言并复测 59/59；第三轮 Qwen 确认 PASS（P1=P2=P3=0）；无遗留 P1/P2。
- Iron Law 四类盲区：
  - [x] 断言恒真式：测试断言具体字段值/错误码/行数/摘要子串，无恒真断言
  - [x] 单文件检查盲区：`rpc_evidence.py` 7 测试 + `evidence.py` 9 测试 + `tools.py` 8 测试 + 协议 1 测试
  - [x] 设计独有约束有测试或取证：I-2/I-4/I-6 单测/实跑；`MAX_STATION`、`cluster.task` kind（F-Q5）与 dotfile/路径分隔符拒绝、runId 回退、summary 条件段（G-Q4）均已补测；写/读失败 E3 读码
  - [x] 修正阻断项有测试：F-Q1 三处已补测/改实；F-Q2~F-Q5 已回写
- TDD 红→绿：4 模块红（模块/函数/工具缺失，协议列表不匹配）→ 初版 57/57 OK → Qwen 首轮补测 59/59 OK；Node 11/11。

---

## 5. 验收决定

**通过**（44/44 通过、0 失败、0 待办）。RULE-5 异基座复审由 Qwen 3.8 Flash Next 三轮完成并最终 **PASS（P1=P2=P3=0）**；CHECKLIST 置 `accepted`，ACCEPTANCE/REVIEWS/REVIEW-R5/PROGRESS 置 `resolved`。

---

## 6. 签字

| 角色                    | 签字                                                                              | 日期       |
| ----------------------- | --------------------------------------------------------------------------------- | ---------- |
| 实施者（自评+修复）     | DeepSeek-V4.1-Flash 会话                                                          | 2027-01-01 |
| 审查者（RULE-4 自查）   | DeepSeek-V4.1-Flash 会话                                                          | 2027-01-01 |
| 审查者（RULE-5 异基座） | Qwen 3.8 Flash Next（opencode CLI · local/qwen3.8-flash-next；三轮复审最终 PASS） | 2027-01-01 |

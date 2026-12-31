---
id: p004-engineering-standards-ACCEPTANCE
type: discovery
version: 1.3
status: resolved
date: 2027-01-01
depends: 'p004-engineering-standards-CHECKLIST v1.3, p004-engineering-standards-IMPLEMENTATION v1.1, p004-engineering-standards-DESIGN v1.0, p004-engineering-standards-REVIEW-R5 v1.1'
upstream: null
---

# P-004 Step 10 审查验收报告（ADD 四阶段 + 取证矩阵）

> **执行日**: 2027-01-01（v1.1：RULE-5 异基座复审回写 + F-Q1~F-Q7 修复；v1.2：第二轮 G-Q1~G-Q4 修复 + 第三轮最终 PASS；v1.3：COMPAT-2/3 按既有证据结案、macOS 降级 E3 → 最终通过）
> **验收结论**: **通过**（63/63 通过、0 失败、0 待办；macOS 兼容性降级见 §3 F-A4 与 §5）
> **本文件角色**: Step 10 审计报告——ADD 四阶段、Iron Law、取证矩阵（RULE-6）
> **审查者声明**: 实施者 DeepSeek-V4.1-Flash 自查（RULE-4 已声明）；RULE-5 异基座复审由 Qwen 3.8 Flash Next（opencode CLI · `local/qwen3.8-flash-next`，Qwen 家族）完成，报告见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。

---

## 1. 取证矩阵（RULE-6）

| 取证手段（等级）                      | 覆盖项                                                     | 结果                                                                                                                                                                                                                                                                                                                                                                                                            |
| ------------------------------------- | ---------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Python `unittest`（E1）               | CHK-1~7、ERR-1~7、API-1/2/4、TDD-1/2、IRON-1~3、DOC-7 回归 | `Ran 47 tests ... OK`（2.599s；含 `test_spec_docs.py` 13/13，RULE-5 补测 3 项）                                                                                                                                                                                                                                                                                                                                 |
| 子集文档契约校验（E1）                | STD-1、BASE-1、INV-5、PERF-1/2、DOC-1~7                    | `DC subset check passed: 25 files`；耗时 146.6–264.5ms（两次计时）；连续两次输出一致                                                                                                                                                                                                                                                                                                                            |
| F 盘 `dc_validator --check-all`（E1） | BASE-1、INV-5、DOC-1~4                                     | `25 文件，2 结果(skip 无 front-matter)，0 违规`                                                                                                                                                                                                                                                                                                                                                                 |
| Node `node --test`（E1）              | 既有插件 worker 回归                                       | `tests 11 / pass 11 / fail 0`                                                                                                                                                                                                                                                                                                                                                                                   |
| 读码/读文件（E3）                     | INV-1/2/3/4/6/7/8、STD-1/2、DOC-ENTRY、CI-1                | 规范九章、workflow step、README 入口、脚本仅 stdlib                                                                                                                                                                                                                                                                                                                                                             |
| `git diff --stat`（E1）               | INV-2 边界                                                 | 变更仅 `examples/plugins/spec-workflow/**` 与 `.github/workflows/spec-workflow-plugin.yml`（提交前复核）                                                                                                                                                                                                                                                                                                        |
| `spec_gate` / `spec_audit`（E1）      | Step 10 门禁链                                             | `dc-validator` ok=true exit=0（246ms，4 文件 0 违规）；`audit all` ok=true exit=0（247ms）；`repo-stats` ok=true exit=0（非对账作用域 skip）；记录 `F:\Spec_Workflow\tools\spec_runner\sessions\p004-engineering-standards-dc-validator-20270101.jsonl`                                                                                                                                                         |
| RULE-5 异基座复审（E1/E3）            | DOC-7、F-Q1~F-Q7、G-Q1~G-Q4                                | Qwen 3.8 Flash Next（opencode CLI · local/qwen3.8-flash-next）三轮独立复审：首轮 PASS-WITH-FIXES（P1=0/P2=3/P3=4+2 补充）→ 第二轮 P2=0/P3=4（G-Q1~G-Q4）→ 第三轮 **PASS（P1=0/P2=0/P3=0）**；见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)                                                                                                                                                                        |
| Python 3.10 本地（E1）                | COMPAT-3                                                   | 本机 uv Python 3.10.20：`check_spec_docs.py` → `DC subset check passed: 25 files`（exit 0）；`test_spec_docs.py` → `Ran 13 tests ... OK`（0.055s）                                                                                                                                                                                                                                                              |
| CI matrix（E1 历史运行 + E3 降级）    | COMPAT-2/3                                                 | fork `StormstoutLau/orca` 运行 52970050243（32e5f045）/ 52972396808（507f2006，2026-12-31T13:23Z）：ubuntu/windows × Py3.10/3.13 共 4 job 全通过（E1，P-004 前基线）；macOS 3.13 在 52970050243 通过、3.10 被取消，52972396808 macOS 双 job 被取消；workflow 于 2026-12-31T21:33+08 被手动禁用（`disabled_manually`），后续提交未触发 → Linux/Windows 记 E1，macOS 降级 E3（脚本仅 stdlib/pathlib，无平台分支） |

> 三校验器说明：`dc_validator` 通过（4 文档 0 违规 + 全量 25 文件 0 违规）；`repo-stats` gate `ok=true`（外部批次非对账作用域 skip）；`m7_stats` 不适用（本仓无 M7 账本）。
> F 盘全量复核命令（可重放）：`& 'C:\ProgramData\Anaconda3\python.exe' F:\Spec_Workflow\scripts\dc_validator.py --check-all (Get-ChildItem D:\orca-main\examples\plugins\spec-workflow\spec -Recurse -Filter *.md | ForEach-Object FullName) D:\orca-main\examples\plugins\spec-workflow\ENGINEERING_STANDARDS.md`。

---

## 2. ADD Phase 0：Spec 质量门

| 维度       | 得分（0-1） | 依据                                       |
| ---------- | ----------- | ------------------------------------------ |
| 可测试约束 | 0.9         | I-1~I-8 均有单测/实跑/文档对读             |
| 模块映射   | 0.9         | DESIGN §3.1 ↔ IMPLEMENTATION §2.3 一一对应 |
| 接口契约   | 0.9         | CLI/函数签名/退出码与 DESIGN §4 一致       |
| 跨模块契约 | 0.9         | 规范/校验器/CI/测试边界与权威顺序无二义    |
| **总分**   | **3.6 / 5** | **档位 B**（阈值 A≥4.5 / B≥3.5）           |

---

## 3. ADD Phase 1：审计发现

| 编号      | 严重性 | 发现                                                                 | 证据                                                                          | 处置                                                                                                                                                                                                                                                                   |
| --------- | ------ | -------------------------------------------------------------------- | ----------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F-A1      | P3     | `H1-H2-REAL.md` 历史 DC2 违规（`type: evidence`/`status: verified`） | 修复前子集校验器 `[P1] ...H1-H2-REAL.md: DC2 非法 type: 'evidence'`；F 盘同报 | 已修复为 `discovery/resolved`；全量 25 files 0 违规                                                                                                                                                                                                                    |
| F-A2      | P3     | 子集校验器不覆盖 DC3/DC4/R7 全量                                     | DESIGN U-1 / 规范 §1                                                          | 已在规范与 U-1 声明边界；F 盘仍为全量权威                                                                                                                                                                                                                              |
| F-A3      | P3     | 单 Agent 自查，RULE-5 异基座复审未执行                               | REVIEWS 文首 / ACCEPTANCE 文首                                                | **已关闭**：Qwen 3.8 Flash Next 三轮独立复审最终 PASS（P1=P2=P3=0），见 REVIEW-R5-QWEN.md                                                                                                                                                                              |
| F-A4      | P3     | CI 3 OS matrix 尚未在推送后运行                                      | CHECKLIST COMPAT-2/3 待验收                                                   | **已关闭（降级结案）**：fork `spec-workflow-plugin` workflow 已 `disabled_manually`（2026-12-31 21:33 +08），既有运行提供 Linux/Windows × Py3.10/3.13 E1 读数；macOS 按决策降级 E3 读码审查；本地 3.10 补跑校验器+`test_spec_docs` 13/13。详见 CHECKLIST §7 COMPAT-2/3 |
| F-Q1      | P2     | 文件计数读数 22 vs 24 矛盾                                           | Qwen 复审 F-Q1                                                                | 已按最终状态重跑并统一回写为 25 files（含 REVIEW-R5 文件）                                                                                                                                                                                                             |
| F-Q2      | P2     | IMPLEMENTATION §8.1 测试数 9 vs 实际 10/13                           | Qwen 复审 F-Q2                                                                | 已改为 13（初版 10 + RULE-5 补测 3）                                                                                                                                                                                                                                   |
| F-Q3      | P2     | IMPLEMENTATION §6 五个测试名与实际不符                               | Qwen 复审 F-Q3                                                                | 已全部对齐实际测试名                                                                                                                                                                                                                                                   |
| F-Q4      | P3     | 状态载体同步（RESEARCH/DESIGN/IMPLEMENTATION draft）                 | Qwen 复审 F-Q4                                                                | RESEARCH/DESIGN/IMPLEMENTATION 已置 `verified`；CHECKLIST 验收通过后置 `accepted`（原 `accepting` 仅在验收期间），口径记录于 PROGRESS                                                                                                                                  |
| F-Q5      | P3     | §10.1 未声明文档完整性归并规则                                       | Qwen 复审 F-Q5                                                                | 已注明 §9 DOC-1~7 计入文档一致性类（10+7=17）                                                                                                                                                                                                                          |
| F-Q6      | P3     | M4 总计列/降级跳过与 DC5 无 version 无测试                           | Qwen 复审 F-Q6                                                                | 已补 3 个回归测试（`test_checklist_stats_total_mismatch`、`test_checklist_stats_missing_category_skipped`、`test_version_ref_target_without_version_skipped`）                                                                                                         |
| F-Q7      | P3     | TDD 命令与仓根规范命令不一致；验收命令含占位符                       | Qwen 复审 F-Q7                                                                | 已统一为仓根可重放命令并替换占位符                                                                                                                                                                                                                                     |
| G-Q1~G-Q4 | P3     | 第二轮：正文状态行、PROGRESS 笔误、DI-4 计数、README cwd 口径        | Qwen 第二轮复核                                                               | 已全部修复；第三轮 Qwen 确认 **PASS（P1=P2=P3=0）**                                                                                                                                                                                                                    |

无未解决 P1/P2 发现。

---

## 4. ADD Phase 2/3：修复与 Iron Law

- Phase 2：F-Q1~F-Q3 已修复并复测；F-Q4~F-Q7 与补充说明已回写；第二轮 G-Q1~G-Q4 已修复；第三轮 Qwen 确认 PASS（P1=P2=P3=0）；无遗留发现。
- Iron Law 四类盲区：
  - [x] 断言恒真式：测试断言具体 code/severity/退出码/摘要字符串，无恒真断言
  - [x] 单文件检查盲区：校验器 DC1/DC2/DC5/DC6/M4/M5/CLI 均有正反例（含 RULE-5 补测 3 项，共 13 测试）
  - [x] 设计独有约束有测试或取证：I-3/I-4/I-5/I-7 单测 + 全量实跑；I-1/I-2/I-6/I-8 读码/读文件
  - [x] 修正阻断项有测试：H1-H2-REAL 修复后全量校验 0 违规；RULE-5 发现均有回归/回写
- TDD 红→绿：10 errors（脚本缺失）→ 实现首跑 10 errors（dataclass 动态加载）→ 修复后 10/10 OK → RULE-5 补测 3 项后 13/13 OK；全量 47/47 OK。

---

## 5. 验收决定

**通过**（63/63 通过、0 失败、0 待办）。兼容性收尾口径：

1. COMPAT-3（Py3.10/3.13）：CI 基线 507f2006 已给出 ubuntu/windows × 3.10/3.13 E1 读数；本机 3.10.20 补跑校验器（25 files pass）+ `test_spec_docs`（13/13）补齐当前代码的 3.10 E1。
2. COMPAT-2（Linux/macOS）：Linux/Windows 取 E1 历史运行；macOS 无当前提交的 E1（fork workflow 已 `disabled_manually`，macOS runner 此前多次被取消），按决策降级 E3——脚本仅使用 stdlib（`re`/`json`/`pathlib`/`dataclasses`），无 `os.`/`sys.platform`/路径分隔符分支，`read_text(encoding="utf-8", errors="replace")` 跨平台一致；worker 跨平台行为由既有 macOS 3.13 CI 通过记录覆盖。
3. RULE-5 异基座复审已关闭：Qwen 3.8 Flash Next 三轮复审最终 **PASS（P1=P2=P3=0）**，见 REVIEW-R5-QWEN.md。

---

## 6. 签字

| 角色                    | 签字                                                                              | 日期       |
| ----------------------- | --------------------------------------------------------------------------------- | ---------- |
| 实施者（自评+修复）     | DeepSeek-V4.1-Flash 会话                                                          | 2027-01-01 |
| 审查者（RULE-4 自查）   | DeepSeek-V4.1-Flash 会话                                                          | 2027-01-01 |
| 审查者（RULE-5 异基座） | Qwen 3.8 Flash Next（opencode CLI · local/qwen3.8-flash-next；三轮复审最终 PASS） | 2027-01-01 |

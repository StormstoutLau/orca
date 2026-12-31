---
id: p004-engineering-standards-REVIEWS
type: discovery
version: 1.4
status: resolved
date: 2027-01-01
depends: 'p004-engineering-standards-RESEARCH v1.0, p004-engineering-standards-CHECKLIST v1.3, p004-engineering-standards-ACCEPTANCE v1.3, p004-engineering-standards-REVIEW-R5 v1.1'
upstream: null
---

# P-004 评审记录（Step 2 / 4 / 6 / 8 / 10）

> **审查者**: DeepSeek-V4.1-Flash 同一会话（单 Agent 自查，RULE-4 声明）
> **RULE-5 异质性**: 已由 Qwen 3.8 Flash Next（opencode CLI · `local/qwen3.8-flash-next`，Qwen 家族）三轮独立复审完成：首轮 PASS-WITH-FIXES（F-Q1~F-Q7）→ 第二轮 P2=0/P3=4（G-Q1~G-Q4）→ 第三轮 **PASS（P1=P2=P3=0）**，见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。
> **权限**: 只记录发现与处置；正文回写由实现者执行。

---

## Step 2 Review（RESEARCH.md v1.0，2027-01-01）

**方法**：完稿后独立复读全文 + `dc_validator --check-all` + 关键事实回读（F 盘 `SPEC_PROCESS.md`、`dc_validator.py`、插件 CI 文件）。

**机械读数**：`dc_validator --check-all RESEARCH.md` → `1 文件，0 结果，0 违规`（E1）。

| 编号   | 级别 | 发现                                                                                     | 处置                                                                                              |
| ------ | ---- | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| F-R2-1 | P3   | §6.1 提出新增 `ENGINEERING_STANDARDS.md`，但未明确它与 F 盘 `SPEC_PROCESS.md` 的权威顺序 | 已在 RESEARCH §3.3 写明双层映射；DESIGN 固定权威顺序并在规范文档落盘                              |
| F-R2-2 | P3   | 子集校验器若扫描模板/无 frontmatter 文件会误报                                           | RESEARCH §6.3 已声明仅校验有 frontmatter 的 DC 文档、排除模板与占位符；DESIGN/IMPLEMENTATION 固化 |

**结论**：P1=0 / P2=0 / P3=2（均已在后续文档约定处置）；**Step 2 通过（自查，RULE-4 已声明）**。

---

## Step 4 Review（DESIGN.md v1.0，2027-01-01）

**方法**：DESIGN 完稿后独立复读 + `dc_validator --check-all` + 对照 RESEARCH 发现与 ADR-0010 三问。

**机械读数**：`dc_validator --check-all DESIGN.md` → `1 文件，0 结果，0 违规`（E1）。

| 编号   | 级别 | 发现                                                                                              | 处置                                                                      |
| ------ | ---- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| F-D1-1 | P3   | `ENGINEERING_STANDARDS.md` 使用 `process-spec/active` frontmatter，需确认子集校验器支持该类型词表 | IMPLEMENTATION 固化 `TYPE_VOCAB` 含 `process-spec`；CI 显式传入该文件路径 |
| F-D1-2 | P3   | 子集校验器不覆盖 DC3/DC4/R7 全量，需避免被误读为替代 F 盘                                         | 规范文档 §1/§2 与 DESIGN I-1 已写明权威顺序；ACCEPTANCE 证据矩阵注明边界  |

**结论**：P1=0 / P2=0 / P3=2（实施期落实）；**Step 4 通过（自查，RULE-4 已声明；RULE-5 未满足见文首）**。

---

## Step 6 Review（IMPLEMENTATION.md v1.0，2027-01-01）

**方法**：IMPLEMENTATION 完稿后独立复读 + `dc_validator --check-all` + 接口签名/依赖/低效排除逐项核对。

**机械读数**：`dc_validator --check-all IMPLEMENTATION.md` → `1 文件，0 结果，0 违规`（E1）。

| 编号   | 级别 | 发现                                                                                                                   | 处置                                                                      |
| ------ | ---- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| F-I1-1 | P3   | 校验器若对每个链接重新解析目标 front-matter，P-001 多文档时可能重复 I/O                                                | IMPLEMENTATION §3.1 已注明目标 front-matter 缓存；实现按路径缓存          |
| F-I1-2 | P3   | `H1-H2-REAL.md` 修复为 `discovery/resolved` 后，其 `depends` 中的历史版本 `v0.4` 属正文元数据，不在 DC5 头部链接判据面 | 与 F 盘 `dc_validator` DC5 判据对齐（只查头部声明行），无需改历史 depends |

**结论**：P1=0 / P2=0 / P3=2（均记录处置）；**Step 6 通过（自查，RULE-4 已声明；RULE-5 未满足见文首）**。

---

## Step 8 Review（文档一致性，2027-01-01）

**方法**：四文档完稿后对读三对一致性 + 机械校验。

**机械读数**：

- `dc_validator --check-all RESEARCH/DESIGN/IMPLEMENTATION/CHECKLIST` → `4 文件，0 结果，0 违规`（E1）。
- 头部版本引用 grep：CHECKLIST→IMPLEMENTATION v1.0 / DESIGN v1.0；IMPLEMENTATION→DESIGN v1.0 / RESEARCH v1.0；DESIGN→RESEARCH v1.0（全部匹配）。

**对齐结论**：§1.1~§1.4 对读通过（RD-1~3、DI-1~4、IC-1~2、TERM-1），无文档间矛盾；Step 8 通过（自查，RULE-4 已声明）。

---

## Step 10 Review（验收自查，2027-01-01）

**方法**：按 CHECKLIST 逐项核对 + 取证矩阵复核（E1/E3/E5）+ ADD 四阶段。

**读数**：

- Python unittest：`Ran 47 tests ... OK`（2.599s；`test_spec_docs.py` 13/13，含 RULE-5 补测 3 项；初版 TDD 红 10 errors → 绿 10/10）。
- Node `node --test`：11/11 pass。
- 子集文档契约：`DC subset check passed: 25 files`（146.6–264.5ms；连续两次一致）。
- F 盘 `dc_validator --check-all`：`25 文件，2 结果(skip)，0 违规`。
- 统计：63 项 = 63 通过 + 0 失败 + 0 待办（COMPAT-2 macOS 降级 E3；COMPAT-3 本机 3.10 补跑）。
- 兼容性收尾：fork `spec-workflow-plugin` workflow 已 `disabled_manually`（2026-12-31 21:33 +08），507f2006 之后提交未触发 matrix；既有运行 52970050243/52972396808 给 Linux/Windows × Py3.10/3.13 E1；本机 3.10.20 补跑校验器 25 files pass + `test_spec_docs` 13/13；macOS 降级 E3 读码。

| 编号 | 级别 | 发现                             | 处置                                                                                                       |
| ---- | ---- | -------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| F-A1 | P3   | `H1-H2-REAL.md` 历史 DC2 违规    | 已修复并全量复核 0 违规                                                                                    |
| F-A2 | P3   | 子集校验器不覆盖 DC3/DC4/R7 全量 | 已在规范 §1 与 U-1 声明边界                                                                                |
| F-A3 | P3   | RULE-5 异基座复审未执行          | 已由 Qwen 3.8 Flash Next 三轮复审最终 PASS（P1=P2=P3=0，REVIEW-R5-QWEN.md）；F-Q1~F-Q7、G-Q1~G-Q4 全部回写 |

**结论**：无 P1/P2；**通过（63/63，0 待办；COMPAT-2/3 已结案）**。

---

## RULE-5 异基座复审回写（Qwen 3.8 Flash Next，2027-01-01）

- 审查输入：P-004 全部制品 + 校验器/测试/CI/规范 + 验证读数 bundle（sha256 `cc0b48fd…`）。
- 结论：**PASS-WITH-FIXES**（P1=0；P2=3：F-Q1 文件计数 22/24 矛盾、F-Q2 测试数 9/10 矛盾、F-Q3 §6 测试名失真；P3 表列 4 项：F-Q4 状态同步、F-Q5 §10.1 归并口径、F-Q6 降级/总计列测试缺口、F-Q7 命令可重放性 + 2 条补充说明）。
- 回写：F-Q1 以最终 25 files 重跑统一；F-Q2 改 13 测试；F-Q3 对齐测试名；F-Q4 RESEARCH/DESIGN/IMPLEMENTATION 置 `verified`，CHECKLIST 验收通过后置 `accepted`（原 `accepting` 仅在验收期间）；F-Q5 注记 §9 计入文档一致性；F-Q6 增补 3 个回归测试（13/13、全量 47/47）；F-Q7 命令统一仓根可重放 + 验收命令去占位符；补充说明澄清规范 §2.1 出处。
- 复测：子集 25 files pass（146.6–264.5ms）、F 盘 25 文件 0 违规、Python 47/47（2.599s）、Node 11/11。
- 第二轮复核（Qwen）：F-Q1~F-Q7 全部确认修复，P2=0；新发现 G-Q1~G-Q4（P3：正文状态行/PROGRESS 笔误/DI-4 计数/README cwd）已全部修复。
- 第三轮确认（Qwen）：G-Q1~G-Q4 全部确认修复，**最终 PASS（P1=0/P2=0/P3=0）**，无遗留发现。

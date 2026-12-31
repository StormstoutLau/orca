---
id: p004-engineering-standards-REVIEW-R5
type: discovery
version: 1.1
status: resolved
date: 2027-01-01
depends: 'p004-engineering-standards-CHECKLIST v1.2, p004-engineering-standards-IMPLEMENTATION v1.1, p004-engineering-standards-DESIGN v1.0, p004-engineering-standards-RESEARCH v1.0, p004-engineering-standards-REVIEWS v1.2'
upstream: null
reviewer: 'Qwen 3.8 Flash Next（opencode CLI · local/qwen3.8-flash-next）'
reviewer_family: qwen
implementer_family: deepseek
review_command: 'opencode run --standalone -m local/qwen3.8-flash-next --file .build/p004-review-bundle.md <review prompt>'
bundle_digest: cc0b48fd5a282c6ae1d7af1d22289d55b86cc38b1c7ba05859e56ad80e08fa7e
---

# P-004 RULE-5 异基座独立复审报告（Qwen 3.8 Flash Next）

> **审查者**: Qwen 3.8 Flash Next（opencode CLI，`local/qwen3.8-flash-next`），与实施者 DeepSeek-V4.1-Flash 属不同模型家族
> **审查性质**: 合并 Step 2/4/6/8/10 的独立复审；只读，未修改任何文件，未重跑任何命令
> **输入**: 附件 bundle（P-004 七份文档 + ENGINEERING_STANDARDS + check_spec_docs.py + test_spec_docs.py + README + CI + H1-H2-REAL + 验证读数），sha256 `cc0b48fd5a282c6ae1d7af1d22289d55b86cc38b1c7ba05859e56ad80e08fa7e`
> **注**: 审查报告标题写 P3=6，发现表实际列出 4 项 P3（F-Q4~F-Q7）及 2 条补充说明；本文件按发现表原样保留并在回写中逐项处置。

---

## 1. 审查结论

**PASS-WITH-FIXES** — P1 = 0，P2 = 3，P3 = 6（表列 P3 4 项 + 补充说明 2 项）

批次整体质量较高：T1 四文档齐全、TDD 红→绿有读数、E5 项如实登记、主仓边界纪律好、§10.1 行列算术自洽、34+10=44 测试数交叉吻合。但存在**统计读数与最终状态脱节（22 vs 24 files）**、**IMPLEMENTATION 测试计数与测试名与实际交付物矛盾**两类真实缺陷，需修复回写后方可关闭。本次复审本身构成 RULE-5 异基座复审补位，结果需回写 REVIEWS.md。

---

## 2. 发现表

| 编号 | 级别   | 位置                                                                                                                                          | 问题与依据                                                                                                                                                                                                                                                                                                                                                                                                                                    | 建议修复                                                                                                                                          |
| ---- | ------ | --------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| F-Q1 | **P2** | CHECKLIST §2.2 BASE-1 / §4 INV-5 / §6 PERF-1 / §9 DOC-4；REVIEWS Step 10；ACCEPTANCE §1 表行与注记；PROGRESS                                  | **文件计数读数 22 vs 24 矛盾，且 ACCEPTANCE 内部自相矛盾**：四文档与 REVIEWS 全部记录 `22 files pass` / `22 文件 0 违规`，但 ACCEPTANCE §1 注记写「全量 24 文件 0 违规」，文末 VERIFICATION READINGS 写 `24 files`。同一命令同一耗时（170.7ms）却文件数不同，说明 22 的读数是在 ACCEPTANCE/PROGRESS 落盘前采集的，**最终状态（24 files）的合规性未被验收文档内的读数覆盖**，违反 RULE-2 统计溯源（「逐项核对、非事后汇总」）与 I-5 的证据绑定 | 以最终状态重跑子集校验器与 F 盘 `dc_validator`，将 BASE-1/INV-5/PERF-1/DOC-4/REVIEWS/ACCEPTANCE 的读数统一回写为 24 files（或注明各读数时点快照） |
| F-Q2 | **P2** | IMPLEMENTATION §8.1 vs §8.3、CHECKLIST IRON-2、ACCEPTANCE §1                                                                                  | **测试数 9 vs 10 矛盾**：§8.1 写「测试数 9（正例 2 + 反例 6 + 退出码 1）」，但实际测试文件含 10 个 test 方法，且 §8.3 TDD 记录、CHECKLIST IRON-2、ACCEPTANCE 均写 10/10。属文档间矛盾（RD-3/IC-2 口径下应被 Step 8 拦截而未拦截）                                                                                                                                                                                                             | §8.1 改为 10，并按实际分类（如正例 2 + 反例 7 + CLI 1）                                                                                           |
| F-Q3 | **P2** | IMPLEMENTATION §6 错误处理实施表                                                                                                              | **5 个引用的测试名在交付测试文件中不存在**：`test_missing_fields`、`test_invalid_vocab`（实际为合并的 `test_missing_fields_and_invalid_vocab`）、`test_broken_link`、`test_code_span_link_ignored`（实际为 `test_broken_link_and_code_span_ignored`）、`test_missing_path_exit_2`（实际并入 `test_cli_exit_codes`）。错误场景→测试的证据映射失真；CHECKLIST §5 用的是正确名称，两文档互相矛盾                                                 | §6 测试列对齐实际测试名                                                                                                                           |
| F-Q4 | P3     | CHECKLIST front-matter（`status: accepting`）vs ACCEPTANCE（`resolved`）/ PROGRESS（Step 10 done）；RESEARCH/DESIGN/IMPLEMENTATION 仍 `draft` | **状态载体同步存疑**：验收决定已作出（有条件通过）且 ACCEPTANCE/PROGRESS 均 resolved/done，CHECKLIST 仍 accepting、前三文档仍 draft。F 盘「状态与 PROGRESS 同批同步」规则要求一致；附件未含 F 盘 accepted/verified 翻转时机的条文，故降为 P3                                                                                                                                                                                                  | 明确翻转口径：若「有条件通过」即成立，CHECKLIST 应转 `accepted`；四文档是否转 `verified` 按 F 盘规则补一句声明                                    |
| F-Q5 | P3     | CHECKLIST §10.1                                                                                                                               | **统计口径映射未声明**：8 类中无「文档完整性」类，§9 的 DOC-1~6（6 项）被并入「文档一致性」（10+6=16）才与 62 对账成立，但 RULE-2 口径声明未写明此归并规则，复核者需反推                                                                                                                                                                                                                                                                      | 在 §10.1 口径注中写明「§9 文档完整性 6 项计入文档一致性类」                                                                                       |
| F-Q6 | P3     | test_spec_docs.py                                                                                                                             | **测试缺口**：M4 仅覆盖「行算术不符」，**总计列与类行求和不符**的路径无测试；M4「诚实降级」（缺类行/非整数→静默跳过）无测试；DC5「目标无 version 不判定」无测试。降级路径恰是最易静默漏检的面                                                                                                                                                                                                                                                 | 补 3 个定向断言（总计列不符、缺类行跳过、目标无 version 跳过）                                                                                    |
| F-Q7 | P3     | IMPLEMENTATION §8.3 / CHECKLIST TDD-1                                                                                                         | **红/绿记录命令与规范命令不一致**：记录用 `discover -s tests`（隐含 cwd=impl/mcp），规范入口为 `discover -s examples/plugins/spec-workflow/impl/mcp/tests`。按记录命令在仓根原样重放会失败，RULE-3 可重放性弱                                                                                                                                                                                                                                 | 记录命令统一为仓根相对全路径形式                                                                                                                  |

补充说明（非独立发现）：

- ACCEPTANCE E1 行命令含占位符 `<全量 spec md + ENGINEERING_STANDARDS.md>`，非可原样重放命令，已并入 F-Q7 的口径问题。
- ENGINEERING_STANDARDS §2.1 标注「沿用 F 盘 v1.7.0」而权威为 v1.8.2，疑为档位定义出处注释，未列为缺陷。

---

## 3. 逐项核对

| 核对项                                                     | 结论     | 证据                                                                                                                                                                                                                                                                                                                                                                                                                                |
| ---------------------------------------------------------- | -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **T1 四文档与模板/章节完整性**                             | **部分** | 是：RESEARCH/DESIGN/IMPLEMENTATION/CHECKLIST + REVIEWS/ACCEPTANCE/PROGRESS 齐全；DESIGN 含 ADR-0010 三问、4 个替代方案含否决理由、U-1/U-2 四元块、Type-2 决策矩阵声明；IMPLEMENTATION §11 外部复用 N/A 含理由；CHECKLIST 每项含 DoR/DoD/测试方法/证据；ENGINEERING_STANDARDS 九章与 DESIGN §4.3 逐章对应。否：F 盘模板正文未附，模板逐节合规无法独立核验（E3 断言）                                                                 |
| **DC1/DC2/DC5/DC6/M4/M5 与 check_spec_docs.py 实现一致性** | **部分** | 是：实现与 IMPLEMENTATION §3.1/DESIGN §6-§7 描述逐条吻合（FM_WINDOW=10、七字段、CHECKLIST 状态词表按 id 含 `-CHECKLIST` 切换、RE_REF_HEADER 词表、M4 精确标题 `^###\s*10\.1\s*验收统计\s*$` 与八类集合、DC6 中文冒号容许）；TYPE_VOCAB 与 ENGINEERING_STANDARDS §2.2 词表一致。否：「逐字对齐 F 盘 dc_validator.py L30-42」为 E3 断言，dc_validator 源码未附，**子集与全量权威的一致性无法独立核验**——这正是 U-1 漂移风险的未闭合面 |
| **权威层级与主仓集成边界**                                 | **是**   | I-1 权威顺序（F 盘 > 主仓 AGENTS > 插件规范）在 ENGINEERING_STANDARDS §1 落盘；I-2 变更面仅 `examples/plugins/spec-workflow/**` + 插件 workflow，方案 B（复制 1028 行全量校验器）被明确否决并声明子集边界；§7 禁止改动清单含 `src/**`、根 AGENTS/STYLEGUIDE/package.json；CI 触发 paths 与改动面一致                                                                                                                                |
| **TDD 红→绿与测试正反例覆盖**                              | **部分** | 是：红（脚本缺失 FileNotFoundError → 首版 dataclass/future-annotations 10 errors）→ 绿（10/10、全量 44/44）读数链完整；34+10=44 与 RESEARCH 基线交叉吻合；正反例覆盖 DC1/DC2/DC5/DC6/M4/M5/CLI 退出码 0/1/2。否：F-Q2 计数矛盾、F-Q3 测试名失真、F-Q6 降级路径与总计列无测试                                                                                                                                                        |
| **证据矩阵 E1-E5 与 60/62 自洽**                           | **部分** | 是：§10.1 八类行与总计行列算术全部自洽（62=60+0+2，逐列求和验证通过）；E5 仅出现在未覆盖清单（COMPAT-2/3、RULE-5），符合「E5 禁止出现在结论」；取证矩阵含命令+读数+日期。否：F-Q1 的 22/24 矛盾使 INV-5/BASE-1/DOC-4/PERF-1 的证据与最终状态脱钩，ACCEPTANCE 同一文件内 22 与 24 并存，统计溯源（RULE-2）受损                                                                                                                       |
| **RULE-4 声明与本次 RULE-5 独立性**                        | **是**   | REVIEWS 与 ACCEPTANCE 文首均显式声明单 Agent 自查、**不声称满足 RULE-5**，并将异基座复审列为 E5 待办——声明诚实、无伪造 ✅。本复审由不同模型家族（Qwen）完成，构成 RULE-5 补位；但批次文档尚未回写本复审结果，关闭前需补记                                                                                                                                                                                                           |

---

## 4. 诚实限制声明

1. **仅基于附件**：未修改任何文件、未重跑任何命令。所有「实跑读数」（44/44、11/11、22/24 files、170.7ms、spec_gate ok）均为实施者提供，本审查只核验其内部一致性，不背书其真实性。
2. **F 盘文件未附**：`SPEC_PROCESS.md` v1.8.2 正文、`dc_validator.py`、四份模板均未附。因此 RULE-1~6 原文细则、M4 八类定义、DC5 头部行词表、「词表逐字对齐 L30-42」、模板章节合规性均无法独立核验（对应 F-Q8 类风险，已并入第 2/3 节说明）。
3. **未附制品**：`DEVLOG.md`（DOC-6 证据）、`git diff --stat` 输出（INV-2）、GitHub Actions 运行记录（COMPAT-2/3 仍为待验收，本复审不改变其状态）、H1-H2-REAL 修复前的原始 front-matter。
4. **RULE-1 时序独立无法核验**：各步 Review 是否确为「完稿后独立 pass」只能从记录推断，附件不含时间戳证据。
5. 本复审结论为 **PASS-WITH-FIXES**：F-Q1~F-Q3 修复回写并复核后，批次可关闭；COMPAT-2/3 仍须推送后以 CI 实际读数关闭。

---

## 5. 实现者回写（RULE-5 单向权限，2027-01-01）

- F-Q1（P2）：以最终状态重跑并统一回写文件计数为 **25 files**（含新增 REVIEW-R5 文件）；子集 `DC subset check passed: 25 files`、F 盘 `25 文件，2 skip，0 违规`；PERF-1 记录 146.6–264.5ms。
- F-Q2（P2）：IMPLEMENTATION §8.1 测试数改为 **13**（初版 10 + RULE-5 补测 3）。
- F-Q3（P2）：IMPLEMENTATION §6 测试列全部对齐实际测试名（`test_missing_fields_and_invalid_vocab`、`test_broken_link_and_code_span_ignored`、`test_cli_exit_codes` 等）。
- F-Q4（P3）：按 F 盘既有批次惯例将 RESEARCH/DESIGN/IMPLEMENTATION 置 `verified`，CHECKLIST 保持 `accepting`（F 盘无 `accepted` 实例），口径写入 PROGRESS。
- F-Q5（P3）：CHECKLIST §10.1 注明 §9 文档完整性 DOC-1~7 计入文档一致性类（§1 10 项 + §9 7 项 = 17；总计 63/61/2）。
- F-Q6（P3）：`test_spec_docs.py` 增补 3 个回归测试（`test_checklist_stats_total_mismatch`、`test_checklist_stats_missing_category_skipped`、`test_version_ref_target_without_version_skipped`）→ 13/13 OK；全量 47/47 OK（2.599s）。
- F-Q7（P3）：TDD/验收命令统一为仓根可重放形式；ACCEPTANCE 替换占位符命令为完整 PowerShell 可重放命令。
- 补充说明：ENGINEERING_STANDARDS §2.1 澄清「档位定义源自 F 盘 v1.7.0，权威文档为 v1.8.2」；规范版本 1.0→1.1。
- 复测读数（2027-01-01）：子集 25 files pass（146.6–264.5ms，两次一致）；F 盘 `dc_validator --check-all` 25 文件 0 违规（2 skip）；Python 47/47；Node 11/11。

---

## 6. 第二轮复核（Qwen 3.8 Flash Next，2027-01-01）

- **结论**：**PASS-WITH-FIXES**（P1=0 / P2=0 / P3=4）。
- **F-Q1~F-Q7 核对**：全部确认已真实修复（对照更新后的文档/校验器/测试代码，不依赖自述）；DOC-7 与 63=61+0+2 自洽；13/13 与 47/47 记录一致；状态翻转口径清晰。
- **新发现（均为非阻塞 P3）**：
  - G-Q1：RESEARCH/DESIGN/IMPLEMENTATION 正文状态行仍写 draft，与 front-matter `verified` 矛盾。
  - G-Q2：PROGRESS Step 10 证据写 `61=61+0+2`，应为 `63=61+0+2`。
  - G-Q3：CHECKLIST DI-4 证据写「新增 4 文件」，实际新增 3 文件（规范/校验器/测试）。
  - G-Q4：`impl/README.md` Development 段命令 cwd 口径混用（插件根 vs 仓根）。
- **实现者处置**：G-Q1 三处正文状态行同步为 verified/验收中；G-Q2 改 `63=61+0+2`；G-Q3 改「新增 3 文件 + 修改 3 处 + 本批文档」；G-Q4 README 加「From the repository root:」并统一为仓根全路径。全部已回写并复测。

---

## 7. 第三轮确认（Qwen 3.8 Flash Next，2027-01-01）

- **G-Q1~G-Q4 核对**：全部确认已修复（附件证据逐项通过）。
- **最终结论**：**PASS** — P1 = 0，P2 = 0，P3 = 0；无遗留发现。
- **附带一致性复核**：§10.1 八类行与总计 63/61/2 自洽；测试 13 与 47/47 一致；front-matter 版本引用与状态词表全部匹配。
- **诚实限制**：仅基于附件静态核对，未重跑命令；F 盘 `SPEC_PROCESS.md`/`dc_validator.py` 全文、DEVLOG、git diff、CI 记录未附；COMPAT-2/3 仍待推送后 CI 实际读数。

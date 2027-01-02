---
id: p007-ocr-evidence-mapper-REVIEWS
type: discovery
version: 1.0
status: resolved
date: 2027-01-01
depends: 'p007-ocr-evidence-mapper-RESEARCH v1.0, p007-ocr-evidence-mapper-DESIGN v1.0, p007-ocr-evidence-mapper-IMPLEMENTATION v1.0'
upstream: null
---

# P-007 评审记录（Step 2 / 4 / 6 / 8 / 10）

> **审查者**: DeepSeek-V4.1-Flash 同一会话（单 Agent 自查，RULE-4 声明）
> **RULE-5 异质性**: 由 Qwen 3.8 Flash Next（opencode CLI · `local/qwen3.8-flash-next`，Qwen 家族）五轮独立复审：首轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=9，R5-1~R5-9 全部回写）→ 第二轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=1，G-Q1 已回写）→ 第三轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=1，H-Q1 已回写并翻转最终状态）→ 第四轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=2，I-Q1/I-Q2 已回写）→ 第五轮 **PASS（P1=P2=P3=0，J-Q=0）**；见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。
> **权限**: 只记录发现与处置；正文回写由实现者执行。
> **复盘说明（R5-5）**：本批按 TDD 先写测试与实现、再落四文档（同日完成），故 Step 2/4/6/8 的评审记录为文档完稿后按**当时可及对照物**补记，涉及实现的核对标注「实现后 Step 9 复核补记」；不改变发现与处置。

---

## Step 2 Review（RESEARCH.md v1.0，2027-01-01）

**方法**：完稿后独立复读全文 + 对照 P-006 RESEARCH §4.2.1、OCR 源码/官方文档与既有 `evidence.py`/`spec_service.py`/schema 回读 + 子集校验器初跑；实现后于 Step 9 复核映射规则与测试一致（补记）。

**机械读数**：子集校验器对 P-007 文档初跑 0 违规（读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1）。

| 编号   | 级别 | 发现                                                                                      | 处置                                                                                      |
| ------ | ---- | ----------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| F-R2-1 | P3   | SARIF `partial` 仍 `executionSuccessful=true`，与 P-006「partial→failed」fail-closed 冲突 | 已在 RESEARCH §3.2.2/§4.3/§6.4 登记限制并建议状态敏感场景优先 JSON；DESIGN §6.2/§6.4 固化 |
| F-R2-2 | P3   | JSON `comments[]` 无指纹，跨版本/跨运行无法稳定对齐 finding                               | 已在 RESEARCH §3.2.2/§4.1 明确自算 16hex 指纹；DESIGN §6.2 固化规则                       |

**结论**：P1=0 / P2=0 / P3=2（均已在设计/实施处置）；**Step 2 通过（自查，RULE-4 已声明）**。

---

## Step 4 Review（DESIGN.md v1.0，2027-01-01）

**方法**：DESIGN 完稿后独立复读 + 对照 RESEARCH 发现、P-006 §4.2.1、ADR-0010 三问、既有链路接口与模块/不变式逐项核对；实现后于 Step 9 复核接口签名一致（补记）。

**机械读数**：子集校验器对 DESIGN.md 0 违规（E1）。

| 编号   | 级别 | 发现                                            | 处置                                               |
| ------ | ---- | ----------------------------------------------- | -------------------------------------------------- |
| F-D1-1 | P3   | 方案 D（读取时动态扫描 OCR 产物）需显式否决理由 | DESIGN §5.4 已列否决理由（破坏只读/单一真值/去重） |
| F-D1-2 | P3   | `disposition` 不得用 OCR 未提供的采纳信号伪造   | DESIGN §6.2/§6.4 固定 `unrecorded`，并登记限制     |

**结论**：P1=0 / P2=0 / P3=2（均在实施期落实）；**Step 4 通过（自查，RULE-4 已声明；RULE-5 见文首）**。

---

## Step 6 Review（IMPLEMENTATION.md v1.0，2027-01-01）

**方法**：IMPLEMENTATION 完稿后独立复读 + 对照 DESIGN §4 签名与代码逐项核对 + 测试读数复核。

**机械读数**：子集校验器对 IMPLEMENTATION.md 0 违规（E1）。

| 编号   | 级别 | 发现                                                            | 处置                                                                                                |
| ------ | ---- | --------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| F-I1-1 | P3   | `evidence._redact` 改名公开为 `redact` 需保证 `append` 行为不变 | 仅改名不改函数体；既有 `test_evidence.py` 9/9 回归 + 全量 70/70（IMPLEMENTATION §3.2/§7）           |
| F-I1-2 | P3   | 大量 findings/warnings 可能触发 64KB 上限                       | 截断策略（findings ≤20、message ≤200、warnings ≤10）+ 合成证据行约 1KB（IMPLEMENTATION §3.1/§10.2） |

**结论**：P1=0 / P2=0 / P3=2（均已落实）；**Step 6 通过（自查，RULE-4 已声明；RULE-5 见文首）**。

---

## Step 8 Review（文档一致性，2027-01-01）

**方法**：四文档完稿后对读三对一致性 + 机械校验。

**机械读数**：四文档 + 评审/验收/进度文件经子集校验器与 F 盘 `dc_validator --check-all` 全量复核 0 违规（读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1）。

**对齐结论**：§1.1~§1.4 对读通过（DOC-1~DOC-4），无文档间矛盾；Step 8 通过（自查，RULE-4 已声明）。

---

## Step 10 Review（验收自查，2027-01-01）

**方法**：按 CHECKLIST 逐项核对 + 取证矩阵复核（E1/E3）+ ADD 四阶段。

**读数**：

- Python unittest：`Ran 70 tests in 3.551s OK`（首轮 3.481s；RULE-5 首轮 R5-3 补断言后 3.551s；基线 59 → 70，+11；`test_ocr_evidence.py` 9、`test_tools.py` 10、`test_mcp_protocol.py` 1）。
- Node `node --test`：`tests 11 / pass 11 / fail 0`。
- 子集文档契约：0 违规；F 盘 `dc_validator --check-all`：0 违规（见 ACCEPTANCE §1）。
- 合成 fixture 导入：3 文件 → `imported=3`（244ms）；重跑 `skipped=3`（230ms）；`evidence/agent-tool.jsonl` 3 行 `ocr.review`（ok=2/failed=1）。
- 统计：44 项 = 44 通过 + 0 失败 + 0 待办（RULE-5 三轮发现全部回写，最终状态翻转）。

| 编号 | 级别 | 发现                                                                          | 处置                                                                                                                                                   |
| ---- | ---- | ----------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| F-A1 | P3   | 跨平台 Linux/macOS 无当前提交 E1（fork workflow 已禁用）                      | 按 P-004 同口径降级 E3 读码（pathlib/utf-8-sig/无平台分支），Windows 实测 E1；ACCEPTANCE §1 如实标注                                                   |
| F-A2 | P3   | 写失败/判重读失败（`EVIDENCE_WRITE_FAILED`/`EVIDENCE_READ_FAILED`）未单独单测 | 已在 IMPLEMENTATION §6 如实标注「未单独单测（权限注入跨平台不稳定），读码 E3」                                                                         |
| F-A3 | P3   | 真实 OCR 产物未取证（E5），合成 fixture 不能替代真实样本验收                  | 已在 RESEARCH §3.2.3/§6.4、ACCEPTANCE §1 显式标注；2027-01-02 真实 JSON 与 SARIF（空/2 findings/partial）全部取证并导入（ACCEPTANCE §7/§7.5），E5 关闭 |
| R5-1 | P3   | SARIF `critical`→`error`→`high` 严重度有损未登记                              | 已补 DESIGN §6.4 / RESEARCH §4.3 登记（无法区分 critical/high，记 high；敏感场景优先 JSON）                                                            |
| R5-2 | P3   | SARIF `skipped` 亦映射为 `success`/ok 未登记                                  | 已补 DESIGN §6.4 / RESEARCH §4.3 登记（skipped 亦 `executionSuccessful=true` → ok）                                                                    |
| R5-3 | P3   | Iron Law 勾选过度：`MAX_WARNINGS=10`/`MAX_FILES=50`/后缀大小写无测试          | 已在既有 3 个测试补断言（11 warnings→10、55 findings→50 files、`upper.JSON`）；70/70（3.551s）                                                         |
| R5-4 | P3   | IMPLEMENTATION §2.1/§5.1「既有 CI ✅」与禁用事实矛盾                          | 已改为「CI matrix 存在但已禁用（E3）；Windows 本机 E1」                                                                                                |
| R5-5 | P3   | Step 2/4 方法行提到 Step 9 才创建的 `ocr_evidence.py`（时间倒挂）             | 已补复盘说明并改方法行为当时可及对照物 + Step 9 复核补记                                                                                               |
| R5-6 | P3   | step=5 读数依赖导入时点文档状态                                               | ACCEPTANCE §1 已注明时点与重放将记 step=7                                                                                                              |
| R5-7 | P3   | FUNC-7 称 3 行都带 `usage`（SARIF 行无 `usage`）                              | FUNC-7 已改为 JSON 行另带 usage/budgetExceeded；SARIF 行无 usage 符合设计                                                                              |
| R5-8 | P3   | fixture「gitignore」仅本地 `.git/info/exclude`                                | RESEARCH §2.1/PROGRESS 已改口本地 exclude（不改仓库 `.gitignore`，遵守插件边界）                                                                       |
| R5-9 | P3   | 来源清单含未使用 `acp/internal/contract/result.go`；基线括注仅 25/59          | 已删未用锚点；基线括注列全 8 文件（7+9+8+1+11+13+5+5=59）；`cli-reference` 改 L256-L338                                                                |
| G-Q1 | P3   | R5-8 口径残留：IMPLEMENTATION §10 Step 3 仍写「合成，gitignore」              | 已改为「合成，经本地 `.git/info/exclude` 排除」；全仓 grep 无其他 P-007 残留                                                                           |
| H-Q1 | P3   | 第二轮→第三轮轮次状态措辞残留 8 处（ACCEPTANCE/CHECKLIST/REVIEWS/PROGRESS）   | 已统一为「第二轮 PASS-WITH-FIXES（G-Q1）→ 第三轮（H-Q1）→ 最终状态翻转」；DOC-7/ADD-2 置通过，44/44/0/0                                                |
| I-Q1 | P3   | CHECKLIST §9 文档完整性表残留「待 RULE-5」（§9 不计入 44 项，算术不受影响）   | 已改为「是（RULE-5 复审完成）」                                                                                                                        |
| I-Q2 | P3   | round1~3 bundle 哈希/字节数为 LF 字符串值，与磁盘 UTF-8+CRLF 实值不符         | 已按盘上实值回填 round1~4 哈希/字节数并注明口径；bundle 脚本改为按写入字节计算哈希                                                                     |

**结论**：自查无 P1/P2；RULE-5 五轮复审最终 **PASS（P1=P2=P3=0，J-Q=0）**，四轮发现（R5-1~R5-9、G-Q1、H-Q1、I-Q1/I-Q2 共 13 项 P3）全部回写；见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。

---

## RULE-5 异基座复审回写（Qwen 3.8 Flash Next，2027-01-01）

- 审查输入：首轮 bundle `.build/p007-review-bundle-round1.md`（sha256 `ce02edbfcb095495863425a0d5255aa1fd08b1727aa76a805dfc77c94ca13a6b`，274956 bytes）：八份 P-007 文档、全部实现/测试/schema/pyproject、`evidence/agent-tool.jsonl`、3 个合成 fixture、OCR 源码/官方文档摘录、P-003/DEVLOG/README/USAGE/规范回写摘录、验证读数。
- 首轮结论：**PASS-WITH-FIXES**（P1=0 / P2=0 / P3=9：R5-1~R5-9；核心映射、指纹、digest、去重、测试数、证据行与源码行号经 Qwen 独立复算全部吻合）。
- 回写：R5-1/R5-2 补 SARIF 有损登记；R5-3 补 3 组断言（warnings/files 上限与后缀大小写）；R5-4 改 CI 口径；R5-5 补复盘说明并改方法行；R5-6 注明 step 时点；R5-7 修正 FUNC-7 措辞；R5-8 改本地 exclude 口径；R5-9 删未用锚点并列全基线文件。
- 复测：Python 70/70（3.551s）、Node 11/11。
- 第二轮复核（Qwen，bundle `.build/p007-review-bundle-round2.md` sha256 `584e4c8753ef57c99ca64e4e4f61af9b414d7aaaa9fa0797560cea8eb8aaac6d`，293984 bytes）：R5-1~R5-9 全部确认修复（Qwen 独立实跑 70/70、digest/指纹/算术/校验器复算命中）；新发现 G-Q1（P3：IMPLEMENTATION §10 Step 3 残留「gitignore」措辞）→ 已改为本地 `.git/info/exclude` 口径并全仓 grep 确认无残留。
- 第三轮复核（Qwen，bundle `.build/p007-review-bundle-round3.md` sha256 `194c9dabc7b7970eea39598fc714d008522e7a3d6bd20c6c651c1ebdb4014a90`，297018 bytes）：G-Q1 确认修复、R5-1~R5-9 全部关闭（Qwen 独立实跑 70/70、Node 11/11、digest/指纹/算术/校验器复算命中）；新发现 H-Q1（P3：轮次状态措辞残留 8 处）→ 已统一轮次口径并翻转最终状态（CHECKLIST `accepted` 44/44/0/0，其余 `resolved`）。
- 第四轮复核（Qwen，bundle `.build/p007-review-bundle-round4.md` sha256 `5594fd178934a04038c765c0125b66334dc47147183d2b79702b0300c9b88ca4`，301808 bytes）：H-Q1 的 8 处确认修复、R5-1~R5-9/G-Q1 保持关闭（Qwen 独立实跑 70/70、digest/指纹/算术/校验器/边界复算命中）；新发现 I-Q1（CHECKLIST §9 残留「待 RULE-5」）与 I-Q2（bundle 哈希为 LF 字符串值）→ 均已回写（§9 改「RULE-5 复审完成」；round1~4 哈希/字节数按磁盘实值回填并注明口径）。
- 第五轮复核（Qwen，bundle `.build/p007-review-bundle-round5.md` sha256 `e73ea679dbc514aab6fca28ace934c0e4a760064ce9af8c67577dde76fc12c30`，301902 bytes）：I-Q1/I-Q2 确认修复（盘上实值哈希逐枚核对）、H-Q1 8 处与 R5-1~R5-9/G-Q1 保持关闭；独立复算测试 70、证据 3 行、digest/指纹、算术 44=44+0+0、校验器 44 files 全命中；无新发现（J-Q=0）；**最终 PASS（P1=P2=P3=0）**。

---

## 后续变更（2027-01-02）：真实产物复核与修复

- 真实 OCR 运行（OCR v1.15.7 / A 站 halogen Qwen / `fe1312f4`）产出 `status=complete`、5 findings（均落在 `ocr_evidence.py`）：2 medium + 3 low；真实 JSON 产物经 `import-ocr-evidence` 导入为第 4 行 `ev-90d109115c3e`（`runId=ocr-dc918bb79b4d5825`, step=7, 2,826 bytes），E5（JSON）关闭，详见 [ACCEPTANCE.md](./ACCEPTANCE.md) §7。
- F-A3 更新：真实 JSON 产物已取证；真实 SARIF 产物仍留 P-006 U-1。
- 修复 2 个 medium：① SARIF `region.endLine` 缺省回退 `startLine`（SARIF 2.1.0 §3.30.6）；② `runs[1:]` findings 不再丢弃，全部 run 的 `invocations[0].executionSuccessful is True` 才 `ok`（fail-closed）。既有 `test_sarif_invocation_status_fail_closed` 补断言，Python 70/70、Node 11/11 绿。
- 真实 SARIF 取证（2027-01-02）：2 次运行（`e3f389ab` 空 results 1 文件 112s；`fe1312f4` 2 findings）→ 导入第 5/6 行 `ev-b75da6b55330`/`ev-f0ecc59f7fe8`，`evidenceCount=6`；真实 SARIF 验证 `results→findings`、`level→severity`、`ocrFinding/v1` 指纹、空 results、invocation→ok；见 [ACCEPTANCE.md](./ACCEPTANCE.md) §7.3。
- 真实 SARIF `partial` 取证（2027-01-02）：`--max-tokens-budget 600000` 触发 `terminal_state=partial`（6 selected/4 completed/2 failed budget），SARIF `executionSuccessful=true` + 3 条 notifications → mapper `ok`/`success`/`warnings=3`（与登记有损行为一致）；导入第 7 行 `ev-3ea8857d28b9`（`ocr-c473128bdda848a5`，2,367 bytes），`evidenceCount=7`；E5 关闭，见 [ACCEPTANCE.md](./ACCEPTANCE.md) §7.5。
- 4 个 low 已修（2027-01-02 后续，ACCEPTANCE §7.4）：`iterdir()` OSError 包装为 `OCR_RUN_INVALID`、SARIF 外部指纹经 `_clean` 脱敏、`level` 缺省/空默认 `warning`、`region.startLine` 缺省默认 1；既有测试补断言，70/70 绿。

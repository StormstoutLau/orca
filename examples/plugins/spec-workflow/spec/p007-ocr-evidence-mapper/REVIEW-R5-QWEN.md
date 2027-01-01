---
id: p007-ocr-evidence-mapper-REVIEW-R5
type: discovery
version: 1.0
status: resolved
date: 2027-01-01
depends: 'p007-ocr-evidence-mapper-RESEARCH v1.0, p007-ocr-evidence-mapper-DESIGN v1.0, p007-ocr-evidence-mapper-IMPLEMENTATION v1.0'
upstream: null
---

# P-007 RULE-5 异基座复审报告（Qwen 3.8 Flash Next）

> **复审结论**: 五轮复审最终 **PASS（P1=P2=P3=0，J-Q=0）**：首轮 PASS-WITH-FIXES（9 P3，R5-1~R5-9）→ 第二轮 PASS-WITH-FIXES（1 P3，G-Q1）→ 第三轮 PASS-WITH-FIXES（1 P3，H-Q1）→ 第四轮 PASS-WITH-FIXES（2 P3，I-Q1/I-Q2）→ 第五轮 **PASS**；累计 13 项 P3 全部回写。

> **审查者**: Qwen 3.8 Flash Next（opencode CLI · `-m local/qwen3.8-flash-next`，Qwen 家族；非实施者 DeepSeek-V4.1-Flash）
> **审查输入**: 首轮 bundle `.build/p007-review-bundle-round1.md`（sha256 `ce02edbfcb095495863425a0d5255aa1fd08b1727aa76a805dfc77c94ca13a6b`，274956 bytes）：八份 P-007 文档、`ocr_evidence.py`、`evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、`mcp_server.py`、`errors.py`、`evidence-record.schema.json`、4 个测试文件、`pyproject.toml`、`evidence/agent-tool.jsonl`（3 行）、3 个合成 fixture、OCR 源码/官方文档摘录、P-003/DEVLOG/README/USAGE/规范回写摘录、验证读数。
> **权限**: 只读审查，不修改文件；发现由实施者回写。
> **原始输出**: `.build/p007-review-qwen-raw.txt`、`.build/p007-review-qwen-round{2,3,4,5}-raw.txt`（本地临时文件，经本地 `.git/info/exclude` 排除）
> **bundle 哈希口径（I-Q2）**：下表 sha256/字节数均为 `.build/` 磁盘文件实值（UTF-8 + CRLF 行尾）；I-Q2 前记录的 LF 字节数/哈希已按盘上实值回填，`.build/` 为可再生临时件。

---

## 第一轮（2027-01-01）

**结论**: **PASS-WITH-FIXES**（P1 = 0，P2 = 0，P3 = 9）

**通过项摘要**：

- 测试数与基线（Qwen 独立复算）：全仓 tests 目录实测 70 个 `def test_`；`test_ocr_evidence.py` 9、`test_tools.py` 10、`test_mcp_protocol.py` 1、`test_evidence.py` 9、`test_rpc_evidence.py` 7 → 基线 59→70（+11）成立；TDD 红/绿读数内部自洽。
- 指纹/digest 独立复算全部命中：三个 fixture 的 sha256 与证据行 `digest` 逐字节一致（`3971d16f…`/`98cf057e…`/`b57c607a…`）；JSON 自算指纹 `73cad849d161d1e3`、`f27b2f3b047c66ea`、`78f3f8c782e71eb2` 与 `sha256(path|start|end|category|content)[:16]` 一致；SARIF 行指纹为 `ocrFinding/v1` 原样透传；SARIF 行 `runId=ocr-98cf057eb6e84ea6` = digest[7:23] 正确。
- 证据行与读数一致：3 行、id/状态（ok=2/failed=1）、`ev-eb8f0a0257ac` partial→failed+budgetExceeded+warnings=1、行序 = 文件名字典序，均与 ACCEPTANCE/CHECKLIST 读数一致；行大小约 1.1-1.2KB。
- OCR 源码锚点逐条命中：output.go L288/L337、sarif.go L19/L153/L187/L288/L299/L314、cli-reference.md L255/L273/L302/L313、manifest.go 四终态、pool.go AgentWarning、shared_flags 三格式；OCR 快照确无 `.git`。
- 代码↔DESIGN 一致性：常量（512KB=524288/20/50/10/200/16hex/80）、状态表（含 manifest 回退、fail-closed、budget 不覆盖 status）、summary 格式与 max 严重度排序、usage 仅非 bool int、`budgetExceeded` 仅 true 时写、`disposition=unrecorded`、错误码与 `exceeds` 消息、`ALLOWED` 白名单、CLI 子命令、schema 新字段+双层 `additionalProperties:false` 逐项吻合；无恒真断言。
- CHECKLIST 算术：44=7+7+6+7+6+2+4+5，42 通过+2 待办（DOC-7/ADD-2）分类计数与逐项状态一致。
- 边界（INV-5）：`git status` 实测 12 修改+3 新增，全部在 `examples/plugins/spec-workflow/**`，无 `src/`、无 OCR 仓改动。
- E5 与 SARIF partial 诚实登记：合成 fixture 在六处一致标注「合成，非真实产物」，U-1 四元块完整；SARIF partial 限制与 `sarif.go` 源码事实相符。

| 编号 | 级别 | 发现与证据                                                                                                                                  | 处置                                                                                                                                                                |
| ---- | ---- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| R5-1 | P3   | SARIF 严重度有损未登记：`critical`→`error`（sarif.go L174-L185）→映射器 `error`→`high`，critical 被记为 high；§6.4/§4.3 只登记 partial 有损 | 已补 DESIGN §6.4 / RESEARCH §4.3：「SARIF 无法区分 critical/high（记 high），严重度敏感场景优先 JSON」                                                              |
| R5-2 | P3   | SARIF `skipped` 运行同样映射为 `success`/ok（`executionSuccessful=(terminal_state != failed)` 对 skipped 亦 true），§6.4 未登记             | 已补 DESIGN §6.4 / RESEARCH §4.3：skipped 亦 `executionSuccessful=true` → `ok`（`ocrStatus=success`）                                                               |
| R5-3 | P3   | Iron Law「设计独有约束无测试」勾选过度：`MAX_WARNINGS=10`、`MAX_FILES=50` 截断与后缀大小写不敏感无测试                                      | 已在既有 3 个测试补断言：11 warnings→10 条 + `warnings=11`；55 findings→50 files + `findingCount=55`；`upper.JSON` 被 `discover_outputs` 识别；复测 70/70（3.551s） |
| R5-4 | P3   | IMPLEMENTATION §2.1/§5.1 写「✅ 既有 CI 3.10/3.13」与 COMPAT-2/F-A1 的「workflow 已禁用、当前提交无 CI E1」矛盾                             | 已改为「CI matrix 存在但已禁用（E3）；Windows 本机 E1」                                                                                                             |
| R5-5 | P3   | REVIEWS.md Step 2 方法行称对照 `ocr_evidence.py`（Step 9 才创建），时间倒挂                                                                 | 已在 REVIEWS 头部补复盘说明（TDD 先实现后落文档，评审记录按当时可及对照物补记）；Step 2/4 方法行改为实际对照物 + 「实现后 Step 9 复核补记」                         |
| R5-6 | P3   | step=5 读数不可精确复放：`parse_step` 优先读 CHECKLIST（现声明 Step 7-8），重放新记录 step 将为 7                                           | 已在 ACCEPTANCE §1 注明 step=5 为 CHECKLIST 落盘前读数，今日重放新记录记 `step=7`（既有 3 行幂等不变）                                                              |
| R5-7 | P3   | FUNC-7 称 3 条记录带 `usage`，但 SARIF 行 `ev-02ea750c5e49` 无 `usage` 键（DESIGN §6.2 规定 SARIF 不写 usage）                              | 已改 FUNC-7：「JSON 行另带 usage/budgetExceeded；SARIF 行无 usage，符合 DESIGN §6.2」                                                                               |
| R5-8 | P3   | fixture「gitignore」仅本地成立：`git check-ignore -v` 显示忽略来源 `.git/info/exclude:8`，仓库 `.gitignore` 未含 `.build/`                  | 已将 RESEARCH §2.1/PROGRESS 口径改为「经本地 `.git/info/exclude` 排除」（不改仓库 `.gitignore`，遵守插件边界）                                                      |
| R5-9 | P3   | 来源清单含未使用锚点 `acp/internal/contract/result.go L99-L128`；RESEARCH §3.1 基线括注仅列 4 文件 25 项（实际 59 含 8 个测试文件）         | 已删除未用来源锚点（§2.1/§7）；基线括注列全 8 文件（7+9+8+1+11+13+5+5=59）；`cli-reference.md` 行号改 L256-L338                                                     |

**修复后复测**: Python `Ran 70 tests in 3.551s OK`；Node `tests 11 / pass 11 / fail 0`；子集校验器与 F 盘 `dc_validator` 0 违规（第二轮 bundle 附最新读数）。

---

## 第二轮（2027-01-01）

**审查输入**: 增量确认 bundle `.build/p007-review-bundle-round2.md`（sha256 `584e4c8753ef57c99ca64e4e4f61af9b414d7aaaa9fa0797560cea8eb8aaac6d`，293984 bytes）：R5-1~R5-9 修复后的八份文档、全部实现/测试/schema/pyproject、evidence jsonl、3 个合成 fixture、OCR 源码/官方文档摘录、回写摘录、更新读数。

**结论**: **PASS-WITH-FIXES**（P1 = 0，P2 = 0，P3 = 1）

**逐项确认**: R5-1~R5-9 全部真实落地——SARIF 有损登记与 `sarif.go` L174-L185/L314-L332 吻合；R5-3 补断言经 Qwen 实跑 `Ran 70 tests in 3.619s OK`（exit=0）；R5-4~R5-9 文档/来源/基线/行号修正一致；独立复算 digest 三枚、指纹三枚、测试数 70、CHECKLIST 算术 44=42+0+2、子集 44 files、F 盘 44 文件 0 违规、边界 12 修改+3 新增均命中，无新引入矛盾。

| 编号 | 级别 | 发现与证据                                                                                                      | 处置                                                                             |
| ---- | ---- | --------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| G-Q1 | P3   | R5-8 口径清理不彻底：IMPLEMENTATION §10 Step 3 仍写「生成 `.build/p007-ocr-fixtures/{...}`（合成，gitignore）」 | 已改为「合成，经本地 `.git/info/exclude` 排除」；全仓 grep 确认无其他 P-007 残留 |

**修复后复测**: Python 70/70 OK；子集校验器 44 files 0 违规；F 盘 44 文件 2 skip 0 违规；gate/audit ok=true。

---

## 第三轮（2027-01-01）

**审查输入**: 增量确认 bundle `.build/p007-review-bundle-round3.md`（sha256 `194c9dabc7b7970eea39598fc714d008522e7a3d6bd20c6c651c1ebdb4014a90`，297018 bytes）：G-Q1 修复后的八份文档、全部实现/测试/schema/pyproject、evidence jsonl、3 个合成 fixture、OCR 源码/官方文档摘录、回写摘录、更新读数。

**结论**: **PASS-WITH-FIXES**（P1 = 0，P2 = 0，P3 = 1）

**逐项确认**: G-Q1 已修复（IMPLEMENTATION §10 Step 3 为本地 `.git/info/exclude` 口径，全仓 grep 无 P-007 规范性残留）；R5-1~R5-9 与 G-Q1 全部关闭；Qwen 独立实跑 `Ran 70 tests OK`（exit=0）、Node `tests 11 / pass 11 / fail 0`、digest 三枚/指纹三枚/CHECKLIST 算术 44=42+0+2/子集 44 files/F 盘 44 文件 0 违规/18 个相对链接全部命中。

| 编号 | 级别 | 发现与证据                                                                                                                                                                              | 处置                                                                                                                                                            |
| ---- | ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| H-Q1 | P3   | 第二轮→第三轮轮次状态措辞残留 8 处：ACCEPTANCE §4/§5/§6、CHECKLIST §10.1 注/§10.3/§11、REVIEWS 头部、PROGRESS Step 10 行仍写「待第二轮确认/第二轮复核中」，与同文件已记录第二轮完成矛盾 | 已统一为「第二轮 PASS-WITH-FIXES（G-Q1 已回写）→ 第三轮（H-Q1 已回写）→ 最终状态翻转」口径；DOC-7/ADD-2 置通过，CHECKLIST `accepted` 44/44/0/0，其余 `resolved` |

**修复后复测**: Python 70/70 OK；子集校验器 44 files 0 违规；F 盘 44 文件 2 skip 0 违规；gate/audit ok=true。

---

## 第四轮（2027-01-01）

**审查输入**: 最终状态翻转后的增量确认 bundle `.build/p007-review-bundle-round4.md`（sha256 `5594fd178934a04038c765c0125b66334dc47147183d2b79702b0300c9b88ca4`，301808 bytes）：H-Q1 修复后的八份文档（CHECKLIST `accepted` 44/44/0/0，其余 `resolved`）、全部实现/测试/schema/pyproject、evidence jsonl、3 个合成 fixture、OCR 源码/官方文档摘录、回写摘录、更新读数。

**结论**: **PASS-WITH-FIXES**（P1 = 0，P2 = 0，P3 = 2）

**逐项确认**: H-Q1 的 8 处轮次措辞全部修复，DOC-7/ADD-2 置通过，CHECKLIST `accepted` 44/44/0/0、其余 `resolved`、RESEARCH/DESIGN/IMPLEMENTATION `verified` 口径一致；R5-1~R5-9、G-Q1 保持关闭；Qwen 独立实跑 `Ran 70 tests OK`（3.023s/3.190s，exit=0）、digest 三枚/指纹五枚（JSON 三枚自算 + SARIF 两枚透传）/CHECKLIST 算术 44=44+0+0/子集 44 files/F 盘 44 文件 0 违规/边界 12 修改+3 新增均命中。

| 编号 | 级别 | 发现与证据                                                                                                                  | 处置                                                                                                      |
| ---- | ---- | --------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| I-Q1 | P3   | CHECKLIST §9 文档完整性表「REVIEWS.md / REVIEW-R5-QWEN.md \| 是 \| 待 RULE-5」为轮次旧措辞（§9 不计入 44 项，算术不受影响） | 已改为「是（RULE-5 复审完成）」                                                                           |
| I-Q2 | P3   | bundle 溯源哈希失配：round1~3 记录的 sha256/字节数为 LF 字符串值，磁盘文件实为 UTF-8+CRLF（round1 `ce02edbf…`/274956 等）   | 已按盘上实值回填 round1~3（及 round4）哈希/字节数并注明口径；`make-p007-bundle.py` 改为按写入字节计算哈希 |

**修复后复测**: Python 70/70 OK；子集校验器 44 files 0 违规；F 盘 44 文件 2 skip 0 违规。

---

## 第五轮（2027-01-01）

**审查输入**: 最终增量确认 bundle `.build/p007-review-bundle-round5.md`（sha256 `e73ea679dbc514aab6fca28ace934c0e4a760064ce9af8c67577dde76fc12c30`，301902 bytes）：I-Q1/I-Q2 修复后的八份文档（最终状态：RESEARCH/DESIGN/IMPLEMENTATION `verified`、CHECKLIST `accepted` 44/44/0/0、其余 `resolved`）、全部实现/测试/schema/pyproject、evidence jsonl、3 个合成 fixture、OCR 源码/官方文档摘录、回写摘录、更新读数。

**结论**: **PASS**（P1 = 0，P2 = 0，P3 = 0；新发现 J-Q = 0）

**逐项确认**：

- I-Q1 已修复：CHECKLIST §9 为「是（RULE-5 复审完成，见 REVIEW-R5-QWEN.md）」；全目录 grep「待 RULE-5/待第二轮/待第三轮/待第四轮」仅命中 H-Q1/I-Q1 发现条目中对旧措辞的历史引用。
- I-Q2 已修复：Qwen 用 `Get-FileHash` 实算磁盘 UTF-8+CRLF 字节，round1~4 哈希/字节数与文档回填逐枚一致（`ce02edbf…`/274956、`584e4c87…`/293984、`194c9dab…`/297018、`5594fd17…`/301808）；round5 实值 `e73ea679…`/301902 与本记录一致。
- 关闭确认：H-Q1 8 处、R5-1~R5-9、G-Q1 全部保持关闭；最终状态一致（`verified`/`accepted`/`resolved` 无矛盾）。
- 独立复算：测试数 70（9 文件逐项计数 70；基线 59=70−9−2）；证据行 3 行（ok=2/failed=1）；三 fixture digest 与证据行逐字节一致、SARIF `runId=ocr-98cf057eb6e84ea6`=digest[7:23]；JSON 三枚自算指纹 `f27b2f3b047c66ea`/`78f3f8c782e71eb2`/`73cad849d161d1e3` 与 SARIF 两枚透传全部命中；CHECKLIST §10.1 算术 44=44+0+0；子集校验器 `DC subset check passed: 44 files`（exit=0）；链接目标与版本引用一致；代码↔设计常量/状态表/level 映射/白名单/CLI/schema 抽核吻合。
- 非计数观察：DESIGN §4.5 返回示例 runId 与 ocrStatus 为示意占位（已顺带将示例 runId 改为成功行 `…4736` 以免误读）。

**最终结论**: 五轮复审（首轮 R5-1~R5-9 9 项 → 第二轮 G-Q1 → 第三轮 H-Q1 → 第四轮 I-Q1/I-Q2 → 第五轮 **PASS，P1=P2=P3=0，J-Q=0**）至此收敛关闭；累计 13 项 P3 全部回写，无 P1/P2 发现。实施者按建议回填本轮结论并完成最终状态：CHECKLIST `accepted`（44/44/0/0）、ACCEPTANCE/REVIEWS/REVIEW-R5/PROGRESS `resolved`。

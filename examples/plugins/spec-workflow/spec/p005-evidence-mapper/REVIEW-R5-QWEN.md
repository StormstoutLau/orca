---
id: p005-evidence-mapper-REVIEW-R5
type: discovery
version: 1.0
status: resolved
date: 2027-01-01
depends: 'p005-evidence-mapper-RESEARCH v1.0, p005-evidence-mapper-DESIGN v1.0, p005-evidence-mapper-IMPLEMENTATION v1.0'
upstream: null
---

# P-005 RULE-5 异基座复审报告（Qwen 3.8 Flash Next）

> **审查者**: Qwen 3.8 Flash Next（opencode CLI · `-m local/qwen3.8-flash-next`，Qwen 家族；非实施者 DeepSeek-V4.1-Flash）
> **审查输入**: 首轮 bundle `.build/p005-review-bundle.md`（sha256 `7fc3fbf8fc4c48a17e906f126c1f29a5603f19625a8c27f79aae5f3884504d11`，122231 bytes）：P-005 RESEARCH/DESIGN/IMPLEMENTATION、`rpc_evidence.py`、`evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、`evidence-record.schema.json`、4 个测试文件、`evidence/agent-tool.jsonl`（7 行）、验证读数。
> **权限**: 只读审查，不修改文件；发现由实施者回写。
> **原始输出**: `.build/p005-review-qwen-raw.txt`（本地临时文件，gitignore）

---

## 第一轮（2027-01-01）

**结论**: **PASS-WITH-FIXES**（P1 = 0，P2 = 1，P3 = 6）

**通过项摘要**：

- 测试计数（47+11 基线 → +10 → 57；后补测 → 59）、签名（DESIGN §4.1~§4.5 ↔ 实现）、evidence 7 行与样本表/读数逐条一致。
- 不变式 I-1/I-2（锁内判重+只追加+并发 10 线程 1 行）、I-3（既有 6 项证据测试回归）、I-4（unknown/errors/ok=false）、I-6/I-7（utf-8-sig/pathlib/无平台分支/stdlib）核对通过。
- 测试覆盖目标形态与反例，无恒真断言；缺口见下。

| 编号 | 级别 | 发现                                                                                                              | 处置                                                                                                                                                                                                                                                              |
| ---- | ---- | ----------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F-Q1 | P2   | IMPLEMENTATION §6 错误表「测试」列三处过度声明：超 512KB、`station` 空白、`append_unique` 写/读失败分支无对应测试 | 已补测超 512KB（`test_invalid_runs_raise` 增 `exceeds` 断言）、`station="  "`（`test_import_rpc_evidence_tool`）、`append_unique` 64KB 超限（`test_append_unique_hard_limit_raises`）；写/读失败分支在 §6 如实标注「未单独单测（权限注入跨平台不稳定），读码 E3」 |
| F-Q2 | P3   | DESIGN §6.3 去重键写「kind==cluster.task 且 runId 相同」，实现按任意行 `runId` 判重（更严）                       | 已改 DESIGN §6.3 与 §8 I-2 为「按任意行 `runId` 匹配（当前仅 `cluster.task` 携带该字段）」                                                                                                                                                                        |
| F-Q3 | P3   | DESIGN §6.2 summary 写成无条件拼接，实现中 `exit/accept/run_s` 缺失时省略                                         | 已补 DESIGN §6.2「缺失或类型不符时省略对应段，`model/station` 恒在」                                                                                                                                                                                              |
| F-Q4 | P3   | `_artifact_files` 拒绝 `.` 开头文件名未记载                                                                       | 已补 DESIGN §6.2「纯文件名（不含 `/`、`\`、不以 `.` 开头）」                                                                                                                                                                                                      |
| F-Q5 | P3   | `MAX_STATION=32` 截断与 `spec_record_evidence` 接受 `cluster.task` 无测试                                         | 已补 `test_station_precedence` 截断断言与 `test_record_evidence_accepts_cluster_task_kind`                                                                                                                                                                        |
| F-Q6 | P3   | 文档头状态/RULE-5 已回写声明超前，CHECKLIST/ACCEPTANCE 未落盘                                                     | 已补齐四文档 + REVIEWS/ACCEPTANCE/PROGRESS；第二轮复核确认                                                                                                                                                                                                        |
| F-Q7 | P3   | bundle 未附外部断言佐证（pyproject/样本/git diff 等）                                                             | 信息性登记；第二轮 bundle 补 `pyproject.toml`、样本字段摘要、`git diff --stat`                                                                                                                                                                                    |

**修复后复测**: Python `Ran 59 tests in 3.142s OK`；Node `tests 11 / pass 11 / fail 0`。

---

## 第二轮（2027-01-01）

**审查输入**: 第二轮 bundle `.build/p005-review-bundle-round2.md`（sha256 `a5f116e2e72275d1aac00e742202565bacc2fd8d90ab6aae98304deb53e84569`，187691 bytes）：八份 P-005 文档、全部实现/测试/schema/pyproject、evidence jsonl、样本字段摘要、`git status --short`/`git diff --stat`、验证读数。

**结论**: **PASS-WITH-FIXES**（P1 = 0，P2 = 0，P3 = 4）

**首轮复核**: F-Q1~F-Q7 全部确认已修复（逐条核对测试/文档/bundle 附件）。

**通过项**: 测试计数（7/9/8/1、47→57→59）、真机导入 7 行（station A=3/unknown=4、ok=5/failed=2、247ms/210ms、digest 逐条匹配）、子集 34 files、F 盘 34 文件 2 skip 0 违规、gate/audit、`git status/diff --stat` 边界、CHECKLIST §10.1 算术（42/44/2）、REVIEWS/PROGRESS 计数均经独立复算一致；首轮补测未引入新问题。

| 编号 | 级别 | 发现                                                                                                                 | 处置                                                                                                                                                  |
| ---- | ---- | -------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| G-Q1 | P3   | CHECKLIST §8.2 缺 F-A2 行，三文档 Phase 1 发现集合不一致（CHECKLIST 8 条 vs ACCEPTANCE 9 条）                        | 已补 CHECKLIST §8.2 F-A2 行（写失败/判重读失败未单独单测，如实标注 E3）                                                                               |
| G-Q2 | P3   | ACCEPTANCE §1 取证矩阵缺 DOC-1~DOC-4（对读类）与 API-2（真机 CLI 行未列），ADD-4「双向列出」略过度声明               | 已补「文档对读（E3）→ DOC-1~DOC-4」行，真机 CLI 行覆盖项补 API-2                                                                                      |
| G-Q3 | P3   | IMPLEMENTATION §2.3 注释 `+2/+1` 与 §7 I-3「57/57」为初版过期数字                                                    | 已改 §2.3 为 `+3/+2`、§7 I-3 为 59/59（初版 57 → 补测 59）、§10 Step 2 标注「初版 57/57（补测后 59/59）」                                             |
| G-Q4 | P3   | 设计独有约束仍无断言：`_artifact_files` 拒绝 `/`、`\`、`.` 开头；`runId` 缺 `task_id` 回退目录名；summary 条件段省略 | 已在 `test_map_run_maps_fields_and_artifacts` 补 dotfile/分隔符拒绝与 runId 回退断言，在 `test_status_mapping` 补 summary 条件段断言（测试数保持 59） |

**修复后复测**: Python `Ran 59 tests in 2.773s OK`；Node `tests 11 / pass 11 / fail 0`。

---

## 第三轮（2027-01-01）

**审查输入**: 第三轮增量确认 bundle `.build/p005-review-bundle-round3.md`（sha256 `bbdb9faeb858cddbb5b3847423da33b9ba9f04e6198b583018ecf3c786303b3c`，194070 bytes）：G-Q1~G-Q4 修复后的八份文档、全部实现/测试/schema/pyproject、evidence jsonl、样本摘要、`git status/diff --stat`、读数。

**结论**: **PASS**（P1 = 0，P2 = 0，P3 = 0；新发现 H-Q = 0）

**逐项确认**：

- G-Q1 已修复：CHECKLIST §8.2 含 F-A1/F-A2/F-Q1~F-Q7 共 9 条，与 REVIEWS Step 10、ACCEPTANCE §3 的 Phase 1 集合一致。
- G-Q2 已修复：ACCEPTANCE §1 补「文档对读（E3）→ DOC-1~DOC-4」行，真机 CLI 行覆盖项含 API-2；全矩阵对 44 项扫读均有覆盖（ADD-1~3 为审计过程项，不入取证断言面不构成矛盾）。
- G-Q3 已修复：IMPLEMENTATION §2.3 为 +3/+2、§7 I-3 为 59/59（初版 57→补测 59）、§10 Step 2 标注初版/补测；全文 57 仅作历史读数，当前状态统一 59，算术 47+7+3+2=59 自洽。
- G-Q4 已修复且非恒真：`test_map_run_maps_fields_and_artifacts` 的 subjects 含 `sub/x.txt`、`sub\y.txt`、`.hidden` 且 `sub/x.txt` 与 `.hidden` 实际落盘，`files` 精确列表断言可伪；`runId` 回退断言命中 `task_id=""` 分支；`test_status_mapping` 的 `accept=None` / `exit_code=None, run_s=None` 断言 `NotIn("accept=")`/`NotIn("exit=")`/`NotIn("run_s=")`；测试数仍为 59。
- 新引入错误核查：42/44/2 算术、7 行 evidence（station A=3/unknown=4、ok=5/failed=2、digest 逐条匹配）、补测 2 项口径均独立复算一致；无恒真断言。
- 信息性观察：最终状态翻转时需把「第二轮复核进行中」等轮次措辞一并更新为第三轮/最终状态（实施者已在翻转时完成）。

**最终结论**: 三轮复审 **PASS（P1=P2=P3=0）**；F-Q1~F-Q7、G-Q1~G-Q4 全部关闭，无遗留发现。实施者按建议完成最终状态翻转：CHECKLIST `accepted`（44/44/0/0）、ACCEPTANCE/REVIEWS/REVIEW-R5/PROGRESS `resolved`。

---
id: p005-evidence-mapper-REVIEWS
type: discovery
version: 1.0
status: resolved
date: 2027-01-01
depends: 'p005-evidence-mapper-RESEARCH v1.0, p005-evidence-mapper-DESIGN v1.0, p005-evidence-mapper-IMPLEMENTATION v1.0'
upstream: null
---

# P-005 评审记录（Step 2 / 4 / 6 / 8 / 10）

> **审查者**: DeepSeek-V4.1-Flash 同一会话（单 Agent 自查，RULE-4 声明）
> **RULE-5 异质性**: 已由 Qwen 3.8 Flash Next（opencode CLI · `local/qwen3.8-flash-next`，Qwen 家族）完成三轮独立复审：首轮 **PASS-WITH-FIXES**（P1=0 / P2=1 / P3=6，F-Q1~F-Q7）→ 第二轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=4，G-Q1~G-Q4）→ 第三轮 **PASS（P1=P2=P3=0，H-Q=0）**；全部发现已回写，见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。
> **权限**: 只记录发现与处置；正文回写由实现者执行。

---

## Step 2 Review（RESEARCH.md v1.0，2027-01-01）

**方法**：完稿后独立复读全文 + 对照 `evidence.py`/`spec_service.py`/`tools.py`/`__main__.py` 与 7 份 `.agent-run.json` 样本回读 + 子集校验器初跑。

**机械读数**：子集校验器对 P-005 三文档初跑仅 4 条 P2（指向尚未落盘的 REVIEWS/CHECKLIST/ACCEPTANCE），RESEARCH/DESIGN 自身 0 违规（E1）。

| 编号   | 级别 | 发现                                                                                        | 处置                                                                                         |
| ------ | ---- | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| F-R2-1 | P3   | `.agent-run.json` 顶层无 `station`，仅 3/7 样本有 `loaded_snapshot.station`，需明确缺失策略 | 已在 RESEARCH §3.2/§4.1/§6.2 明确四档优先级与 `unknown` 诚实降级，DESIGN §6.2 固化           |
| F-R2-2 | P3   | 样本文件为 PowerShell UTF-8 BOM，若按普通 utf-8 读取会失败                                  | 已在 RESEARCH §3.2 记录 BOM 事实，DESIGN §10.1 约束 `utf-8-sig`，测试夹具用 `utf-8-sig` 写出 |

**结论**：P1=0 / P2=0 / P3=2（均已在设计/实施处置）；**Step 2 通过（自查，RULE-4 已声明）**。

---

## Step 4 Review（DESIGN.md v1.0，2027-01-01）

**方法**：DESIGN 完稿后独立复读 + 对照 RESEARCH 发现、ADR-0010 三问、模块/接口/不变式逐项核对。

**机械读数**：子集校验器对 DESIGN.md 仅 1 条 P2（`./REVIEWS.md` 未落盘），其余 0 违规（E1）。

| 编号   | 级别 | 发现                                                                    | 处置                                                                    |
| ------ | ---- | ----------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| F-D1-1 | P3   | 方案 D（读取时动态扫描 agent-out）需显式否决理由，避免被误读为可行      | DESIGN §5.4 已列否决理由（破坏只读/单一真值/去重）                      |
| F-D1-2 | P3   | `append_unique` 的 `key/value` 通用签名需明确重复时返回既有 `id/record` | DESIGN §4.2 已写明返回 `{ok,id,path,record,duplicate}`；测试断言既有 id |

**结论**：P1=0 / P2=0 / P3=2（均在实施期落实）；**Step 4 通过（自查，RULE-4 已声明；RULE-5 见文首）**。

---

## Step 6 Review（IMPLEMENTATION.md v1.0，2027-01-01）

**方法**：IMPLEMENTATION 完稿后独立复读 + 对照 DESIGN §4 签名与代码逐项核对 + 测试读数复核。

**机械读数**：子集校验器对 IMPLEMENTATION.md 仅 3 条 P2（`./CHECKLIST.md`、`./ACCEPTANCE.md`、`./REVIEWS.md` 未落盘），其余 0 违规（E1）。

| 编号   | 级别 | 发现                                                                       | 处置                                                                                              |
| ------ | ---- | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| F-I1-1 | P3   | `evidence.py` 重构需保证既有 `append` 返回结构不新增键（避免改变既有契约） | `append` 仍返回 `{ok,id,path,record}`；`duplicate` 仅 `append_unique` 返回（IMPLEMENTATION §3.2） |
| F-I1-2 | P3   | `test_mcp_protocol.py` 工具列表断言需从 6 项改 7 项并实际调用新工具        | 已更新断言并调用 `spec_import_rpc_evidence`（`imported=1`）                                       |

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

- Python unittest：`Ran 59 tests in 2.773s OK`（首轮补测后 3.142s；含 Qwen 首轮补测 2 项）。
- Node `node --test`：`tests 11 / pass 11 / fail 0`。
- 子集文档契约：0 违规；F 盘 `dc_validator --check-all`：0 违规（见 ACCEPTANCE §1）。
- 真机导入：7 样本 → `imported=7`（247ms）；重跑 `skipped=7`（210ms）；`evidence/agent-tool.jsonl` 7 行 `cluster.task`。
- 统计：44 项 = 44 通过 + 0 失败 + 0 待办（RULE-5 三轮复审最终 PASS）。

| 编号 | 级别 | 发现                                                                          | 处置                                                                                                 |
| ---- | ---- | ----------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| F-A1 | P3   | 跨平台 Linux/macOS 无当前提交 E1（fork workflow 已禁用）                      | 按 P-004 同口径降级 E3 读码（pathlib/utf-8-sig/无平台分支），Windows 实测 E1；ACCEPTANCE §1 如实标注 |
| F-A2 | P3   | 写失败/判重读失败（`EVIDENCE_WRITE_FAILED`/`EVIDENCE_READ_FAILED`）未单独单测 | 已在 IMPLEMENTATION §6 如实标注「未单独单测（权限注入跨平台不稳定），读码 E3」                       |
| F-Q1 | P2   | IMPLEMENTATION §6 测试列三处过度声明                                          | 已补测超 512KB、`station="  "`、`append_unique` 64KB 超限；写/读失败改标 E3                          |
| F-Q2 | P3   | DESIGN §6.3 去重键措辞与实现不一致                                            | 已改 DESIGN §6.3/§8 I-2 为按任意行 `runId` 判重                                                      |
| F-Q3 | P3   | DESIGN §6.2 summary 未注明条件段                                              | 已补「`exit/accept/run_s` 缺失时省略对应段」                                                         |
| F-Q4 | P3   | `_artifact_files` 拒绝 `.` 开头文件名未入设计                                 | 已补 DESIGN §6.2 规则                                                                                |
| F-Q5 | P3   | `MAX_STATION=32` 与 `spec_record_evidence(cluster.task)` 无测试               | 已补截断断言与 `test_record_evidence_accepts_cluster_task_kind`                                      |
| F-Q6 | P3   | 头部状态超前、交叉引用文档未落盘                                              | 已补齐四文档 + REVIEWS/ACCEPTANCE/PROGRESS，第二轮/第三轮复核确认                                    |
| F-Q7 | P3   | bundle 未附外部断言佐证                                                       | 信息性登记；第二轮 bundle 补 pyproject/样本摘要/git diff                                             |
| G-Q1 | P3   | CHECKLIST §8.2 缺 F-A2 行（发现集合不一致）                                   | 已补 F-A2 行                                                                                         |
| G-Q2 | P3   | ACCEPTANCE 取证矩阵缺 DOC-1~4 / API-2                                         | 已补文档对读行与 API-2 覆盖项                                                                        |
| G-Q3 | P3   | IMPLEMENTATION §2.3/§7 初版过期数字（+2/+1、57/57）                           | 已改 +3/+2、59/59（初版 57→补测 59）                                                                 |
| G-Q4 | P3   | 3 组设计独有约束无断言（dotfile/分隔符、runId 回退、summary 条件段）          | 已补断言（测试数保持 59）                                                                            |

**结论**：无 P1/P2 遗留；RULE-5 第三轮增量确认 **PASS（P1=P2=P3=0）**，**通过（44/44，0 待办）**。

---

## RULE-5 异基座复审回写（Qwen 3.8 Flash Next，2027-01-01）

- 审查输入：P-005 RESEARCH/DESIGN/IMPLEMENTATION + 全部实现/测试/schema/evidence + 验证读数 bundle（sha256 `7fc3fbf8…`）。
- 首轮结论：**PASS-WITH-FIXES**（P1=0；P2=1：F-Q1 错误表三处过度声明；P3=6：F-Q2 去重措辞、F-Q3 summary 条件段、F-Q4 dotfile 规则、F-Q5 两处无测试、F-Q6 状态超前/引用未落盘、F-Q7 外部断言信息性）。
- 回写：F-Q1 补 3 处测试/改实（超 512KB、空 station、`append_unique` 超限），写/读失败标注 E3；F-Q2~F-Q5 回写 DESIGN/测试（全量 57→59 绿）；F-Q6 补齐文档后由第二轮复核；F-Q7 在第二轮 bundle 补 pyproject、样本摘要、`git diff --stat`。
- 复测：Python 59/59（3.142s）、Node 11/11。
- 第二轮复核（Qwen，bundle sha256 `a5f116e2…`）：F-Q1~F-Q7 全部确认修复；新发现 G-Q1~G-Q4（P3×4：CHECKLIST 补 F-A2、ACCEPTANCE 矩阵补 DOC-1~4/API-2、IMPLEMENTATION 清初版数字、补 3 组设计约束断言）→ 全部回写并复测 Python 59/59（2.773s）、Node 11/11。
- 第三轮增量确认（Qwen，bundle sha256 `bbdb9fae…`）：G-Q1~G-Q4 全部确认修复，无新发现（H-Q=0）；**最终 PASS（P1=P2=P3=0）**；按提示完成最终状态翻转（CHECKLIST `accepted`、其余 `resolved`，44/44/0/0）。

---
id: p007-ocr-evidence-mapper-ACCEPTANCE
type: discovery
version: 1.0
status: resolved
date: 2027-01-01
depends: 'p007-ocr-evidence-mapper-CHECKLIST v1.0, p007-ocr-evidence-mapper-IMPLEMENTATION v1.0, p007-ocr-evidence-mapper-DESIGN v1.0'
upstream: null
---

# P-007 Step 10 审查验收报告（ADD 四阶段 + 取证矩阵）

> **执行日**: 2027-01-01（v1.0：五轮 RULE-5 复审最终 PASS（P1=P2=P3=0，J-Q=0）并完成最终状态翻转）
> **验收结论**: **通过**（44/44 通过、0 失败、0 待办）
> **本文件角色**: Step 10 审计报告——ADD 四阶段、Iron Law、取证矩阵（RULE-6）
> **审查者声明**: 实施者 DeepSeek-V4.1-Flash 自查（RULE-4 已声明）；RULE-5 异基座复审由 Qwen 3.8 Flash Next（opencode CLI · `local/qwen3.8-flash-next`，Qwen 家族）执行，报告见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。

---

## 1. 取证矩阵（RULE-6）

| 取证手段（等级）                                         | 覆盖项                                                     | 结果                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| -------------------------------------------------------- | ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Python `unittest`（E1）                                  | FUNC-1~6、API-1/3/4/5、INV-1~4、ERR-1~6、COMPAT-3/4、ADD-5 | `Ran 70 tests in 3.551s OK`（首轮 3.481s；RULE-5 R5-3 补断言后 3.551s；Qwen 各轮独立复跑 3.619s/3.139s/4.585s/3.190s/3.023s 均 OK；基线 59 → 70，+11；`test_ocr_evidence.py` 9、`test_tools.py` 10、`test_mcp_protocol.py` 1）                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| Node `node --test`（E1）                                 | 既有插件 worker 回归（COMPAT-3）                           | `tests 11 / pass 11 / fail 0`（2233ms）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| 真机 CLI 导入（E1，合成 fixture）                        | FUNC-7、API-2、PERF-1/2、INV-1/4、COMPAT-2（Windows）      | run1：`imported=3, skipped=0, failed=0, evidenceCount=3`（244ms）；run2：`imported=0, skipped=3, failed=0, evidenceCount=3`（230ms）；[`evidence/agent-tool.jsonl`](./evidence/agent-tool.jsonl) 3 行（ok=2/failed=1；`ev-eb8f0a0257ac` partial→failed + budgetExceeded + warnings=1、`ev-02ea750c5e49` SARIF ok、`ev-ade6e691ce7e` JSON ok；行大小约 1KB）；**fixture 为合成（基于 OCR 源码结构体与官方 cli-reference 示例），非真实 OCR 产物（E5）**；**step=5 时点说明（R5-6）**：3 行 `step=5` 系 DESIGN/IMPLEMENTATION 落盘后、CHECKLIST 落盘前导入所得；`parse_step` 优先读 CHECKLIST（现声明 Step 7-8），今日重放同命令新记录将记 `step=7`（既有 3 行幂等不变） |
| 真机 CLI 导入（E1，真实产物，2027-01-02 后续）           | FUNC-7、API-2、INV-1/4、E5/U-1                             | OCR v1.15.7 经 A 站 halogen Qwen（`127.0.0.1:18083`）对 `fe1312f4` 真实运行 `ocr review --commit HEAD --format json`：`status=complete`、5 findings、6/6 文件完成、10m7s、1,032,916 tokens（input 1,002,852/output 30,064/cache read 871,126）、46 工具调用；run1：`imported=1, skipped=0, failed=0, evidenceCount=4`（`ev-90d109115c3e`, step=7, `runId=ocr-dc918bb79b4d5825`, `status=ok`, `ocrStatus=complete`, findingCount=5, 2,826 bytes）；run2：`imported=0, skipped=1, evidenceCount=4`（幂等）；真实产物在 `.build/p007-real-ocr/result-qwen2.json`（本地 `.git/info/exclude` 排除）                                                                         |
| 真机 CLI 导入（E1，真实 SARIF，2027-01-02 后续）         | FUNC-7、API-2、E5/U-1                                      | 2 次真实 SARIF 运行（`e3f389ab` 空 results 1 文件 112s；`fe1312f4` 2 findings）：导入第 5 行 `ev-b75da6b55330`（`ocr-720daefdaaf1253b`, findingCount 0, 551 bytes）与第 6 行 `ev-f0ecc59f7fe8`（`ocr-f64a5e0675828029`, findingCount 2, files 1, 1,524 bytes）；`evidenceCount=6`；详见 §7.3                                                                                                                                                                                                                                                                                                                                                                           |
| 低危修复（E1，2027-01-02 后续）                          | FUNC-7、ERR-3、INV-1                                       | 4 个 low 全部修复并补断言：`iterdir` OSError→`OCR_RUN_INVALID`；SARIF 外部指纹 `_clean` 脱敏；`level` 缺省→`warning`（medium）；`region.startLine` 缺省→1；`test_ocr_evidence.py` 9、全量 70/70（3.249s）；详见 §7.4                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| 真机 CLI 导入（E1，真实 SARIF partial，2027-01-02 后续） | FUNC-7、API-2、E5/U-1                                      | `--max-tokens-budget 600000` 触发 `terminal_state=partial`（6 selected/4 completed/2 failed budget）；SARIF `executionSuccessful=true` + 3 条 notifications；mapper `status=ok`/`ocrStatus=success`/`findingCount=3`/`warnings=3`；导入第 7 行 `ev-3ea8857d28b9`（2,367 bytes），`evidenceCount=7`；详见 §7.5                                                                                                                                                                                                                                                                                                                                                          |
| 文档对读（E3）                                           | DOC-1~DOC-4（RESEARCH↔DESIGN↔IMPLEMENTATION↔CHECKLIST）    | 三对对读 + 术语表见 [REVIEWS.md](./REVIEWS.md) Step 8 与 CHECKLIST §1.1~§1.4；无文档间矛盾                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| 子集文档契约校验（E1）                                   | DOC-5、DOC-6、M4 §10.1                                     | `DC subset check passed: 44 files`（含本文件与 `ENGINEERING_STANDARDS.md`）；0 违规                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| F 盘 `dc_validator --check-all`（E1）                    | DOC-5、DOC-6                                               | `DC 契约校验通过：44 文件，2 结果(skip 无 front-matter：DEVLOG/poc README)，0 违规`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| `spec_gate` / `spec_audit`（E1）                         | Step 10 门禁链                                             | `dc-validator` ok=true exit=0（4 文件 0 违规，首轮 267ms / R5 回写后 264ms）；`audit all` ok=true exit=0（首轮 274ms / 回写后 258ms）（记录落 `F:\Spec_Workflow\tools\spec_runner\sessions/p007-ocr-evidence-mapper-*`）                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `git diff --stat`（E1）                                  | INV-5 边界                                                 | 变更仅 `examples/plugins/spec-workflow/**`（提交前复核；无 `src/`、无 `D:\open-code-review-main` 改动）                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| 读码/读文件（E3）                                        | API-6、INV-6/7、COMPAT-1/2、F-A2 写/读失败分支             | schema 新字段可选 + `additionalProperties:false`；`ocr_evidence.py` 仅 stdlib + 包内模块；`pathlib` + `utf-8-sig` 无平台分支；`append_unique` 的 `EVIDENCE_WRITE_FAILED`/`EVIDENCE_READ_FAILED` 包装分支未单独单测（权限注入跨平台不稳定）                                                                                                                                                                                                                                                                                                                                                                                                                             |
| RULE-5 异基座复审（E1/E3）                               | DOC-7、ADD-2                                               | Qwen 3.8 Flash Next：首轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=9，R5-1~R5-9 全部回写）→ 第二轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=1，G-Q1 已回写）→ 第三轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=1，H-Q1 轮次措辞已统一并翻转最终状态）→ 第四轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=2，I-Q1/I-Q2 已回写）→ 第五轮 **PASS（P1=P2=P3=0，J-Q=0）**；见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)                                                                                                                                                                                                                                                                     |
| CI matrix（E3 降级）                                     | COMPAT-1/2                                                 | fork `spec-workflow-plugin` workflow 自 2026-12-31 为 `disabled_manually`，当前提交无 CI E1；Linux/macOS 按 P-004 同口径降级 E3 读码，Windows 本机 E1 实测                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |

> 三校验器说明：`dc_validator` 通过后回填；`repo-stats` 未在本批门禁链调用（外部批次非对账作用域）；`m7_stats` 不适用（本仓无 M7 账本）。
> F 盘全量复核命令（可重放）：`& 'C:\ProgramData\Anaconda3\python.exe' F:\Spec_Workflow\scripts\dc_validator.py --check-all (Get-ChildItem D:\orca-main\examples\plugins\spec-workflow\spec -Recurse -Filter *.md | ForEach-Object FullName) D:\orca-main\examples\plugins\spec-workflow\ENGINEERING_STANDARDS.md`。

---

## 2. ADD Phase 0：Spec 质量门

| 维度       | 得分（0-1） | 依据                                                           |
| ---------- | ----------- | -------------------------------------------------------------- |
| 可测试约束 | 0.9         | I-1~I-7 均有单测/实跑/读码对应                                 |
| 模块映射   | 0.9         | DESIGN §3.2 ↔ IMPLEMENTATION §3 一一对应                       |
| 接口契约   | 0.9         | MCP/CLI/service/`append_unique` 签名与 DESIGN §4 一致          |
| 修正项     | 0.8         | 自查 F-R2/F-D1/F-I1/F-A1~F-A3 + RULE-5 首轮 R5-1~R5-9 全部处置 |
| 跨模块契约 | 0.9         | 记录字段与 schema、`EVIDENCE_KINDS`、`ALLOWED` 同步            |
| **总分**   | **4.4 / 5** | **档位 B**（阈值 A≥4.5 / B≥3.5）                               |

---

## 3. ADD Phase 1：审计发现

| 编号 | 严重性 | 发现                                                                                                                       | 证据               | 处置                                                                                                                                      |
| ---- | ------ | -------------------------------------------------------------------------------------------------------------------------- | ------------------ | ----------------------------------------------------------------------------------------------------------------------------------------- |
| F-A1 | P3     | 跨平台 Linux/macOS 无当前提交 E1（fork workflow 已禁用）                                                                   | CHECKLIST COMPAT-2 | 按 P-004 同口径降级 E3 读码（stdlib/pathlib/utf-8-sig/无平台分支）；Windows 本机 E1 实测；如实标注                                        |
| F-A2 | P3     | 写失败/判重读失败（`EVIDENCE_WRITE_FAILED`/`EVIDENCE_READ_FAILED`）未单独单测                                              | IMPLEMENTATION §6  | 如实标注「未单独单测（权限注入跨平台不稳定），读码 E3」；与 P-005 共用同一路径                                                            |
| F-A3 | P3     | 真实 OCR 产物未取证（E5），合成 fixture 不能替代真实样本验收                                                               | RESEARCH §3.2.3    | 显式标注「合成 fixture」；真实产物复核留 P-006 U-1；`disposition=unrecorded` 不伪造；2027-01-02 已取得真实 JSON 与 SARIF 产物并导入（§7） |
| R5-1 | P3     | SARIF `critical`→`error`→`high` 严重度有损未登记                                                                           | Qwen 首轮 R5-1     | DESIGN §6.4/ RESEARCH §4.3 补登记「SARIF 无法区分 critical/high，记 high；敏感场景优先 JSON」                                             |
| R5-2 | P3     | SARIF `skipped` 亦映射为 `success`/ok 未登记                                                                               | Qwen 首轮 R5-2     | DESIGN §6.4/ RESEARCH §4.3 补登记 skipped 亦 `executionSuccessful=true` → `ok`                                                            |
| R5-3 | P3     | Iron Law 勾选过度：`MAX_WARNINGS=10`/`MAX_FILES=50`/后缀大小写无测试                                                       | Qwen 首轮 R5-3     | 在既有 3 个测试补断言（11 warnings→10、55 findings→50 files、`upper.JSON`）；全量 70/70（3.551s）                                         |
| R5-4 | P3     | IMPLEMENTATION §2.1/§5.1「既有 CI ✅」与禁用事实矛盾                                                                       | Qwen 首轮 R5-4     | 改为「CI matrix 存在但已禁用（E3）；Windows 本机 E1」                                                                                     |
| R5-5 | P3     | REVIEWS Step 2/4 方法行提到 Step 9 才创建的 `ocr_evidence.py`（时间倒挂）                                                  | Qwen 首轮 R5-5     | REVIEWS 头部补复盘说明；Step 2/4 方法改为当时可及对照物 + 「实现后 Step 9 复核补记」                                                      |
| R5-6 | P3     | step=5 读数依赖导入时点文档状态，重放将为 step=7                                                                           | Qwen 首轮 R5-6     | ACCEPTANCE §1 注明 step=5 为 CHECKLIST 落盘前读数，重放新记录记 step=7（既有 3 行不变）                                                   |
| R5-7 | P3     | FUNC-7 称 3 行都带 `usage`，SARIF 行实际无 `usage`                                                                         | Qwen 首轮 R5-7     | FUNC-7 改为「JSON 行另带 usage/budgetExceeded；SARIF 行无 usage，符合 DESIGN §6.2」                                                       |
| R5-8 | P3     | fixture「gitignore」仅 `.git/info/exclude` 本地排除                                                                        | Qwen 首轮 R5-8     | RESEARCH §2.1/PROGRESS 改口「经本地 `.git/info/exclude` 排除」（不改仓库 `.gitignore`，遵守插件边界）                                     |
| R5-9 | P3     | 来源清单含未使用 `acp/internal/contract/result.go`；基线括注仅 25/59                                                       | Qwen 首轮 R5-9     | 删除未用来源锚点；基线括注列全 8 个测试文件（7+9+8+1+11+13+5+5=59）；`cli-reference` 行号改 L256-L338                                     |
| G-Q1 | P3     | R5-8 口径残留：IMPLEMENTATION §10 Step 3 仍写「合成，gitignore」                                                           | Qwen 第二轮 G-Q1   | 改为「合成，经本地 `.git/info/exclude` 排除」；全仓 grep 无其他 P-007 残留                                                                |
| H-Q1 | P3     | 第二轮→第三轮轮次状态措辞残留 8 处（ACCEPTANCE §4/§5/§6、CHECKLIST §10.1 注/§10.3/§11、REVIEWS 头部、PROGRESS Step 10 行） | Qwen 第三轮 H-Q1   | 统一为「第二轮 PASS-WITH-FIXES（G-Q1 已回写）→ 第三轮（H-Q1 已回写）→ 最终状态翻转」；DOC-7/ADD-2 置通过，44/44/0/0                       |
| I-Q1 | P3     | CHECKLIST §9 文档完整性表残留「待 RULE-5」（§9 不计入 44 项）                                                              | Qwen 第四轮 I-Q1   | 改为「是（RULE-5 复审完成）」                                                                                                             |
| I-Q2 | P3     | round1~3 bundle 哈希/字节数为 LF 字符串值，与磁盘 UTF-8+CRLF 实值不符                                                      | Qwen 第四轮 I-Q2   | 按盘上实值回填 round1~4 哈希/字节数并注明口径；bundle 脚本改为按写入字节计算哈希                                                          |

> RULE-5 五轮复审最终 **PASS（P1=P2=P3=0，J-Q=0）**：四轮发现 R5-1~R5-9、G-Q1、H-Q1、I-Q1/I-Q2（共 13 项 P3）全部回写；见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。

---

## 4. ADD Phase 2/3：修复与 Iron Law

- Phase 2：自查发现 F-A1~F-A3 已如实标注；RULE-5 五轮复审 R5-1~R5-9、G-Q1、H-Q1、I-Q1/I-Q2 已全部回写（R5-3 补断言后复测 Python 70/70、Node 11/11；其余文档/口径/轮次措辞/哈希修正）；最终状态翻转（CHECKLIST `accepted` 44/44/0/0，ACCEPTANCE/REVIEWS/REVIEW-R5/PROGRESS `resolved`）；第五轮 **PASS（P1=P2=P3=0）**。
- Iron Law 四类盲区：
  - [x] 断言恒真式：测试断言具体字段值/错误码/行数/摘要子串，无恒真断言
  - [x] 单文件检查盲区：`ocr_evidence.py` 9 测试 + `evidence.py` 9 回归 + `tools.py` 10 测试 + 协议 1 测试
  - [x] 设计独有约束有测试或取证：`MAX_FINDINGS`/`MAX_WARNINGS=10`/`MAX_FILES=50` 截断、后缀大小写不敏感（R5-3 补断言）、脱敏、runId 回退、SARIF 指纹/level、unknown/unrecorded、非法 SARIF 版本/runs 均已断言；写/读失败 E3 读码
  - [x] 修正阻断项有测试：自查项与 R5-1~R5-9、G-Q1、H-Q1、I-Q1/I-Q2 已回写设计/实施/文档并落地测试
- TDD 红→绿：3 模块红（模块/函数/工具缺失，协议列表不匹配）→ 全量 70/70 OK；RULE-5 R5-3 补断言后 70/70（3.551s）；Node 11/11。

---

## 5. 验收决定

**通过**（44/44 通过、0 失败、0 待办）。RULE-5 异基座复审由 Qwen 3.8 Flash Next 五轮完成并最终 **PASS（P1=P2=P3=0，J-Q=0）**：首轮 9 P3 → 第二轮 1 P3 → 第三轮 1 P3 → 第四轮 2 P3（共 13 项全部回写并复测 70/70）→ 第五轮确认关闭；CHECKLIST 置 `accepted`，ACCEPTANCE/REVIEWS/REVIEW-R5/PROGRESS 置 `resolved`。

---

## 6. 签字

| 角色                    | 签字                                                                                                 | 日期       |
| ----------------------- | ---------------------------------------------------------------------------------------------------- | ---------- |
| 实施者（自评+修复）     | DeepSeek-V4.1-Flash 会话                                                                             | 2027-01-01 |
| 审查者（RULE-4 自查）   | DeepSeek-V4.1-Flash 会话                                                                             | 2027-01-01 |
| 审查者（RULE-5 异基座） | Qwen 3.8 Flash Next（opencode CLI · local/qwen3.8-flash-next；五轮复审最终 PASS，P1=P2=P3=0，J-Q=0） | 2027-01-01 |

---

## 7. 后续变更（2027-01-02）：真实产物导入（JSON/SARIF）+ SARIF 两处修复

### 7.1 真实 OCR 产物取证（关闭 E5 / P-006 U-1）

- 运行：`OCR_NO_UPDATE=1 ocr review --commit HEAD --format json --audience agent --concurrency 4 --timeout 30`，目标 `fe1312f4`；OCR 配置直连 A 站 halogen Qwen（`http://127.0.0.1:18083/v1`，`protocol=openai`，`model=qwen3.8-flash-next` → 网关解析 `halogen-qwen3.8-flash-next`，`timeout_sec=900`；未经过 cc-switch claude 代理 / StrixFold `dsv41`）。
- 读数：`status=complete`、`Review complete: 5 finding(s) across 6 selected item(s)`、6/6 文件 completed、`failed=0`、17 excluded、无重试、`10m7s`、`1,032,916` tokens（input 1,002,852 / output 30,064 / cache read 871,126）、46 工具调用；`session_id=ebe867c4-ddc2-4c54-a6bb-5f5c65b2611c`；5 条 findings 均落在 `ocr_evidence.py`（2 medium + 3 low）。
- 导入：`import-ocr-evidence` → 新增第 4 行 `ev-90d109115c3e`（`step=7`, `runId=ocr-dc918bb79b4d5825`, `digest=sha256:dc918bb79b4d5825cbaf0c89da658f7589ebc712451b3b66201dc5399897929a`, `status=ok`, `ocrStatus=complete`, `findingCount=5`, `files=1`, 2,826 bytes）；重跑 `skipped=1` 幂等；`evidenceCount=4`。真实产物本体 `.build/p007-real-ocr/result-qwen2.json` 经本地 `.git/info/exclude` 排除（不提交）。
- 真实样本字段核对：`llm{provider=local,model=qwen3.8-flash-next}`、`summary` 7 字段、`comments[]`（path/start_line/end_line/category/severity/content）、`manifest{terminal_state,coverage,execution,retry_report}` 均按 DESIGN 预期读取；`trace_id` 缺失 → `traceId=unknown` + `runId` 回退 digest；`disposition=unrecorded`。
- 另有 1 次真实失败产物（`status=failed`、6/6 timeout/provider、`comments=null`；A 站隧道中断 + 300s 单请求超时）本地留存 `.build/p007-real-ocr/result.json`，未导入；mapper dry-run 验证 `failed → failed` fail-closed 与 `comments=null` 容错。
- E5 关闭：真实 JSON 产物与真实 SARIF 产物（空 results、2 findings、partial 共 3 份，见 §7.3/§7.5）均已取证；真实 SARIF `partial` 场景验证结果与已登记有损行为一致。

### 7.2 OCR 审查指出的两处 SARIF 映射修复（medium）

| 编号 | 问题（OCR 真实运行 findings）                                                                          | 修复                                                                                                                                                          |
| ---- | ------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F-1  | SARIF `region.endLine` 缺失/非整数回退为 0，产生倒置行区间（SARIF 2.1.0 §3.30.6 默认等于 `startLine`） | `_finding_sarif`：`end = _int(region.get("endLine")) or start`                                                                                                |
| F-2  | 仅映射 `runs[0]`，`runs[1:]` 的 findings 被静默丢弃（SARIF 2.1.0 §3.2 允许多个 runs）                  | `_map_sarif`：遍历全部 runs 汇总 findings/warnings；所有 run 的 `invocations[0].executionSuccessful is True` 才 `ok`（任一缺失/false → `failed` fail-closed） |

- 测试：在既有 `test_sarif_invocation_status_fail_closed` 中补断言（`endLine` 缺省回退 `startLine`=7、双 run 合并 `findingCount=3`/`files` 含第二 run 路径、第二 run invocation false → 整体 failed）；测试数不变（`test_ocr_evidence.py` 9、全量 70/70，3.299s）。
- 后续已修（low，见 §7.4）：`iterdir()` OSError 未包装、SARIF 外部指纹未脱敏、`level` 缺失默认 `unknown` 而非 `warning`、`region.startLine` 缺省未按 SARIF §3.30.6 默认 1（原映射 0）。

### 7.3 真实 SARIF 产物取证（2027-01-02）

- 运行 A（修复后提交 `e3f389ab`）：`OCR_NO_UPDATE=1 ocr review --commit HEAD --format sarif --audience agent --concurrency 4 --timeout 30` → 仅选中 1 个文件（`ocr_evidence.py`，9 次 LLM 请求、112s、0 findings）；`report-qwen.sarif` 2,016 bytes：`version=2.1.0`、`runs=1`、`results=[]`、`invocations[0].executionSuccessful=true`、`tool.driver=OpenCodeReview v1.15.7`；导入第 5 行 `ev-b75da6b55330`（`step=7`, `runId=ocr-720daefdaaf1253b`, `status=ok`, `ocrStatus=success`, `findingCount=0`, `files=[]`, 551 bytes）。
- 运行 B（原始 `fe1312f4` 的 6 文件 diff，与 JSON 5-findings 同范围）：`report-qwen-fe1312f4.sarif` 5,184 bytes：`runs=1`、`results=2`、`executionSuccessful=true`；两条均 `ruleId=bug`：
  - `level=warning` → `medium`（`ocr_evidence.py:118-121`，`endLine` 缺省应回退 `startLine`，即 §7.2 F-1；针对旧提交 `fe1312f4` 故仍报出）；
  - `level=note` → `low`（`ocr_evidence.py:123-124`，`level` 缺省应默认 `warning`，对应 low 已在 §7.4 修复）；
  - `partialFingerprints["ocrFinding/v1"]` 64hex 原样提取；导入第 6 行 `ev-f0ecc59f7fe8`（`step=7`, `runId=ocr-f64a5e0675828029`, `status=ok`, `ocrStatus=success`, `findingCount=2`, `files=1`, 1,524 bytes）。
- 字段核对：SARIF 无 `usage`/`model`/`sessionId`/`traceId` → 全 `unknown`/无 `usage`，`runId` 回退 digest，符合 DESIGN §6.2；真实 SARIF 验证了 `results[]→findings`、`level→severity`（warning→medium / note→low）、`ocrFinding/v1` 指纹提取、空 `results` 与 invocation→ok。
- 运行 B 另暴露 low：`region.startLine` 缺省应默认 1（SARIF §3.30.6），原映射 0；已在 §7.4 修复。
- 产物本体均在 `.build/p007-real-ocr/`（本地 `.git/info/exclude` 排除）；evidence 共 6 行（3 合成 + 1 真实 JSON + 2 真实 SARIF）。

### 7.4 4 个 low 修复（2027-01-02 后续）

| 编号 | 问题（OCR 真实运行 findings）                                                                                                       | 修复                                                                                                         |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| L-1  | `discover_outputs` 中 `iterdir()` 的 `OSError` 未包装为 `SpecError`，会逃逸为未处理异常（`read_output` 已包装为 `OCR_RUN_INVALID`） | 捕获 `OSError` → `OCR_RUN_INVALID`（`cannot read OCR output directory <path>: <exc>`）                       |
| L-2  | SARIF 外部指纹 `partialFingerprints["ocrFinding/v1"]` 原样落盘，绕过脱敏（其余自由文本均经 `_clean`）                               | `_clean(prints.get(FINGERPRINT_KEY), 80)`（脱敏 + 截 80）                                                    |
| L-3  | SARIF `result.level` 缺失/空时映射 `unknown`，未按 SARIF 2.1.0 默认 `"warning"`（导致 `max=none` 低估）                             | `SARIF_SEVERITY.get(level or "warning", "unknown")`：缺省 → `medium`，存在但未识别仍 `unknown`               |
| L-4  | SARIF `region.startLine` 缺省映射 0，未按 SARIF 2.1.0 §3.30.6 默认 1（region 存在时）                                               | `start = _int(region.get("startLine")) or 1`（无 region 仍 0）；`end = _int(region.get("endLine")) or start` |

- 测试：在既有 `test_sarif_invocation_status_fail_closed` 补断言（第二 run 结果缺 `level` → `medium`、指纹 `token=secret123` → `token=[REDACTED]`；region `{}` + 缺 `level` → `startLine=1`/`endLine=1`/`medium`，无 region 仍 `0`）；在既有 `test_discover_missing_raises` 用 `mock.patch.object(Path, "iterdir", side_effect=OSError("denied"))` 断言 `OCR_RUN_INVALID` 且消息含 `denied`。测试数不变（`test_ocr_evidence.py` 9、全量 70/70，3.249s）；Node 11/11。

### 7.5 真实 SARIF `partial` 场景取证（2027-01-02，关闭剩余 E5）

- 运行：`OCR_NO_UPDATE=1 ocr review --commit fe1312f4 --format sarif --audience agent --concurrency 4 --timeout 30 --max-tokens-budget 600000`（A 站 halogen Qwen / OCR v1.15.7）；session `1b108fc1-ce5b-49f0-86b6-1b6431a1b51f`：`terminal_state=partial`、selected 6 / completed 4 / failed 2（`evidence-record.schema.json`、`evidence.py`，`classification=budget`，`reached the aggregate token budget before finishing`）、excluded 17、`llm_failures=0`、`336.8s`。
- 产物 `report-qwen-partial.sarif`（9,267 bytes）：`version=2.1.0`、`runs=1`、`results=3`、`invocations[0].executionSuccessful=true`；`toolExecutionNotifications` 3 条 warning：`Review partially complete: 3 finding(s); 2 of 6 selected item(s) failed.`、`reached the aggregate token budget before finishing; the grace round did not complete the task`、`stopped group "...evidence.py,ocr_evidence.py,evidence-record.schema.json" mid-review: used 637818 tokens exceeds budget 600000`。
- mapper 映射（验证已登记有损行为）：`status=ok`、`ocrStatus=success`、`findingCount=3`（low×2/medium×1）、`files=1`、`warnings=3`、`summary=OCR success ocr-c473128bdda848a5, findings=3, max=medium, files=1, model=unknown, provider=unknown, warnings=3`、`runId=ocr-c473128bdda848a5`；与源码事实一致：`partial` 的 `executionSuccessful=true` → `ok`/`success`，partial 仅通过 `warnings` 可见（状态敏感场景优先 JSON 的登记得到真实样本确认）。
- 导入第 7 行 `ev-3ea8857d28b9`（`step=7`, `runId=ocr-c473128bdda848a5`, `status=ok`, `ocrStatus=success`, `findingCount=3`, `warnings=3`, 2,367 bytes）；`evidenceCount=7`（3 合成 + 1 真实 JSON + 3 真实 SARIF）。
- 真实运行另指出：SARIF 2.1.0 规定 `invocation.executionSuccessful` 缺省默认 `true`（§3.3.1/§3.3.2），而 P-007 按 DESIGN 对缺 `invocations` 采用 fail-closed（→`failed`）；真实 OCR 产物恒含 `invocations`，此差异为刻意设计并保留。
- 结论：P-007 真实样本 E5 全部关闭（JSON + SARIF 空 results/2 findings/partial）；有损映射行为经真实样本确认与 DESIGN §6.4 登记一致。

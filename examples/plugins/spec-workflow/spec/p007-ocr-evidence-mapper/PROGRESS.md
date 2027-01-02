---
id: p007-ocr-evidence-mapper-PROGRESS
type: discovery
version: 1.0
status: resolved
date: 2027-01-01
depends: 'p007-ocr-evidence-mapper-CHECKLIST v1.0, p007-ocr-evidence-mapper-ACCEPTANCE v1.0'
upstream: null
---

# P-007 批次 PROGRESS（OCR 产物 → Spec evidence 转换器）

> 批次级进度登记于本文件；规范权威 `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2。
> **状态口径**：RESEARCH/DESIGN/IMPLEMENTATION = `verified`；CHECKLIST 验收通过后置 `accepted`；ACCEPTANCE/PROGRESS/REVIEWS/REVIEW-R5 = `resolved`。

## 步骤状态

| Step            | 产物                                                                                               | 状态 | 证据                                                                                                                                                                                                                 |
| --------------- | -------------------------------------------------------------------------------------------------- | ---- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 调研          | [RESEARCH.md](./RESEARCH.md) v1.0                                                                  | done | OCR JSON/SARIF 源码与官方文档锚点 + P-005 基线 + 缺口对照 + U-1（E5）                                                                                                                                                |
| 2 调研 Review   | [REVIEWS.md](./REVIEWS.md) Step 2                                                                  | done | 自查 P3×2 登记（RULE-4）                                                                                                                                                                                             |
| 3 设计          | [DESIGN.md](./DESIGN.md) v1.0                                                                      | done | ADR-0010 三问 + 4 方案对比 + I-1~I-7 + 已知限制                                                                                                                                                                      |
| 4 设计 Review   | [REVIEWS.md](./REVIEWS.md) Step 4                                                                  | done | 自查 P3×2 登记（RULE-4）                                                                                                                                                                                             |
| 5 实施文档      | [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.0                                                      | done | 接口/错误/不变式/测试/TDD 红→绿；§11 N/A                                                                                                                                                                             |
| 6 实施 Review   | [REVIEWS.md](./REVIEWS.md) Step 6                                                                  | done | 自查 P3×2 登记（RULE-4）                                                                                                                                                                                             |
| 7 验收清单      | [CHECKLIST.md](./CHECKLIST.md) v1.0                                                                | done | 44 项；统计 44/44/0/0，验收通过置 `accepted`                                                                                                                                                                         |
| 8 一致性 Review | [REVIEWS.md](./REVIEWS.md) Step 8                                                                  | done | 三对对读通过；子集/F 盘校验读数见 ACCEPTANCE                                                                                                                                                                         |
| 9 TDD 实现      | `ocr_evidence.py`、`evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、schema、3 测试文件 | done | 红 3 模块 → 绿 70/70（+11）；Node 11/11；合成 3 fixture 导入（244ms/230ms）                                                                                                                                          |
| 10 审查验收     | [ACCEPTANCE.md](./ACCEPTANCE.md) v1.0                                                              | done | ADD 4.4/5 B；取证矩阵 E1/E3；通过（44/44，0 待办）                                                                                                                                                                   |
| RULE-5 异基座   | [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) v1.0                                                      | done | 首轮 PASS-WITH-FIXES（P1=0/P2=0/P3=9，R5-1~R5-9）→ 第二轮（P1=0/P2=0/P3=1，G-Q1）→ 第三轮（P1=0/P2=0/P3=1，H-Q1）→ 第四轮（P1=0/P2=0/P3=2，I-Q1/I-Q2）→ 第五轮 **PASS（P1=P2=P3=0，J-Q=0）**；累计 13 项 P3 全部回写 |

## 真值与待办

- 真值源：`D:\orca-main\examples\plugins\spec-workflow\spec\p007-ocr-evidence-mapper\evidence\agent-tool.jsonl`（7 行 `ocr.review`：3 行来自合成 fixture，第 4 行 `ev-90d109115c3e` 来自 2027-01-02 真实 OCR JSON 产物，第 5/6/7 行 `ev-b75da6b55330`/`ev-f0ecc59f7fe8`/`ev-3ea8857d28b9` 来自 3 份真实 SARIF 产物（空 results、2 findings、partial）；fixture 本体在 `.build/p007-ocr-fixtures/`、真实产物在 `.build/p007-real-ocr/`，均经本地 `.git/info/exclude` 排除）。
- 待办（0）：无。
- 已知限制：Linux/macOS 无当前提交 E1（fork workflow 已 `disabled_manually`），按 E3 读码降级；真实 OCR JSON 与 SARIF 产物已取证并导入（2027-01-02），真实样本 E5 关闭（JSON + SARIF 空/2 findings/partial，P-006 U-1 关闭）；SARIF 状态/严重度有损（`partial`/`skipped` 均 `executionSuccessful=true` → ok；`error` 无法区分 critical/high 记 high），敏感场景优先 JSON；`disposition` 固定 `unrecorded`；OCR 指出的 4 项 low 已修复（2027-01-02，见 ACCEPTANCE §7.4）。

## 后续变更（2027-01-02）

- 真实 OCR 产物取证：OCR v1.15.7 经 A 站 halogen Qwen（`127.0.0.1:18083`，`protocol=openai`）运行 `ocr review --commit HEAD --format json` → `status=complete`、5 findings、10m7s、1,032,916 tokens；`import-ocr-evidence` 导入第 4 行 `ev-90d109115c3e`（step=7，2,826 bytes），重跑 `skipped=1` 幂等；详见 [ACCEPTANCE.md](./ACCEPTANCE.md) §7。
- 修复 OCR 指出的 2 个 medium：SARIF `endLine` 缺省回退 `startLine`；`runs[]` 全量汇总且全部 run invocation 成功才 `ok`（fail-closed）；既有测试补断言，Python 70/70 绿。
- 真实 SARIF 取证：`e3f389ab`（空 results，1 文件 112s）→ 第 5 行 `ev-b75da6b55330`；`fe1312f4`（2 findings：`warning→medium`/`note→low` + `ocrFinding/v1` 指纹）→ 第 6 行 `ev-f0ecc59f7fe8`；`evidenceCount=6`；详见 [ACCEPTANCE.md](./ACCEPTANCE.md) §7.3。
- 4 个 low 修复（2027-01-02）：`iterdir` OSError → `OCR_RUN_INVALID`；SARIF 外部指纹 `_clean` 脱敏；`level` 缺省/空 → `warning`（`medium`）；`region.startLine` 缺省 → 1；既有测试补断言，Python 70/70、Node 11/11 绿（ACCEPTANCE §7.4）。
- 真实 SARIF `partial` 取证（2027-01-02）：`--max-tokens-budget 600000` 触发 `terminal_state=partial`（6 selected/4 completed/2 failed budget）；SARIF `executionSuccessful=true` + 3 条 notifications → mapper `ok`/`success`/`warnings=3`；导入第 7 行 `ev-3ea8857d28b9`（`runId=ocr-c473128bdda848a5`，2,367 bytes），`evidenceCount=7`；E5 关闭（ACCEPTANCE §7.5）。

## 回退

- 删除 `impl/mcp/spec_workflow_mcp/ocr_evidence.py` 与 `impl/mcp/tests/test_ocr_evidence.py`；回退 `evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、`schemas/evidence-record.schema.json` 与 2 个测试文件改动；删除本批目录并还原 P-003/DEVLOG/README/USAGE/规范改动即可回退。

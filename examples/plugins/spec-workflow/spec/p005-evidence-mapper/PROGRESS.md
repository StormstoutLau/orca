---
id: p005-evidence-mapper-PROGRESS
type: discovery
version: 1.0
status: resolved
date: 2027-01-01
depends: 'p005-evidence-mapper-CHECKLIST v1.0, p005-evidence-mapper-ACCEPTANCE v1.0, p005-evidence-mapper-REVIEW-R5 v1.0'
upstream: null
---

# P-005 批次 PROGRESS（RPC 产物 → Spec evidence 转换器）

> 批次级进度登记于本文件；规范权威 `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2。
> **状态口径**：RESEARCH/DESIGN/IMPLEMENTATION = `verified`；CHECKLIST 验收通过后置 `accepted`；ACCEPTANCE/PROGRESS/REVIEWS/REVIEW-R5 = `resolved`。

## 步骤状态

| Step            | 产物                                                                                               | 状态 | 证据                                                                                                                              |
| --------------- | -------------------------------------------------------------------------------------------------- | ---- | --------------------------------------------------------------------------------------------------------------------------------- |
| 1 调研          | [RESEARCH.md](./RESEARCH.md) v1.0                                                                  | done | 现状审计 + 7 样本字段统计 + 缺口对照 + U-1/U-2                                                                                    |
| 2 调研 Review   | [REVIEWS.md](./REVIEWS.md) Step 2                                                                  | done | 自查 P3×2 登记（RULE-4）                                                                                                          |
| 3 设计          | [DESIGN.md](./DESIGN.md) v1.0                                                                      | done | ADR-0010 三问 + 4 方案对比 + I-1~I-7                                                                                              |
| 4 设计 Review   | [REVIEWS.md](./REVIEWS.md) Step 4                                                                  | done | 自查 P3×2 登记（RULE-4）                                                                                                          |
| 5 实施文档      | [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.0                                                      | done | 接口/错误/不变式/测试/TDD 红→绿；§11 N/A                                                                                          |
| 6 实施 Review   | [REVIEWS.md](./REVIEWS.md) Step 6                                                                  | done | 自查 P3×2 登记（RULE-4）                                                                                                          |
| 7 验收清单      | [CHECKLIST.md](./CHECKLIST.md) v1.0                                                                | done | 44 项；统计 44/44/0/0，验收通过置 `accepted`                                                                                      |
| 8 一致性 Review | [REVIEWS.md](./REVIEWS.md) Step 8                                                                  | done | 三对对读通过；子集/F 盘校验读数见 ACCEPTANCE                                                                                      |
| 9 TDD 实现      | `rpc_evidence.py`、`evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、schema、4 测试文件 | done | 红 4 模块 → 绿 57/57 → Qwen 补测 59/59；Node 11/11；真机导入 7 样本（247ms/210ms）                                                |
| 10 审查验收     | [ACCEPTANCE.md](./ACCEPTANCE.md) v1.0                                                              | done | ADD 4.4/5 B；取证矩阵 E1/E3；通过（44/44，0 待办）                                                                                |
| RULE-5 异基座   | [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) v1.0                                                      | done | Qwen 3.8 Flash Next 三轮复审最终 PASS（P1=P2=P3=0）：首轮 P2=1/P3=6（F-Q1~F-Q7）→ 第二轮 P3=4（G-Q1~G-Q4）→ 第三轮 PASS，全部回写 |

## 真值与待办

- 真值源：`D:\orca-main\examples\plugins\spec-workflow\spec\p005-evidence-mapper\evidence\agent-tool.jsonl`（7 行 `cluster.task`，来自 `D:\orca-main\agent-out` 7 个真实样本；`agent-out/` 在 `.gitignore` 中，样本本体不入库）。
- 待办（0）：无。
- 已知限制：Linux/macOS 无当前提交 E1（fork workflow 已 `disabled_manually`），按 E3 读码降级；station 4/7 样本缺失记 `unknown`（不猜站）；OCR JSON 转换器为跨批 U-1（E5）。
- RULE-5：Qwen 3.8 Flash Next 三轮复审最终 PASS（P1=P2=P3=0）；F-Q1~F-Q7、G-Q1~G-Q4 全部回写。

## 回退

- 删除 `impl/mcp/spec_workflow_mcp/rpc_evidence.py` 与 `impl/mcp/tests/test_rpc_evidence.py`；回退 `evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、`schemas/evidence-record.schema.json` 与 3 个测试文件改动；删除本批目录并还原 P-003/DEVLOG/README/USAGE/规范改动即可回退。

---
id: p008-wave-scheduler-PROGRESS
type: discovery
version: 1.0
status: open
date: 2027-01-02
depends: 'p008-wave-scheduler-RESEARCH v1.0'
upstream: null
---

# P-008 批次 PROGRESS（`needs=` 分波调度器）

> 批次级进度登记于本文件；规范权威 `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2。
> **状态口径**：本批为**已立项待裁定**批次——RESEARCH `verified`（Step 1-2 调研整合 + RULE-5 复审）；DESIGN/IMPLEMENTATION/CHECKLIST/ACCEPTANCE 待 O-184 S1/S2 裁定后产出；PROGRESS `open`。

## 步骤状态

| Step            | 产物                                                                         | 状态           | 证据                                                                                                                           |
| --------------- | ---------------------------------------------------------------------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| 1 调研          | [RESEARCH.md](./RESEARCH.md) v1.0                                            | done           | 整合 `D:\RPC` 2026-10-31 调研 + P-006 §4.2.3 + RPC spec DESIGN §1.3；四元块 U-3-S1/S2/B/T                                      |
| 2 调研 Review   | [REVIEWS.md](./REVIEWS.md) Step 2 + [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) | done           | 自查（RULE-4）+ 异基座复审（RULE-5 两轮：第一轮 PASS-WITH-FIXES → 修复后第二轮 PASS，P1=P2=P3=0，无新发现；见 REVIEW-R5-QWEN） |
| 3 设计          | DESIGN.md                                                                    | pending        | 阻塞：用户批复 O-184 S1/S2（U-3-S1/S2）+ 实施边界（U-3-B）                                                                     |
| 4 设计 Review   | —                                                                            | pending        | 同上                                                                                                                           |
| 5 实施文档      | IMPLEMENTATION.md                                                            | pending        | 同上                                                                                                                           |
| 6 实施 Review   | —                                                                            | pending        | 同上                                                                                                                           |
| 7 验收清单      | CHECKLIST.md                                                                 | pending        | 同上                                                                                                                           |
| 8 一致性 Review | —                                                                            | pending        | 同上                                                                                                                           |
| 9 TDD 实现      | —                                                                            | pending        | 同上（预计乙→甲1→甲2 每刀一提交且绿）                                                                                          |
| 10 审查验收     | ACCEPTANCE.md                                                                | pending        | 同上                                                                                                                           |
| RULE-5 异基座   | [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) v1.0                                | done（Step 2） | Step 2 复审记录见 REVIEW-R5-QWEN；Step 4/6/8/10 复审待实施期                                                                   |

## 真值与待办

- 真值源：本目录 `RESEARCH.md`（调研整合）+ `D:\RPC\docs\research\2026-10-31_片间依赖边从观测到执行_调研.md` + `D:\RPC\spec\graph-shard-dependency\DESIGN.md`（status draft）。
- 待办（阻塞项，非本批实施）：
  1. U-3-S1 / U-3-S2：用户在台账 `O-184` 批复 `D:\RPC\spec\graph-shard-dependency\DESIGN.md` §1.3 两条语义裁定；
  2. U-3-B：实施边界（`D:\RPC` 侧乙→甲1→甲2 或 Orca 侧兜底）+ 跨仓授权；
  3. U-3-T：甲2 后真站实测（E5）。
- 已知限制：本批不新发外部检索（沿用 P-006 §4.2.3 T1 锚点）；`D:\RPC` 只读未改；未实测项 E5 保留。

## 回退

- 删除 `spec/p008-wave-scheduler/`；还原 P-006 RESEARCH §6.1/§6.2、P-003 RESEARCH §9/§21、DEVLOG 回写即可回退（无代码/配置/真值源改动）。

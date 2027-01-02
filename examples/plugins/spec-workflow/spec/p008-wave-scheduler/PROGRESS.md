---
id: p008-wave-scheduler-PROGRESS
type: discovery
version: 1.1
status: open
date: 2027-01-02
depends: 'p008-wave-scheduler-RESEARCH v1.1, p008-wave-scheduler-DESIGN v1.0'
upstream: null
---

# P-008 批次 PROGRESS（`needs=` 分波调度器）

> 批次级进度登记于本文件；规范权威 `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2。
> **状态口径**：本批已立项并完成 Step 1-4——RESEARCH `verified`、DESIGN `verified`（S1/S2 与边界已于 2027-01-02 裁定：S1 `needs=` = 数据依赖、S2 固定 `all_success`、边界优先 `D:\RPC` 侧）；IMPLEMENTATION/CHECKLIST/ACCEPTANCE 待实施期产出；PROGRESS `open`。

## 步骤状态

| Step            | 产物                                                                         | 状态             | 证据                                                                                                                                                                                        |
| --------------- | ---------------------------------------------------------------------------- | ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 调研          | [RESEARCH.md](./RESEARCH.md) v1.1                                            | done             | 整合 `D:\RPC` 2026-10-31 调研 + P-006 §4.2.3 + RPC spec DESIGN §1.3；四元块 U-3-S1/S2/B/T/W；2027-01-02 裁定回写                                                                            |
| 2 调研 Review   | [REVIEWS.md](./REVIEWS.md) Step 2 + [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) | done             | 自查（RULE-4）+ 异基座复审（RULE-5 两轮：第一轮 PASS-WITH-FIXES P1=1/P2=2/P3=4（含 1 条审查者误报 P3-4 不采纳，实修 3 项 P3）→ 修复后第二轮 PASS，P1=P2=P3=0，无新发现；见 REVIEW-R5-QWEN） |
| 3 设计          | [DESIGN.md](./DESIGN.md) v1.0                                                | done             | 基于 S1/S2 裁定与 `D:\RPC` 侧边界；映射设计基线 G1-G5/T1-T9；跨仓执行与验收计划、工作树隔离（§7.2/U-3-W）                                                                                   |
| 4 设计 Review   | [REVIEWS.md](./REVIEWS.md) Step 4 + [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) | done             | 自查（RULE-4）+ 异基座复审（RULE-5，见 REVIEW-R5-QWEN）                                                                                                                                     |
| 5 实施文档      | IMPLEMENTATION.md                                                            | pending          | 阻塞：U-3-W（`D:\RPC` 工作树隔离策略确认，实施开工前）                                                                                                                                      |
| 6 实施 Review   | —                                                                            | pending          | 同上                                                                                                                                                                                        |
| 7 验收清单      | CHECKLIST.md                                                                 | pending          | 同上                                                                                                                                                                                        |
| 8 一致性 Review | —                                                                            | pending          | 同上                                                                                                                                                                                        |
| 9 TDD 实现      | —                                                                            | pending          | 同上（`D:\RPC` 侧乙→甲1→甲2 每期一提交且绿；每期先验红）                                                                                                                                    |
| 10 审查验收     | ACCEPTANCE.md                                                                | pending          | 同上                                                                                                                                                                                        |
| RULE-5 异基座   | [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) v1.0                                | done（Step 2/4） | Step 2 两轮 PASS；Step 4 复审见 REVIEW-R5-QWEN；Step 6/8/10 复审待实施期                                                                                                                    |

## 真值与待办

- 真值源：本目录 `RESEARCH.md` v1.1 + `DESIGN.md` v1.0 + `D:\RPC\docs\research\2026-10-31_片间依赖边从观测到执行_调研.md` + `D:\RPC\spec\graph-shard-dependency\{DESIGN,IMPLEMENTATION,CHECKLIST}.md`（status draft）。
- 待办：
  1. **U-3-W**（实施前阻塞）：确认 `D:\RPC` 工作树隔离策略（等待干净 / 仅暂存本批 hunk / 单独 worktree）；未确认前不改 `D:\RPC` 生产代码；
  2. **U-3-T**（E5）：甲2 实施完成后真站实测（跨站搬运成本/失败形态、波次墙钟收益）。
- 已关闭：U-3-S1（S1 = 数据依赖）、U-3-S2（S2 固定 `all_success`）、U-3-B（边界优先 `D:\RPC` 侧）——2027-01-02 用户批复。
- 已知限制：本批不新发外部检索（沿用 P-006 §4.2.3 T1 锚点）；`D:\RPC` 只读未改（截至 2027-01-02）；未实测项 E5 保留。

## 回退

- 删除 `spec/p008-wave-scheduler/`；还原 P-006 RESEARCH §6.1/§6.2、P-003 RESEARCH §9/§21、DEVLOG 回写即可回退（截至 Step 4 无代码/配置/真值源改动）；实施期 `D:\RPC` 回退见 DESIGN §8。

---
id: p008-wave-scheduler-PROGRESS
type: discovery
version: 1.2
status: open
date: 2027-01-02
depends: 'p008-wave-scheduler-RESEARCH v1.1, p008-wave-scheduler-DESIGN v1.0, p008-wave-scheduler-IMPLEMENTATION v1.0, p008-wave-scheduler-CHECKLIST v1.0'
upstream: null
---

# P-008 批次 PROGRESS（`needs=` 分波调度器）

> 批次级进度登记于本文件；规范权威 `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2。
> **状态口径**：Step 1-10 已走完（RESEARCH/DESIGN/IMPLEMENTATION `verified`、CHECKLIST `accepted` 41 项 39/0/2、ACCEPTANCE/REVIEWS/REVIEW-R5 `resolved`）；**验收结论 = 有条件通过**（条件：真站实测 E5 与 T9 台账/索引回写完成后转正式通过；`D:\RPC` 推送已于 2027-01-02 完成）；批次仍 `open`：真站实测（U-3-T，E5）、T9 回写、`SPLIT_TRANSFER_FAIL` 未单测（E3）待办。

## 步骤状态

| Step            | 产物                                                                         | 状态 | 证据                                                                                                                                          |
| --------------- | ---------------------------------------------------------------------------- | ---- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 调研          | [RESEARCH.md](./RESEARCH.md) v1.1                                            | done | 整合 `D:\RPC` 2026-10-31 调研 + P-006 §4.2.3 + RPC spec DESIGN §1.3；2027-01-02 裁定回写                                                      |
| 2 调研 Review   | [REVIEWS.md](./REVIEWS.md) Step 2 + [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) | done | 自查（RULE-4）+ RULE-5 两轮 PASS                                                                                                              |
| 3 设计          | [DESIGN.md](./DESIGN.md) v1.0                                                | done | S1/S2 裁定 + `D:\RPC` 侧边界；G1-G5/T1-T9 映射；跨仓计划                                                                                      |
| 4 设计 Review   | [REVIEWS.md](./REVIEWS.md) Step 4 + [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) | done | 自查（RULE-4）+ RULE-5 两轮 PASS                                                                                                              |
| 5 实施文档      | [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.0                                | done | 接口/错误/digest 口径/TDD 读数；`外部复用: N/A`                                                                                               |
| 6 实施 Review   | [REVIEWS.md](./REVIEWS.md) Step 6                                            | done | 自查（RULE-4）P3×2 处置                                                                                                                       |
| 7 验收清单      | [CHECKLIST.md](./CHECKLIST.md) v1.0                                          | done | 41 项 = 39 通过 + 0 失败 + 2 待办（`accepted`）                                                                                               |
| 8 一致性 Review | [REVIEWS.md](./REVIEWS.md) Step 8                                            | done | 四文档对读通过 + 子集/F 盘校验器 0 违规                                                                                                       |
| 9 TDD 实现      | `D:\RPC` `agent-cli.ps1`、`_fm_golden_test.ps1`、`needs-decl-probe.md`       | done | 乙 `8aee7616`（红 836/2 → 绿 838/0）→ 甲1 `1c848948`（红 834/20 → 绿 854/0）→ 甲2 `74eb5726`（红 856/5 → 绿 861/0）；`rpc_check --quick` PASS |
| 10 审查验收     | [ACCEPTANCE.md](./ACCEPTANCE.md) v1.0                                        | done | ADD 四阶段 + 取证矩阵；通过（39/0/2）                                                                                                         |
| RULE-5 异基座   | [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) v1.0                                | done | Step 2/4/实施复审见 REVIEW-R5-QWEN                                                                                                            |

## 真值与待办

- 真值源：本目录五文档 + `D:\RPC\ops\station-bin\agent-cli.ps1`（提交 `8aee7616`/`1c848948`/`74eb5726`）+ `D:\RPC\ops\station-bin\_fm_golden_test.ps1` + `D:\RPC\spec\graph-shard-dependency\{DESIGN,IMPLEMENTATION,CHECKLIST}.md`。
- 待办：
  1. **U-3-T（E5）**：真站甲1 三波真跑、甲2 两片依赖链真跑、波次间主控开销只记数（PERF-1）；
  2. **T9**：`D:\RPC` `O-184` 台账状态、`docs/research/README.md` C 节、`graph-shard-dependency` 三文档状态回写；`D:\RPC` 三提交已推送 origin/main（`5bd3d009..74eb5726`）；
  3. `SPLIT_TRANSFER_FAIL` 未单测（读码 E3，ERR-7）。
- 已关闭：U-3-S1/S2/B（2027-01-02 用户批复）；U-3-W（`D:\RPC` 工作树已提交干净 HEAD `5bd3d009`，策略 = 等待干净后单线提交）。
- 已知限制：离线夹具只证明判据与接线顺序，不证明跨站搬运（调研 §5 尾注）。

## 回退

- Orca 侧：删除 `spec/p008-wave-scheduler/` 实施相关文档并还原 P-006/P-003/DEVLOG 回写（无 Orca 代码改动）。
- `D:\RPC` 侧：回退 `8aee7616`/`1c848948`/`74eb5726` 三提交（或按 DESIGN §8 逐期回退）；回滚后 `join.json` 残留字段按「不追溯改历史」保留。

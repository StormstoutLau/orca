---
id: p001-orca-spec-workflow-PROGRESS
type: discovery
version: 1.5
status: resolved
date: 2027-01-01
depends: [p001-orca-spec-workflow-CHECKLIST v1.3, p001-orca-spec-workflow-ACCEPTANCE v1.5]
upstream: null
---

# P-001 批次 PROGRESS（Orca × Spec Workflow 适配层）

> 本批次采用自管理形态（`specRoot=F:\Spec_Workflow`、`batchesDir=D:\orca-main\spec`），批次级进度登记于本文件；不写框架仓 `docs/PROGRESS.md`（外部批次）。

## 步骤状态

| Step            | 产物                                                            | 状态 | 证据                                                                                        |
| --------------- | --------------------------------------------------------------- | ---- | ------------------------------------------------------------------------------------------- |
| 1 调研          | [RESEARCH.md](./RESEARCH.md) v0.6                               | done | Step 2 关闭（§13.3）；PoC 21/21                                                             |
| 2 调研 Review   | [REVIEW-R1.md](./REVIEW-R1.md) / [REVIEW-R2.md](./REVIEW-R2.md) | done | R2 异构复核；F-R2-1 回写                                                                    |
| 3 设计          | [DESIGN.md](./DESIGN.md) v1.7                                   | done | 11 节 + 四元块 + ADR-0010 三问                                                              |
| 4 设计 Review   | [REVIEW-D1.md](./REVIEW-D1.md)                                  | done | PASS-WITH-FIXES（P2×5 全回写）                                                              |
| 5 实施文档      | [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.4                   | done | §11 五节 + DC6 通过；DEV-1~8                                                                |
| 6 实施 Review   | [REVIEW-I1.md](./REVIEW-I1.md)                                  | done | PASS-WITH-FIXES（P2×2 回写：双根、sid）                                                     |
| 7 验收清单      | [CHECKLIST.md](./CHECKLIST.md) v1.3                             | done | 100 项 DoR/DoD（含 DOC-7 收尾复审；COMPAT-3 降级 E3；PERF-5 通过）                          |
| 8 一致性 Review | CHECKLIST §1                                                    | done | 机械读数 + 三对对读 18/18（DOC-6 随本文件关闭）                                             |
| 9 TDD 实现      | [impl/](../../impl/)                                            | done | 红 6 errors → 绿 25/25 + 4/4；RULE-5 修复后 30/30 + 6/6；真机 validate/check/dev load/MCP   |
| 10 审查验收     | [ACCEPTANCE.md](./ACCEPTANCE.md) v1.5                           | done | ADD 4.4/5（B，RULE-5 重评）；取证矩阵 E1-E5；100=100+0+0；真机 UI 5/5、读数 6/7、PERF-5 CDP |
| RULE-5 异构复审 | [REVIEW-A1.md](./REVIEW-A1.md)                                  | done | Qwen4-Max；BLOCK（1 P1+5 P2+2 P3）→ 全部修复后 resolved                                     |

## 真值与状态

- H-1/H-2/H-6：关闭（v1.4.299 真机）；U-1/U-5：E2 关闭；U-2/U-3/U-4/U-6/U-9/U-10：Step 9 部分验证，真机复核项见 CHECKLIST 待办。
- 待办（0）：无。COMPAT-3 macOS 按 P-004 COMPAT-2 同口径降级 E3（fork workflow 已 `disabled_manually`，POSIX 锚点见 CHECKLIST §7）；PERF-5 经 CDP 实测 12/12 <1000ms（[perf5-first-screen.json](./evidence/perf5-first-screen.json)），并修复 `__main__.py` 惰性导入 `mcp_server`（CLI status spawn 1205–1313ms → 206–240ms）；Linux（COMPAT-2）与 Python 3.10/3.13（COMPAT-5）由 CI run 48285952965 的 ubuntu/windows 作业证明（2026-12-30 回填）；真机 UI 5 与真机读数 6/7 已于 2026-12-09 关闭。
- 验收决定：**通过**（100/100，0 失败，0 待办；2027-01-01 收尾，RULE-5 收尾复审见 [REVIEW-R5-CLOSE.md](./REVIEW-R5-CLOSE.md)）。
- 12-30 回归：`check:changed --base=2aeb16b2` 64/64 通过；补齐 `worker.test.mjs` 的 `TEST_RUNNERS` 登记（`8ae9d7bc`，已推送；详见 `../p002-rolldown-oom/RESEARCH.md` §7.3）。
- P-002 编号冲突说明：`p002-rolldown-oom`（Rolldown OOM 诊断轻批）已占用 P-002；原计划「P-002（RPC TaskContract/Verdict）」未开工、接缝已冻结（DESIGN U-8/D-13），后续启动需另分配编号。

## 回退

- 删除 `impl/` 目录 + 卸载插件 + `pip uninstall spec-workflow-mcp`；Spec root 与批次文档不受影响（I-10 演练 E1）。
- 文档回退：各文档修订记录含逐版变更。

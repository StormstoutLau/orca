---
id: p008-wave-scheduler-ACCEPTANCE
type: discovery
version: 1.0
status: resolved
date: 2027-01-02
depends: 'p008-wave-scheduler-CHECKLIST v1.0, p008-wave-scheduler-IMPLEMENTATION v1.0, p008-wave-scheduler-DESIGN v1.0'
upstream: null
---

# P-008 Step 10 审查验收报告（ADD 四阶段 + 取证矩阵）

> **执行日**: 2027-01-02
> **验收结论**: **有条件通过**（41 项：39 通过、0 失败、2 待办；条件 = 真站实测 E5（PERF-1）与 T9 台账/索引回写完成后转正式通过；`SPLIT_TRANSFER_FAIL` 未单测记 E3 待办）
> **本文件角色**: Step 10 审计报告——ADD 四阶段、Iron Law、取证矩阵（RULE-6）
> **审查者声明**: 实施者 DeepSeek-V4.1-Flash 自查（RULE-4 已声明）；RULE-5 异基座复审见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。

---

## 1. 取证矩阵（RULE-6）

| 取证手段（等级）           | 覆盖项                                          | 结果                                                                                                                                                                                                                          |
| -------------------------- | ----------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| D:\RPC 夹具真跑（E1，乙）  | FUNC-1/2/3、ERR-1/2、INV-1                      | 旧实现先验红 `FM_GOLDEN_TEST pass=836 fail=2`（NEEDS-乙①②）→ 新实现 `pass=838 fail=0`（`8aee7616`）                                                                                                                           |
| D:\RPC 夹具真跑（E1，甲1） | FUNC-2/4/5/6/7、API-1/2/3、INV-2/3/4/5、ERR-3/4 | 先验红 `pass=834 fail=20`（WAVES②③④⑤⑥⑦⑧⑨、O141-split⑩⑪⑫、NEEDS-甲1×3、NEEDS-乙①②）→ 绿 `pass=854 fail=0`（`1c848948`）                                                                                                        |
| D:\RPC 夹具真跑（E1，甲2） | FUNC-8/9/10、API-4、INV-6、ERR-5/6              | 先验红 `pass=856 fail=5`（XPORT①②③⑥ + T5 派生）→ 绿 `pass=861 fail=0`（`74eb5726`）                                                                                                                                           |
| D:\RPC 门禁（E1）          | M5 门禁/语法/BOM/夹具                           | `py -3 ops/rpc_check.py --quick`：PASS · 绿灯 45 · 黄灯 2 · 红灯 0；`ps1-golden pass=861 fail=0`；`syntax` PASS（`.ps1-bom:22文件/0失败`）                                                                                    |
| 结构护栏（E1，AST/文本）   | API-1/2/3、INV-3/7                              | O141-split⑫：`Invoke-SplitTask` 调 `Get-SplitWaves -Edges $needChk.edges -ShardCount $shards.Count`、`Get-SplitDispatchPlan -Width`、无 `indeg` 就地实现、含 `$join['waves'] = @($wavesInfo.waves)`；O141-split⑨ 无字面 `% 3` |
| 文档契约（E1）             | DOC-1~4                                         | 子集校验器 `check_spec_docs.py` 与 F 盘 `dc_validator --check-all` 读数见 REVIEW-R5-QWEN（提交前实跑）                                                                                                                        |
| 代码回读（E3）             | ERR-7、SPLIT_WAVES_FAIL                         | 读码确认 `SPLIT_TRANSFER_FAIL`/`SPLIT_WAVES_FAIL` 路径存在但未单测                                                                                                                                                            |
| 真站实测（E5）             | PERF-1、G2/G3/G4 真站面                         | **未做**（需真站派发；离线夹具只证明判据与接线顺序）                                                                                                                                                                          |

---

## 2. ADD 四阶段

| 阶段                        | 结论 | 说明                                                                                                |
| --------------------------- | ---- | --------------------------------------------------------------------------------------------------- |
| Phase 0 必要性              | 通过 | 用户 2027-01-02 批复 S1/S2 与边界 `D:\RPC` 侧（RESEARCH §3.4）；O-184 前提已闭合                    |
| Phase 1 设计一致性          | 通过 | DESIGN 映射 `D:\RPC` DESIGN/IMPLEMENTATION（G1-G5/T1-T9）；IMPLEMENTATION 与实现一致（三提交 diff） |
| Phase 2 实现正确性          | 通过 | 三阶段先验红→绿；夹具覆盖判据与接线；结构护栏防回退                                                 |
| Phase 3 必要性（代码→设计） | 通过 | 新增行为均有设计依据（T1-T8）；无未受控派生需求；digest 判定口径已在 IMPLEMENTATION §2.4 细化       |

---

## 3. Iron Law

- [x] 断言恒真式已排除（WAVES⑧ 恒桩同源对照先验红；三阶段各有先验红读数）
- [x] 单文件检查盲区已排除（真调用 `Invoke-SplitTask` + 结构护栏）
- [x] 设计独有约束有测试（INV-3/INV-6）
- [x] 阻断性修正有测试（T1 乙闸、T4 失败传播）

---

## 4. 未覆盖 / 待办（E5 与诚实边界）

1. **真站实测（E5）**：甲1 三波真跑、甲2 两片依赖链真跑、波次间主控开销只记数（PERF-1）——需真站派发，离线夹具不判可行。
2. **`SPLIT_TRANSFER_FAIL` 未单测（E3）**：读码确认路径（日志缺 `TASK_DONE dir=` 或回收不全）。
3. **T9 未做**：`D:\RPC` `O-184` 台账状态、`docs/research/README.md` C 节、`graph-shard-dependency` 三文档状态回写；`D:\RPC` 三提交已推送 origin/main（`5bd3d009..74eb5726`）。
4. 乙提交的 `NEEDS-乙①②` 在甲1 提交后改为波次派发期望；乙期读数保留在 `8aee7616`。

---

## 5. 验收结论

**有条件通过**：本批离线夹具/门禁/结构护栏/文档全绿（41 项 = 39 通过 + 0 失败 + 2 待办）；真站实测（E5）与 T9 台账回写登记为待办，不伪装为已完成；条件满足后（真站 E5 实测 + T9 回写）转正式通过。`D:\RPC` 改动仅 `ops/station-bin/agent-cli.ps1`、`ops/station-bin/_fm_golden_test.ps1`、`spec/d6-agent-standard/dogfood-cards/needs-decl-probe.md` 三文件（三次提交 `8aee7616`/`1c848948`/`74eb5726`，已推送 origin/main `5bd3d009..74eb5726`）；未改 Orca 核心/插件运行时。

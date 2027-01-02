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
> **验收结论**: **有条件通过**（41 项：40 通过、0 失败、1 待办；条件 = 真站实测 E5（PERF-1）完成后转正式通过）
> **本文件角色**: Step 10 审计报告——ADD 四阶段、Iron Law、取证矩阵（RULE-6）
> **审查者声明**: 实施者 DeepSeek-V4.1-Flash 自查（RULE-4 已声明）；RULE-5 异基座复审见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。

---

## 1. 取证矩阵（RULE-6）

| 取证手段（等级）            | 覆盖项                                          | 结果                                                                                                                                                                                                                                                                                                     |
| --------------------------- | ----------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| D:\RPC 夹具真跑（E1，乙）   | FUNC-1/2/3、ERR-1/2、INV-1                      | 旧实现先验红 `FM_GOLDEN_TEST pass=836 fail=2`（NEEDS-乙①②）→ 新实现 `pass=838 fail=0`（`8aee7616`）                                                                                                                                                                                                      |
| D:\RPC 夹具真跑（E1，甲1）  | FUNC-2/4/5/6/7、API-1/2/3、INV-2/3/4/5、ERR-3/4 | 先验红 `pass=834 fail=20`（WAVES②③④⑤⑥⑦⑧⑨、O141-split⑩⑪⑫、NEEDS-甲1×3、NEEDS-乙①②）→ 绿 `pass=854 fail=0`（`1c848948`）                                                                                                                                                                                   |
| D:\RPC 夹具真跑（E1，甲2）  | FUNC-8/9/10、API-4、INV-6、ERR-5/6              | 先验红 `pass=856 fail=5`（XPORT①②③⑥ + T5 派生）→ 绿 `pass=861 fail=0`（`74eb5726`）                                                                                                                                                                                                                      |
| D:\RPC 门禁（E1）           | M5 门禁/语法/BOM/夹具                           | `py -3 ops/rpc_check.py --quick`：PASS · 绿灯 45 · 黄灯 2 · 红灯 0；`ps1-golden pass=863 fail=0`；`syntax` PASS（`.ps1-bom:22文件/0失败`）                                                                                                                                                               |
| D:\RPC 夹具补测（E1，收尾） | ERR-7、API-4                                    | `b32157f5`：XPORT⑦a（日志缺 `TASK_DONE dir=`）/⑦b（回收不全 pulled=1 expected=2）绿；`FM_GOLDEN_TEST pass=863 fail=0`；`rpc_check --quick` PASS（45 绿/2 黄/0 红）                                                                                                                                       |
| D:\RPC T9 回写（E1，收尾）  | M6、文档完整性                                  | `b32157f5`：`O-184` 转 ✅（`ledger-status` PASS：数据行 200/可机读 200/✅ 闭环 189/仍开着 11）；`graph-shard-dependency` DESIGN/IMPLEMENTATION `verified`、CHECKLIST `accepted`（48 项 44/0/4 有条件通过）；`docs/research/README.md` C 节补实施状态；`docs/INDEX.md` 重生成（345 篇，`doc-index` PASS） |
| 结构护栏（E1，AST/文本）    | API-1/2/3、INV-3/7                              | O141-split⑫：`Invoke-SplitTask` 调 `Get-SplitWaves -Edges $needChk.edges -ShardCount $shards.Count`、`Get-SplitDispatchPlan -Width`、无 `indeg` 就地实现、含 `$join['waves'] = @($wavesInfo.waves)`；O141-split⑨ 无字面 `% 3`                                                                            |
| 文档契约（E1）              | DOC-1~4                                         | 子集校验器 `check_spec_docs.py` 与 F 盘 `dc_validator --check-all` 读数见 REVIEW-R5-QWEN（提交前实跑）                                                                                                                                                                                                   |
| 代码回读（E3）              | SPLIT_WAVES_FAIL                                | 读码确认 `SPLIT_WAVES_FAIL` 路径存在但未单测（`SPLIT_TRANSFER_FAIL` 已由 XPORT⑦ 覆盖）                                                                                                                                                                                                                   |
| 真站实测（E5）              | PERF-1、G2/G3/G4 真站面                         | **未做**（需真站派发；离线夹具只证明判据与接线顺序）                                                                                                                                                                                                                                                     |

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

1. **真站实测（E5）**：甲1 三波真跑、甲2 两片依赖链真跑、波次间主控开销只记数（PERF-1）——需真站派发，离线夹具不判可行；**唯一待办**。
2. 已关闭：`SPLIT_TRANSFER_FAIL` 已补测（ERR-7，XPORT⑦a/⑦b，`b32157f5`）；T9 已落（`D:\RPC` `O-184` ✅、三文档 `verified`/`accepted`、`docs/research/README.md` C 节、`docs/INDEX.md` 重生成，`b32157f5`；已推送 origin/main）。
3. 乙提交的 `NEEDS-乙①②` 在甲1 提交后改为波次派发期望；乙期读数保留在 `8aee7616`。

---

## 5. 验收结论

**有条件通过**：本批离线夹具/门禁/结构护栏/文档全绿（41 项 = 40 通过 + 0 失败 + 1 待办）；真站实测（E5）登记为唯一待办，不伪装为已完成；条件满足后（真站 E5 实测）转正式通过。`D:\RPC` 改动：`ops/station-bin/agent-cli.ps1`、`ops/station-bin/_fm_golden_test.ps1`、`spec/d6-agent-standard/dogfood-cards/needs-decl-probe.md`、`spec/graph-shard-dependency/{DESIGN,IMPLEMENTATION,CHECKLIST}.md`、`spec/d6-agent-standard/OPEN-ISSUES.md`、`docs/research/README.md`、`docs/INDEX.md`（提交 `8aee7616`/`1c848948`/`74eb5726`/`b32157f5`，已推送 origin/main `5bd3d009..b32157f5`）；未改 Orca 核心/插件运行时。

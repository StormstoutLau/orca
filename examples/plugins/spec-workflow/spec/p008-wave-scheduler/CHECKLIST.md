---
id: p008-wave-scheduler-CHECKLIST
type: design
version: 1.0
status: accepted
date: 2027-01-02
depends: [p008-wave-scheduler-IMPLEMENTATION v1.0, p008-wave-scheduler-DESIGN v1.0]
upstream: null
---

# P-008 审查验收 Checklist：`needs=` 分波调度器（`D:\RPC` 侧）

> **Feature**: 按 DESIGN 乙 → 甲1 → 甲2 三期在 `D:\RPC` 落地 `needs=` 执行面（`8aee7616`/`1c848948`/`74eb5726`）
> **创建日期**: 2027-01-02
> **状态**: 已验收（**有条件通过**：41 项 = 40 通过、0 失败、1 待办；条件 = 真站实测 E5 完成后转正式通过）
> **Spec 步骤**: Step 7-8, 10
> **基于实施**: [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.0
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.1

---

## 1. 文档一致性验收（Step 8）

| 编号  | 检查项                                                                          | 状态 | 说明 / 证据                                              |
| ----- | ------------------------------------------------------------------------------- | ---- | -------------------------------------------------------- |
| DOC-1 | DESIGN 设计决策可追溯到 RESEARCH（S1/S2/边界）                                  | 通过 | DESIGN §0/§2 对应 RESEARCH §3.4 裁定结果行与 U-3-S1/S2/B |
| DOC-2 | DESIGN 模块/接口/不变式在 IMPLEMENTATION 有对应                                 | 通过 | DESIGN §3/§4/§6 ↔ IMPLEMENTATION §1/§2/§4                |
| DOC-3 | IMPLEMENTATION 功能点在 CHECKLIST 有验收项                                      | 通过 | FUNC-1~10、API-1~4、INV-1~8、ERR-1~7 覆盖 §1~§3          |
| DOC-4 | 术语一致（`needs=`/波次/`width_max`/`SPLIT_SKIPPED`/`SPLIT_NEEDS_UNSUPPORTED`） | 通过 | 四文档与 `D:\RPC` DESIGN/IMPLEMENTATION/CHECKLIST 同名   |

---

## 2. 功能验收

| 编号    | 验收项                                                                                                                             | 状态 | 证据                                                                                                                                 |
| ------- | ---------------------------------------------------------------------------------------------------------------------------------- | ---- | ------------------------------------------------------------------------------------------------------------------------------------ |
| FUNC-1  | 乙期带 `needs` 响亮拒绝（exit 2、`SPLIT_NEEDS_UNSUPPORTED`、零子进程）                                                             | 通过 | `8aee7616`：先验红 `pass=836 fail=2` → 绿 `pass=838 fail=0`（NEEDS-乙①②）；甲1 起改为波次派发（先验红 `fail=20` 含 NEEDS-乙①② → 绿） |
| FUNC-2  | 空 `needs=` 视作未声明（不拒、走无 needs 原路）                                                                                    | 通过 | NEEDS-乙③（PASS，派发 2 片）                                                                                                         |
| FUNC-3  | 坏声明（悬空）先报 `SPLIT_NEEDS_FAIL`（非 UNSUPPORTED）、零子进程                                                                  | 通过 | NEEDS-乙④（PASS）                                                                                                                    |
| FUNC-4  | `Get-SplitWaves` 纯函数：无边/链/菱形/多入边/越界/0 片/环/确定性/单节点                                                            | 通过 | WAVES①–⑩（含 ⑧ 恒桩先验红同源对照）全 PASS                                                                                           |
| FUNC-5  | 串行链 4 片（宽度 1）不再 `SPLIT_INFEASIBLE`，波次 `[[1],[2],[3],[4]]`                                                             | 通过 | O141-split⑩（PASS，派发 4 片按序）                                                                                                   |
| FUNC-6  | 单波宽度 4 > 容量 3 ⇒ exit 18 且日志含 `wave #1 width 4`、零子进程                                                                 | 通过 | O141-split⑪（PASS）                                                                                                                  |
| FUNC-7  | 失败传播：片 1 rc=1 ⇒ 片 2/3 不派发、`SPLIT_SKIPPED`、整体 rc=1、join `skipped_count=2`/`status=skipped`、merged 占位 `rc=SKIPPED` | 通过 | NEEDS-甲1（3 条断言 PASS）                                                                                                           |
| FUNC-8  | 甲2 上游零产物 ⇒ `SPLIT_PRODUCT_MISSING`、中止后续波次                                                                             | 通过 | XPORT①（PASS，仅派发 shard 1）                                                                                                       |
| FUNC-9  | 甲2 摘要不符 ⇒ `SPLIT_DIGEST_MISMATCH`、中止                                                                                       | 通过 | XPORT②（PASS，仅派发 shard 1）                                                                                                       |
| FUNC-10 | 甲2 正常回收 + `--Attach` 注入 + T5 派生 + 无 manifest/无 needs 零变化 + 跨站路径                                                  | 通过 | XPORT③（3 断言）/④/⑤/⑥ 全 PASS                                                                                                       |

---

## 3. 接口验收

| 编号  | 验收项                                                                                                                        | 状态 | 证据                                                        |
| ----- | ----------------------------------------------------------------------------------------------------------------------------- | ---- | ----------------------------------------------------------- |
| API-1 | `Get-SplitWaves` 参数 `-Edges`/`-ShardCount`，返回 `ok/waves/width_max/reasons`                                               | 通过 | `agent-cli.ps1` 函数定义；WAVES①–⑩ 真调用                   |
| API-2 | `Get-SplitDispatchPlan` 参数 `-Width`，`-ShardCount` 已删除，夹具同步                                                         | 通过 | `agent-cli.ps1` 函数定义；O141-split①–⑧ 改 `-Width` 全 PASS |
| API-3 | `join.json` 含 `waves/width_max/skipped/skipped_count`，`needs_graph` 标注保留                                                | 通过 | NEEDS-甲1 join.json 断言；结构断言 O141-split⑫              |
| API-4 | 日志行固定（`SPLIT_NEEDS_UNSUPPORTED`/`SPLIT_SKIPPED`/`SPLIT_PRODUCT_MISSING`/`SPLIT_DIGEST_MISMATCH`/`SPLIT_TRANSFER_FAIL`） | 通过 | 夹具断言命中五类（NEEDS-乙①②/NEEDS-甲1/XPORT①②/XPORT⑦a/⑦b） |

---

## 4. 不变式验收

| 编号  | 不变式                                | 状态 | 验证方法                                                                           |
| ----- | ------------------------------------- | ---- | ---------------------------------------------------------------------------------- |
| INV-1 | 坏声明先于一切副作用                  | 通过 | NEEDS-乙④：`SPLIT_NEEDS_FAIL` + `SplitSpawnLog.Count=0`                            |
| INV-2 | 零声明零变化                          | 通过 | NEEDS-乙③、XPORT⑤ 与既有 O141-split①–⑨/NEEDS①–⑮ 全绿                               |
| INV-3 | 唯一计算点（波次 = `Get-SplitWaves`） | 通过 | O141-split⑫ 结构断言：`Invoke-SplitTask` 调 `Get-SplitWaves` 且无 `indeg` 就地实现 |
| INV-4 | 并发是闸门不是准入                    | 通过 | O141-split⑩（宽度 1 通过）与 ⑪（宽度 4 拒绝）                                      |
| INV-5 | 上游失败不被空输入遮掩                | 通过 | NEEDS-甲1：下游不派发、仅派发 shard 1                                              |
| INV-6 | 产物只搬声明件                        | 通过 | XPORT③：attach 目录仅含 manifest 声明的 `shard-written.txt`                        |
| INV-7 | 不新增常驻件/退出码                   | 通过 | 改动仅 `agent-cli.ps1`/`_fm_golden_test.ps1`/探针卡；失败沿用 1、容量 18           |
| INV-8 | 文档不引行号（D:\RPC spec/注释）      | 通过 | 新增注释与文档用函数名定位（`Get-SplitWaves`/`Invoke-SplitTask`）                  |

---

## 5. 错误处理验收

| 编号  | 场景                                                   | 状态 | 证据                                                                                  |
| ----- | ------------------------------------------------------ | ---- | ------------------------------------------------------------------------------------- |
| ERR-1 | 悬空/歧义/自指/环 ⇒ `SPLIT_NEEDS_FAIL` exit 2 零子进程 | 通过 | NEEDS-乙④；既有 NEEDS⑧–⑪                                                              |
| ERR-2 | 乙期带 `needs` ⇒ `SPLIT_NEEDS_UNSUPPORTED` exit 2      | 通过 | NEEDS-乙①②（`8aee7616` 读数）                                                         |
| ERR-3 | 宽度超容量 ⇒ exit 18                                   | 通过 | O141-split⑪                                                                           |
| ERR-4 | 上游失败 ⇒ `SPLIT_SKIPPED` + 整体 rc=1                 | 通过 | NEEDS-甲1                                                                             |
| ERR-5 | 上游零产物 ⇒ `SPLIT_PRODUCT_MISSING`                   | 通过 | XPORT①                                                                                |
| ERR-6 | 摘要不符 ⇒ `SPLIT_DIGEST_MISMATCH`                     | 通过 | XPORT②                                                                                |
| ERR-7 | 回收/注入通道失败 ⇒ `SPLIT_TRANSFER_FAIL`              | 通过 | XPORT⑦a（日志缺 `TASK_DONE dir=`）/⑦b（回收不全 pulled=1 expected=2）绿（`b32157f5`） |

---

## 6. 性能

| 编号   | 项                                                 | 状态 | 证据                                      |
| ------ | -------------------------------------------------- | ---- | ----------------------------------------- |
| PERF-1 | 真站甲1/甲2 真跑与波次间主控开销（只记数不设阈值） | 待办 | E5 未实测（需真站派发；离线夹具不判可行） |

---

## 7. 兼容性

| 编号     | 项                              | 状态 | 证据                                                                 |
| -------- | ------------------------------- | ---- | -------------------------------------------------------------------- |
| COMPAT-1 | Windows PowerShell 5.1 夹具真跑 | 通过 | `FM_GOLDEN_TEST pass=863 fail=0`                                     |
| COMPAT-2 | UTF-8 BOM（`ps1-bom` 门禁）     | 通过 | `agent-cli.ps1` 头三字节 `EF BB BF`；`rpc_check --quick` syntax PASS |
| COMPAT-3 | 无新增依赖 / 不改 Orca 运行时   | 通过 | 仅 `D:\RPC` 三文件；未改 `src/` 与插件 `impl/`                       |

---

## 8. ADD 审计（Step 10）

| 编号  | 项                   | 状态 | 说明                                                                                          |
| ----- | -------------------- | ---- | --------------------------------------------------------------------------------------------- |
| ADD-1 | 断言恒真式已排除     | 通过 | WAVES⑧ 恒单波桩同源对照先验红；每组至少 1 条反例（乙/甲1/甲2 先验红读数见 IMPLEMENTATION §4） |
| ADD-2 | 单文件检查盲区已排除 | 通过 | 真调用 `Invoke-SplitTask` + 结构护栏（O141-split⑫/⑨）                                         |
| ADD-3 | 设计独有约束有测试   | 通过 | INV-3（唯一计算点）、INV-6（只搬声明件）                                                      |
| ADD-4 | 阻断性修正有测试     | 通过 | T1 乙闸（NEEDS-乙①–④）、T4 失败传播（NEEDS-甲1）                                              |

---

## 9. 未覆盖 / 待办

- **真站实测（E5）**：甲1 三波真跑、甲2 两片依赖链真跑、波次间开销只记数（PERF-1）——唯一待办。
- 已关闭：`SPLIT_TRANSFER_FAIL` 已补测（ERR-7，XPORT⑦a/⑦b，`b32157f5`）；T9 已落（`D:\RPC` `O-184` ✅、三文档 `verified`/`accepted`、`docs/research/README.md` C 节、`docs/INDEX.md` 重生成，`b32157f5`；已推送 origin/main）。
- **甲1 起 `NEEDS-乙①②` 期望已改为波次派发**（乙读数保留在 `8aee7616`）。

---

## 10. 验收统计

### 10.1 验收统计

| 类别       | 总数 | 通过 | 失败 | 待办 |
| ---------- | ---- | ---- | ---- | ---- |
| 文档一致性 | 4    | 4    | 0    | 0    |
| 功能       | 10   | 10   | 0    | 0    |
| 接口       | 4    | 4    | 0    | 0    |
| 不变式     | 8    | 8    | 0    | 0    |
| 错误处理   | 7    | 7    | 0    | 0    |
| 性能       | 1    | 0    | 0    | 1    |
| 兼容性     | 3    | 3    | 0    | 0    |
| ADD 审计   | 4    | 4    | 0    | 0    |
| **总计**   | 41   | 40   | 0    | 1    |

### 10.2 验收决定

- [ ] 验收通过
- [x] 有条件通过：离线夹具/门禁/文档全绿（40/0/1）；条件 = 真站实测 E5（PERF-1）完成后转正式通过（T9 回写与 `D:\RPC` 推送已于 2027-01-02 完成）
- [ ] 验收失败

### 10.3 签字

| 角色   | 签字                               | 日期       |
| ------ | ---------------------------------- | ---------- |
| 实施者 | DeepSeek-V4.1-Flash                | 2027-01-02 |
| 审查者 | RULE-5 异基座（见 REVIEW-R5-QWEN） | 2027-01-02 |

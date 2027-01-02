---
id: p008-wave-scheduler-IMPLEMENTATION
type: design
version: 1.0
status: verified
date: 2027-01-02
depends: 'SPEC-PROCESS v1.8.2, p008-wave-scheduler-DESIGN v1.0'
upstream: null
---

# P-008 实施：`needs=` 分波调度器（跨仓实施：`D:\RPC` 侧）

> **Feature**: 按 DESIGN 的乙 → 甲1 → 甲2 三期在 `D:\RPC` 落地片间依赖执行，每期一提交且门禁绿
> **创建日期**: 2027-01-02
> **状态**: verified（Step 5-6 实施文档与 Review；实现见 `D:\RPC` 提交 `8aee7616`/`1c848948`/`74eb5726`）
> **Spec 步骤**: Step 5-6
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.1
> **验收门**: [CHECKLIST.md](./CHECKLIST.md)
> 外部复用: N/A（指**无外部库/外部方案复用**；纯 `D:\RPC` 仓内实现，仓内复用既有内部函数 `Invoke-EvmStatePull`/`--Attach`/`Start-Process` 等路径不属外部复用）

---

## 0. 前置条件（已满足）

1. **用户批复** DESIGN §1.3 的 S1（`needs` = 数据依赖）与 S2（固定 `all_success`）及边界优先 `D:\RPC` 侧（2027-01-02，RESEARCH §3.4）。
2. `D:\RPC` 工作树已提交干净（HEAD `5bd3d009`，用户 2027-01-02 确认）；U-3-W 关闭（隔离策略 = 等待干净后单线提交）。
3. 每期先验红 → 实现 → 复跑转绿，再提交。

---

## 1. 实施范围（交付物，映射 DESIGN §3）

| 编号 | 交付                                                                      | 落点                                                      | 期      | 状态                                                                                            |
| ---- | ------------------------------------------------------------------------- | --------------------------------------------------------- | ------- | ----------------------------------------------------------------------------------------------- |
| T1   | `SPLIT_NEEDS_UNSUPPORTED` 闸（有 `needs` ⇒ exit 2，零子进程）             | `D:\RPC\ops\station-bin\agent-cli.ps1` `Invoke-SplitTask` | 乙      | 已落（`8aee7616`；甲1 起由波次派发取代）                                                        |
| T2   | `Get-SplitWaves`（Kahn 分层 + `width_max` + `ok/reasons`）                | 同上                                                      | 甲1     | 已落（`1c848948`）                                                                              |
| T3   | `Get-SplitDispatchPlan` 参数 `-ShardCount` → `-Width`                     | 同上                                                      | 甲1     | 已落（`1c848948`）                                                                              |
| T4   | `Invoke-SplitTask` 逐波派发 + `SPLIT_SKIPPED` 失败传播                    | 同上                                                      | 甲1     | 已落（`1c848948`）                                                                              |
| T5   | 子卡 front-matter 派生 `evidence-manifest`（仅主卡声明且该片带 `needs`）  | 同上（子卡生成段）                                        | 甲2     | 已落（`74eb5726`）                                                                              |
| T6   | 波末回收（`Invoke-EvmStatePull`）+ 依赖片 `--Attach` 注入 + digest 比对   | 同上                                                      | 甲2     | 已落（`74eb5726`）                                                                              |
| T7   | `join.json` 增 `waves`/`width_max`/`skipped[]`/`skipped_count`            | 同上（合并段）                                            | 甲1/甲2 | 已落（`1c848948`/`74eb5726`）                                                                   |
| T8   | 夹具：`O141-split⑩–⑫`、`NEEDS-乙①–④`、`WAVES①–⑩`、`NEEDS-甲1`、`XPORT①–⑥` | `D:\RPC\ops\station-bin\_fm_golden_test.ps1`              | 三期    | 已落（三提交内）                                                                                |
| T9   | `D:\RPC` 台账与索引回写（`O-184` 状态、`docs/research/README.md` C 节）   | `D:\RPC`                                                  | 收尾    | 已落（`b32157f5`：O-184 ✅、三文档 `verified`/`accepted`、README 索引、`docs/INDEX.md` 重生成） |

---

## 2. 接口与实现落点（与 DESIGN §4/§5 一致）

### 2.1 `Get-SplitWaves`（`agent-cli.ps1`，新增纯函数）

- 签名：`Get-SplitWaves -Edges <edges> -ShardCount <n>` → `@{ ok; waves; width_max; reasons }`。
- 边语义：`from` = 依赖方（下游），`to_idx` = 被依赖方（上游）；邻接表 `上游 → 下游`，入度 = 未满足上游数；Kahn 分层，无边的片落第 1 波。
- fail-closed：`ShardCount<=0`、边越界、有环 ⇒ `ok=$false` 且 `reasons` 非空。
- 唯一计算点：`Invoke-SplitTask` 只调用本函数（结构护栏 O141-split⑫ 断言无 `indeg` 就地实现）。

### 2.2 `Get-SplitDispatchPlan`（改参数语义）

- 签名：`Get-SplitDispatchPlan -Width <w> -StationPool <pool> -LegsPerStation <n>`；`ok = (pool>0) and (Width <= capacity)`；`capacity = pool.Count * LegsPerStation`。
- 旧参数 `-ShardCount` 已删除；既有夹具 `O141-split①–⑧` 同步改为 `-Width`。

### 2.3 `Invoke-SplitTask` 行为

- 乙期（`8aee7616`）：`Resolve-SplitNeeds` 通过后、model 解析前，`n_with_needs > 0` ⇒ 打印 `SPLIT_NEEDS_UNSUPPORTED: 本版不支持依赖执行（乙）—— card 含 needs=（N 片声明）；未派发任何子进程 [exit 2]` 并 `return 2`。
- 甲1（`1c848948`）：移除乙闸；`$wavesInfo = Get-SplitWaves -Edges $needChk.edges -ShardCount $shards.Count`；失败 ⇒ `SPLIT_WAVES_FAIL` exit 2。容量按 `width_max` 检查，超限 ⇒ `SPLIT_INFEASIBLE: wave #k width W > split capacity C … [exit 18]`（零子进程）。
- 波次循环：每波 `Get-SplitDispatchPlan -Width $wave.Count` 得站分配（波内 round-robin）；波末 `WaitForExit` 后按 rc 收结果；上游失败/被跳过 ⇒ 下游不派发并打 `SPLIT_SKIPPED shard=j needs=<subject> upstream=shard=i rc=<n>`；被跳过片记 `rc='SKIPPED'`（merged 写占位行 `===== shard j (skipped) rc=SKIPPED =====`）。
- `join.json`：`waves`、`width_max`、`skipped`、`skipped_count`；有 skipped 且 `status=='ok'` ⇒ 改 `status='skipped'`；`needs_graph`「派生非真值」标注保留。
- 甲2（`74eb5726`）：子卡 front-matter 仅当主卡有 `evidence-manifest` 且该片 `needs` 非空时派生 manifest（无 `needs` 子卡逐字不变）；波末对每片（主卡有 manifest 时）解析 `TASK_DONE dir=… exit=` 定位片 runDir，调 `Invoke-EvmStatePull -Subjects <主卡 manifest subjects> -RunDir <片 runDir> -WorkRoot "$Script:WORKSPACE_ROOT/$proj" -HostName <站>` 回收；上游零产物 ⇒ `SPLIT_PRODUCT_MISSING: shard=i 声明 <subject> 但回收 0 件`；回收不全/缺 runDir ⇒ `SPLIT_TRANSFER_FAIL`；digest 显式 `sha256:<64hex>` 不符或未知格式 ⇒ `SPLIT_DIGEST_MISMATCH: shard=i <path> expected=… actual=…`；`digest: sha256`（仅算法名）不比期望值、不误报；上述失败中止后续波次（剩余片记 skipped，整体 rc=1）。依赖片派发前把上游 runDir 声明件拷到 `split-<cid>/attach/shard<i>/` 并以 `--Attach` 注入。

### 2.4 digest 判定口径（实现补充，DESIGN §5 细化）

- `digest` 为空 ⇒ 不校验。
- `digest: sha256`（仅算法名）⇒ 视为「只声明算法」：计算 sha256 但不比期望值（不误报）。
- `digest: sha256:<64hex>` ⇒ 比对实际 sha256，不符 ⇒ `SPLIT_DIGEST_MISMATCH`。
- 其它非空取值 ⇒ fail-closed 记 `SPLIT_DIGEST_MISMATCH`。

---

## 3. 错误处理（实现落点）

| 场景                        | 日志行                                                          | 退出/行为             | 覆盖                                          |
| --------------------------- | --------------------------------------------------------------- | --------------------- | --------------------------------------------- |
| 坏声明（悬空/歧义/自指/环） | `SPLIT_NEEDS_FAIL`                                              | exit 2，零子进程      | NEEDS-乙④ / 既有 NEEDS⑧–⑪                     |
| 乙期带 `needs`              | `SPLIT_NEEDS_UNSUPPORTED`                                       | exit 2，零子进程      | NEEDS-乙①②（乙提交）；甲1 起改为波次派发      |
| 波次计算失败                | `SPLIT_WAVES_FAIL`                                              | exit 2，零子进程      | 读码 E3（正常路径由 Resolve-SplitNeeds 先拦） |
| 单波宽度 > 容量             | `SPLIT_INFEASIBLE: wave #k width W > …`                         | exit 18，零子进程     | O141-split⑪                                   |
| 上游 rc≠0                   | `SPLIT_SKIPPED shard=j needs=<subject> upstream=shard=i rc=<n>` | 下游不派发，整体 rc=1 | NEEDS-甲1                                     |
| 上游零产物                  | `SPLIT_PRODUCT_MISSING: shard=i 声明 <subject> 但回收 0 件`     | 中止后续波次，rc=1    | XPORT①                                        |
| 摘要不符                    | `SPLIT_DIGEST_MISMATCH: shard=i <path> expected=… actual=…`     | 中止后续波次，rc=1    | XPORT②                                        |
| 回收/注入通道失败           | `SPLIT_TRANSFER_FAIL: …`                                        | 中止后续波次，rc=1    | XPORT⑦a/⑦b（`b32157f5`）                      |

---

## 4. 测试与 TDD 读数（先验红 → 绿，E1）

| 期               | 提交       | 先验红（旧实现）                                                                                       | 绿（新实现）                       | 门禁                                        |
| ---------------- | ---------- | ------------------------------------------------------------------------------------------------------ | ---------------------------------- | ------------------------------------------- |
| 乙               | `8aee7616` | `FM_GOLDEN_TEST pass=836 fail=2`（NEEDS-乙①/②：旧实现 rc=0 派发 2/3 片，无 `SPLIT_NEEDS_UNSUPPORTED`） | `pass=838 fail=0`                  | `rpc_check --quick` PASS（45 绿/2 黄/0 红） |
| 甲1              | `1c848948` | `pass=834 fail=20`（WAVES②③④⑤⑥⑦⑧⑨、O141-split⑩⑪⑫、NEEDS-甲1×3、NEEDS-乙①②）                            | `pass=854 fail=0`                  | `rpc_check --quick` PASS                    |
| 甲2              | `74eb5726` | `pass=856 fail=5`（XPORT①②③⑥ + T5 派生）                                                               | `pass=861 fail=0`                  | `rpc_check --quick` PASS                    |
| 收尾（T9+ERR-7） | `b32157f5` | —（补测既有 `SPLIT_TRANSFER_FAIL` 路径，无生产代码改动）                                               | `pass=863 fail=0`（XPORT⑦a/⑦b 绿） | `rpc_check --quick` PASS（45/2/0）          |

- 夹具组：`NEEDS-乙①–④`（乙：拒/空/坏声明；甲1 起①②改为波次派发期望）、`WAVES①–⑩`（含 ⑧ 恒桩先验红同源对照）、`O141-split①–⑧`（改 `-Width`）、`O141-split⑩–⑫`、`NEEDS-甲1`（失败传播 + join.json + merged 占位）、`XPORT①–⑥`（含 T5 派生、跨站路径）、`XPORT⑦a/⑦b`（`SPLIT_TRANSFER_FAIL` 补测，`b32157f5`）。
- 夹具实现方式：真调用 `Invoke-SplitTask` + 最小桩（`Start-Process` 记录调用并可控 rc、`Resolve-Model`/`Get-BackendEgress`/`Get-SensitivityBackendReject`、`Invoke-EvmStatePull`）；纯函数 `Get-SplitWaves`/`Get-SplitDispatchPlan`/`Resolve-SplitNeeds` 真调用。
- 阶段注记：乙提交的 `NEEDS-乙①②`（rc=2 + `SPLIT_NEEDS_UNSUPPORTED`）读数在 `8aee7616` 成立；甲1 提交按「带 needs 按波次派发」更新其期望并记录先验红（旧 乙实现返回 2 ⇒ 红）。

---

## 5. 兼容性 / 边界

- Windows PowerShell 5.1：夹具真跑通过；`agent-cli.ps1`/`_fm_golden_test.ps1` 保持 UTF-8 BOM（`ps1-bom` 门禁 PASS）。
- 无 `needs` 卡零变化：`NEEDS-乙③`（空 `needs=` 视作未声明）、`XPORT⑤`（无 needs 不派生 manifest/不注入）与既有 `O141-split①–⑨`、`NEEDS①–⑮` 全绿。
- 不改 Orca 核心/插件；不改 `Resolve-SplitJoin` 判定核与 round-robin 选路；无新 daemon/退出码（整体失败沿用 1）。

---

## 6. 风险与已知限制

- **真站实测未做（E5）**：跨站搬运时延/失败形态、波次墙钟收益、层宽上界未实测；离线夹具只证明判据与接线顺序。
- **`SPLIT_TRANSFER_FAIL` 已补测**：XPORT⑦a（日志缺 `TASK_DONE dir=`）/⑦b（回收不全 pulled=1 expected=2）绿（`b32157f5`；补测既有路径，无生产代码改动）。
- **T9 已落**：`D:\RPC` `O-184` 转 ✅、`docs/research/README.md` C 节补实施状态、`graph-shard-dependency` DESIGN/IMPLEMENTATION `verified` / CHECKLIST `accepted`（48 项 44/0/4 有条件通过）、`docs/INDEX.md` 重生成（`b32157f5`）。
- `D:\RPC` 提交已推送 `origin/main`（`5bd3d009..74eb5726` 三提交 + `b32157f5` T9/ERR-7；`rpc_check --quick` PASS 45 绿/2 黄/0 红；`FM_GOLDEN_TEST pass=863 fail=0`）。

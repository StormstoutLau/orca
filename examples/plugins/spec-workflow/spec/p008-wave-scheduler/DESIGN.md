---
id: p008-wave-scheduler-DESIGN
type: design
version: 1.0
status: verified
date: 2027-01-02
depends: 'SPEC-PROCESS v1.8.2, p008-wave-scheduler-RESEARCH v1.1'
upstream: null
---

# P-008 设计：`needs=` 分波调度器（跨仓实施：`D:\RPC` 侧）

> **Feature**: `needs=` 片间依赖从观测面推进到执行面（乙 fail-closed → 甲1 波次 → 甲2 产物搬运），实施落 `D:\RPC` 侧
> **创建日期**: 2027-01-02
> **状态**: verified（Step 3-4 设计 + Review；RULE-5 复审见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)；Step 5+ 待实施期）
> **Spec 步骤**: Step 3-4
> **批次判档**: T1 完整管线（改 `D:\RPC` 派发与产物搬运；跨仓执行，Orca 侧零运行时改动）
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.1
> **设计基线**: `D:\RPC\spec\graph-shard-dependency\DESIGN.md` v1.0（status draft；同目录 `IMPLEMENTATION.md` / `CHECKLIST.md`）
> **规范权威**: `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2 + `D:\orca-main\AGENTS.md` + [`ENGINEERING_STANDARDS.md`](../../ENGINEERING_STANDARDS.md)
> **回退点**: 删除本批 DESIGN 及后续文档；还原 P-006/P-003/DEVLOG 回写；实施期 `D:\RPC` 回退见 §8

---

## 0. 批前定义与用户裁定

| 项       | 内容                                                                                                                                                                                                                                                     |
| -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 用户裁定 | **2027-01-02 批复**：S1 `needs=` = 数据依赖（撤销 2026-10-16「对执行零影响」旧口径）；S2 失败传播固定 `all_success`；**P-008 实施边界优先 `D:\RPC` 侧**（Orca 侧兜底不实施）                                                                             |
| 设计基线 | `D:\RPC\spec\graph-shard-dependency\{DESIGN,IMPLEMENTATION,CHECKLIST}.md`（2026-10-31，status draft）；本设计采用其目标 G1-G5、分期 乙→甲1→甲2、交付 T1-T9、接口、错误与不变式，并补充**跨仓执行与验收计划**                                             |
| 核心目标 | 按「乙（fail-closed 拒执行）→甲1（Kahn 波次 + 层宽判据 + 失败跳过）→甲2（片产物回收/注入 + digest 校验）」三期落地；每期一提交且门禁绿；甲1 单独不得报「依赖边已可执行」                                                                                 |
| 非目标   | 不改 Orca 核心 `src/` 与插件 `impl/` 代码；不做 Orca 侧分波调度兜底；不改 `D:\RPC` 的 `Resolve-SplitJoin` 判定核；不做 `after=` 仅排序边；不做可配置失败传播（`all_done`）；不引入 daemon/中心库（ADR-0004）；不改 `D:\RPC` 直至 §7.2 工作树隔离策略确认 |

---

## 1. 目标（G1-G5，沿用设计基线）

| #   | 目标                                                       | 判据（可机判）                                                     |
| --- | ---------------------------------------------------------- | ------------------------------------------------------------------ |
| G1  | **乙·响亮拒绝**：带 `needs=` 的 `split` 在派发前被拒       | 退出码 2，日志含 `SPLIT_NEEDS_UNSUPPORTED`，**零 `Start-Process`** |
| G2  | **甲1·波次派发**：边决定先后，容量判据改为**单层最大宽度** | 三层串行链（宽度 1）不再 `SPLIT_INFEASIBLE`；宽度超容量才 exit 18  |
| G3  | **甲1·失败传播**：上游非 0 ⇒ 依赖它的片不派发且响亮报告    | 日志含 `SPLIT_SKIPPED`；整体退出码非 0（沿用既有 1，不新增码）     |
| G4  | **甲2·产物搬运**：依赖片真拿到上游产物                     | 依赖片 runDir / `.attach/` 出现上游件；缺失或摘要不符 ⇒ 响亮失败   |
| G5  | **零声明零变化**：不带 `needs` 的 `split` 行为逐字不变     | 既有 `O141-split①–⑨`、`NEEDS①–⑮` 夹具全绿，派发序与日志不变        |

---

## 2. 设计决策（ADR-0010 三问 + 方案对比）

### 2.1 ADR-0010 三问

1. **放哪层？** 实施落 `D:\RPC`（`ops/station-bin/agent-cli.ps1` 单文件改动 + `_fm_golden_test.ps1` 夹具 + `D:\RPC\spec\graph-shard-dependency` 文档回写）；Orca 侧仅 Layer-0 批次文档与证据登记（零运行时/零插件改动）。
2. **激活条件？** 已触发：用户 2027-01-02 批复 S1/S2 且边界优先 `D:\RPC` 侧（RESEARCH §3.4）。无其它触发条件。
3. **未激活副作用 = 0？** 不改 Orca 运行时/插件/主仓代码；`D:\RPC` 改动仅在实施期落盘，且须先满足 §7.2 工作树隔离。

### 2.2 方案对比

| 方案                                   | 结论         | 理由                                                                                    |
| -------------------------------------- | ------------ | --------------------------------------------------------------------------------------- |
| 丙：维持观测                           | 否决         | 有边不排序 = 假图；`O-184` 仍开启                                                       |
| 乙：仅 fail-closed 拒执行              | 采纳（首期） | 零执行风险；把「声明了却忽略」变响亮拒绝；依赖暂不可用但如实拒绝                        |
| 甲1：仅 Kahn 波次 + 层宽 + 失败跳过    | 采纳（次期） | 无产物通道时只是「顺序剧场」，**不得**报成「依赖边已可执行」                            |
| 甲2：片产物回收/注入 + digest 校验     | 采纳（末刀） | 唯一让依赖真正成立的一刀；跨站搬运未实测（E5）须真站验证                                |
| 甲1+甲2 一次到位 / 乙+甲1+甲2 一次到位 | 否决         | 跨站搬运未实测，与排序改动混在一次提交 ⇒ 失败时无法定位是哪一刀；基线要求每期一提交且绿 |
| Orca 侧分波调度兜底                    | 否决         | 用户裁定边界优先 `D:\RPC` 侧；重复造轮子且仍缺跨站搬运通道                              |
| 外部 DAG 框架（Airflow/Argo 等）       | 否决         | 违反 ADR-0004（零 daemon/中心库）；三站无共享存储                                       |

### 2.3 决策

采用设计基线的 **乙 → 甲1 → 甲2** 三期分期，实施落 `D:\RPC` 侧；本批以 `D:\RPC\spec\graph-shard-dependency` 为设计/实施/验收基线文档，本 DESIGN 负责裁定记录、跨仓执行与验收计划、工作树隔离与回退。

---

## 3. 模块与落点（映射设计基线 T1-T9）

| 编号 | 交付                                                                     | 落点（`D:\RPC`）                                   | 期      | 对应目标                                    |
| ---- | ------------------------------------------------------------------------ | -------------------------------------------------- | ------- | ------------------------------------------- |
| T1   | `SPLIT_NEEDS_UNSUPPORTED` 闸（有 `needs` ⇒ exit 2，零子进程）            | `ops/station-bin/agent-cli.ps1` `Invoke-SplitTask` | 乙      | G1                                          |
| T2   | 纯函数 `Get-SplitWaves`（Kahn 分层 + `width_max` + `ok/reasons`）        | 同上                                               | 甲1     | G2                                          |
| T3   | `Get-SplitDispatchPlan` 参数改义（`-ShardCount` → `-Width`）             | 同上                                               | 甲1     | G2                                          |
| T4   | `Invoke-SplitTask` 波次派发 + `SPLIT_SKIPPED` 失败传播                   | 同上                                               | 甲1     | G2/G3                                       |
| T5   | 子卡 front-matter 派生 `evidence-manifest`（仅主卡声明且该卡带 `needs`） | 同上（子卡生成段）                                 | 甲2     | G4（T5 为 T6 前置；无派生则无声明件可回收） |
| T6   | 波末回收（`Invoke-EvmStatePull`）+ 依赖片 `--Attach` 注入 + 摘要比对     | 同上（修改 + 复用）                                | 甲2     | G4                                          |
| T7   | `join.json` 增 `waves` / `width_max` / `skipped[]` / `skipped_count`     | 同上（合并段）                                     | 甲1/甲2 | G2/G3/G4                                    |
| T8   | 夹具：`O141-split⑩–⑫`、`NEEDS-乙①–④`、`WAVES①–⑩`、`XPORT①–⑥`             | `ops/station-bin/_fm_golden_test.ps1`              | 三期    | G1-G5                                       |
| T9   | 台账与索引回写（`O-184` 状态、`docs/research/README.md` C 节）           | `D:\RPC\spec\d6-agent-standard\OPEN-ISSUES.md` 等  | 收尾    | —                                           |

---

## 4. 接口与数据结构（沿用设计基线 §4/§6）

### 4.1 `Get-SplitWaves`（新增纯函数）

```powershell
function Get-SplitWaves {
    param([object[]]$Edges, [int]$ShardCount)
    # 输出 @{ ok; waves; width_max; reasons }
    # 边引用越界 / ShardCount<=0 ⇒ ok=$false（fail-closed）；无边片落第 1 波
}
```

约束：**唯一**波次计算点；`Invoke-SplitTask` 不得就地再算一遍。

### 4.2 `Get-SplitDispatchPlan`（改参数语义）

```powershell
function Get-SplitDispatchPlan {
    param([int]$Width, [string[]]$StationPool, [int]$LegsPerStation)
    # ok = (Width <= StationPool.Count * LegsPerStation)；旧 -ShardCount 删除（夹具同步改）
}
```

### 4.3 `Invoke-SplitTask` 行为契约

| 输入               | 行为                                                          |
| ------------------ | ------------------------------------------------------------- |
| 无 `needs`         | 逐字沿用现状：一次派发、round-robin、`merged-output.txt` 拼接 |
| 有 `needs`（乙）   | `SPLIT_NEEDS_UNSUPPORTED` exit 2，零子进程                    |
| 有 `needs`（甲1+） | 按 `waves` 逐波派发；宽度判据；失败传播（`SPLIT_SKIPPED`）    |
| 有 `needs`（甲2+） | 同上 + 波末回收 + `--Attach` 注入 + digest 比对               |

### 4.4 `join.json` 扩展

```json
{
  "needs_graph": { "note": "派生非真值（机械由卡面 decompose: 重算）", "edges": [] },
  "waves": [[1], [2], [3]],
  "width_max": 1,
  "skipped": [],
  "skipped_count": 0
}
```

`needs_graph` 的「派生非真值」标注保留；`waves` 同样由卡面重算，不是第二个定义点。

---

## 5. 错误处理（全部不静默）

| 错误场景          | 处理方式                               | 用户可见信息                                                  |
| ----------------- | -------------------------------------- | ------------------------------------------------------------- |
| 悬空/歧义/自指/环 | 维持现状：`exit 2`，早于模型解析与派发 | `SPLIT_NEEDS_FAIL: … [exit 2] · 未派发任何子进程`             |
| 乙：带 `needs`    | `exit 2`，零子进程                     | `SPLIT_NEEDS_UNSUPPORTED: 本版不支持依赖执行（乙）… [exit 2]` |
| 单波宽度 > 容量   | `exit 18`                              | `SPLIT_INFEASIBLE: wave #k width W > capacity C …`            |
| 上游 rc≠0         | 下游不派发，记跳过                     | `SPLIT_SKIPPED shard=j needs=<subject> upstream=shard=i rc=n` |
| 上游零产物（甲2） | 下游不派发，响亮失败                   | `SPLIT_PRODUCT_MISSING: shard=i 声明 <subject> 但回收 0 件`   |
| 摘要不符（甲2）   | 下游不派发，响亮失败                   | `SPLIT_DIGEST_MISMATCH: shard=i <path> expected=… actual=…`   |
| 回收/注入通道失败 | 中止后续波次（fail-closed）            | `SPLIT_TRANSFER_FAIL: …`                                      |

---

## 6. 不变式

**基线不变式 I-1~I-8**（对应 `D:\RPC\spec\graph-shard-dependency\DESIGN.md` §8，逐条沿用）：

- I-1 **坏声明先于一切副作用**：`SPLIT_NEEDS_FAIL` / `SPLIT_NEEDS_UNSUPPORTED` 必在任何 `Start-Process` 之前返回。
- I-2 **零声明零变化**：无 `needs` 的卡，派发序、日志行、退出码与现状逐字一致。
- I-3 **唯一计算点**：卡面解析 = `Expand-DecomposeSubject`；波次 = `Get-SplitWaves`；容量 = `Get-SplitDispatchPlan`；三处禁止就地再实现。
- I-4 **并发是闸门不是准入**：宽度超容量 ⇒ 拒；图总数不构成拒绝理由。
- I-5 **上游失败不被空输入遮掩**：下游不派发，绝不拿空/半成品硬跑。
- I-6 **产物只搬声明件**：搬运白名单 = `evidence-manifest.subjects[].state`（`Invoke-EvmStatePull` 既有收敛），不做任意目录拷贝。
- I-7 **不新增常驻件**：无 daemon、无第二管理入口、无新退出码。
- I-8 **文档不引行号**：新增/修改的 `D:\RPC` spec 与代码注释一律用**函数名**定位。

**批次补充约束 C-1~C-2**（P-008 跨仓批次级，非 `D:\RPC` 设计基线不变式）：

- C-1 **跨仓提交隔离**：本批改动不得混入 `D:\RPC` 工作树既有未提交改动；提交前须满足 §7.2。
- C-2 **不越界**：不改 Orca 核心/插件代码；不改 `D:\RPC` 判定核与站位选路（round-robin 保留）。

---

## 7. 实施与验证计划（跨仓）

### 7.1 分期与提交

- 乙 → 甲1 → 甲2，**每期一提交且门禁绿**；每期开工前记录**先验红**（旧实现上的反例输出原文），修复后复跑同一夹具转绿。
- `agent-cli.ps1` 编辑后保持 **UTF-8 BOM**（`ps1-bom` 门禁）。

### 7.2 `D:\RPC` 工作树隔离策略（实施前阻塞，U-3-W）

- 读取 2027-01-02 `D:\RPC` `git status`：**68 个未提交改动**，含 `ops/station-bin/agent-cli.ps1`（他人 hunk：`d7-guards` subject、`REVIEW_MAIN_MODEL` 注释）与 4 个测试文件；`D:\RPC` 为独立仓库（origin `StormstoutLau/RPC`）。
- 处置（三选一，实施开工前确认）：① 等待工作树干净；② 仅暂存本批 hunk（`git add -p` 交互式暂存，或 `git diff` 生成 patch 后 `git apply --cached`）；③ 单独 worktree 实施后合入。
- 未确认前**不改** `D:\RPC` 生产代码；任何提交不得包含他人改动。

### 7.3 门禁（`D:\RPC` 侧）

| 项       | 命令/动作                                                                                 | 通过条件                                  |
| -------- | ----------------------------------------------------------------------------------------- | ----------------------------------------- |
| 单测     | `powershell -NoProfile -ExecutionPolicy Bypass -File ops/station-bin/_fm_golden_test.ps1` | 全绿，新增组全过                          |
| 门禁     | `py -3 ops/rpc_check.py --quick`                                                          | 无红（黄项逐条说明）                      |
| ID 普查  | `py -3 ops/id_site_census.py --emit`                                                      | 新增 `O-184` 引用行后无漂移告警           |
| 文档链接 | `doclinks`（随 `rpc_check` 跑）                                                           | 新增相对链接可达                          |
| 真站甲1  | 三层串行链真跑 `split`                                                                    | `SPLIT_JOIN`/`SPLIT_DONE` 正常            |
| 真站甲2  | 两片依赖链真跑                                                                            | 依赖片真读到上游产物（站上 scp/日志为证） |

### 7.4 夹具（T8，先验红优先）

- `NEEDS-乙①–④`（带 `needs` 拒派发）、`O141-split⑩`（三层串行链宽度 1 可跑）、`O141-split⑪`（单波宽度 4 > 容量 3 ⇒ exit 18）、`WAVES①–⑩`（纯函数波次）、`NEEDS-甲1`（上游 rc≠0 ⇒ `SPLIT_SKIPPED`）、`XPORT①–⑥`（甲2 搬运/缺失/摘要不符/零变化）。
- 每组至少 1 条能打红的反例；`NEEDS⑦` 正例撤销并按 T1 改期望。

### 7.5 证据与验收

- P-008 `IMPLEMENTATION.md`（Step 5）与 `CHECKLIST.md`（Step 7）映射 G1-G5/T1-T9；`ACCEPTANCE.md`（Step 10）取证矩阵记录先验红/绿读数、门禁输出、真站 run id。
- `D:\RPC` 侧同步回写 `graph-shard-dependency` 三文档状态与 `O-184` 台账（T9）。

---

## 8. 回退

| 范围     | 回退方式                                             | 副作用                                                         |
| -------- | ---------------------------------------------------- | -------------------------------------------------------------- |
| 乙       | 撤 T1 的闸与日志行                                   | 恢复「声明但忽略」旧口径；须同步回写文档与探针期望             |
| 甲1      | 撤 `Get-SplitWaves` 接线，`plan` 回到总片数          | 串行链重新被判 `SPLIT_INFEASIBLE`                              |
| 甲2      | 撤子卡 manifest 派生与搬运段                         | 波次仍正确但依赖片拿不到产物 ⇒ 必须同时声明为乙/甲1 的「半件」 |
| 本批文档 | 删除本批 DESIGN 等文档；还原 P-006/P-003/DEVLOG 回写 | 无代码/配置残留                                                |

回滚后 `join.json` 的 `waves`/`skipped` 字段可能残留：按「不追溯改历史」保留并标注口径。

---

## 9. 风险与缓解

| 风险                               | 缓解                                               |
| ---------------------------------- | -------------------------------------------------- |
| 甲1 被误报「依赖可执行」           | 文档/日志/验收显式声明甲1 为半件；甲2 才是依赖成立 |
| 探针 `needs-decl-probe` 期望变化   | 乙期同步改期望并先验红                             |
| 跨站搬运未实测（E5）               | 甲2 真站验证（U-3-T）；离线夹具不判可行            |
| 层宽放宽挤占出网配额               | 层宽上界实测（U-3-T）；容量沿用站×腿               |
| `D:\RPC` 工作树脏（68 未提交文件） | §7.2 隔离策略未确认前不动生产代码（U-3-W）         |
| 编码/BOM 破坏                      | `agent-cli.ps1` 保持 UTF-8 BOM，走 `ps1-bom` 门禁  |

---

## 10. 未决项登记（四元块）

- **U-3-W `D:\RPC` 工作树隔离策略（实施前阻塞）**
  - **判据**：进入实施期前确定并记录隔离方式（等待干净 / 仅暂存本批 hunk / worktree），提交不含他人改动
  - **触发条件**：Step 9 实施开工前
  - **当前倾向**：等待或 hunk 级隔离或 worktree；未确认前不动 `D:\RPC` 生产代码
  - **证据等级**：E1（`D:\RPC` `git status` 读取 2027-01-02：68 未提交文件）；策略确认 E5

- **U-3-T 真站实测项**
  - **判据**：真站跑通依赖片读到上游产物且 digest 校验生效；记录跨站搬运时延/失败形态与波次墙钟收益
  - **触发条件**：甲2 实施完成
  - **当前倾向**：按 `D:\RPC` 调研 §6 未实测清单逐项实测
  - **证据等级**：E5（未实测）

---

## 11. 来源

- [RESEARCH.md](./RESEARCH.md) v1.1；`D:\RPC\spec\graph-shard-dependency\{DESIGN,IMPLEMENTATION,CHECKLIST}.md` v1.0（status draft）；`D:\RPC\docs\research\2026-10-31_片间依赖边从观测到执行_调研.md`；`D:\RPC\ops\station-bin\agent-cli.ps1`（函数名锚点：`Get-SplitDispatchPlan`/`Resolve-SplitNeeds`/`Invoke-SplitTask`/`Invoke-EvmStatePull`）。

---

**落档时间**：2027-01-02（v1.0 设计稿，基于 S1/S2 裁定与 `D:\RPC` 侧边界）
**分析基座**：DeepSeek-V4.1-Flash

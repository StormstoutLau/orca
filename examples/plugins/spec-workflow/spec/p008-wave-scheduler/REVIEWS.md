---
id: p008-wave-scheduler-REVIEWS
type: discovery
version: 1.1
status: resolved
date: 2027-01-02
depends: 'p008-wave-scheduler-RESEARCH v1.1, p008-wave-scheduler-DESIGN v1.0'
upstream: null
---

# P-008 评审记录（Step 2 / Step 4）

> **审查者**: DeepSeek-V4.1-Flash 同一会话（单 Agent 自查，RULE-4 声明）
> **RULE-5 异质性**: 由 NVIDIA Nemotron 3 Ultra 550B A55B free（opencode CLI · `openrouter/nvidia/nemotron-3-ultra-550b-a55b:free`，NVIDIA 家族；主控站免费模型，A 站 Qwen 升级期间替代）独立复审：Step 2 两轮（第一轮 PASS-WITH-FIXES P1=1/P2=2/P3=4，其中 P3-4 复核误报不采纳 → 第二轮 **PASS**）；Step 4 两轮（第三轮 PASS-WITH-FIXES P1=1/P2=2/P3=3 → 第四轮 **PASS**）；Step 5-10 实施两轮（第五轮 PASS-WITH-FIXES P1=1/P2=2/P3=3，其中 F-005 复核误报不采纳 → 第六轮 **PASS**，P1=P2=P3=0，无新发现），见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。
> **权限**: 只记录发现与处置；正文回写由实现者执行。

---

## Step 2 Review（RESEARCH.md v1.0，2027-01-02）

**方法**: 完稿后独立复读全文 + 对照 P-006 §4.2.3、`D:\RPC` 调研原文 §0/§1/§4/§5/§6/§8/§9 与 `D:\RPC` spec DESIGN §1.3 回读 + 子集/F 盘文档校验器复核。

**机械读数**: 见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) 与 P-003 §21 回写。

| 编号   | 级别 | 发现                                                                 | 处置                                                                                                            |
| ------ | ---- | -------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| F-R2-1 | P3   | 本批不新发外部检索，若把沿用锚点写成新核验会夸大证据等级             | RESEARCH §2.1/§5.1 显式标注「沿用 P-006 §4.2.3 T1 核验，本批不重复抓取」；证据等级按 E1（复用）+ E5（实测）分列 |
| F-R2-2 | P3   | `D:\RPC` 行号（`agent-cli.ps1` L4055-L4220）可能随他人未提交改动漂移 | RESEARCH §3.1/§5.1 标注「行号随 RPC 工作树漂移，以当前读取为准」，并同时给出函数名锚点（`Resolve-SplitNeeds`）  |

**结论**: P1=0 / P2=0 / P3=2（均在文档处置）；**Step 2 通过（自查，RULE-4 已声明；RULE-5 见 REVIEW-R5-QWEN）**。

---

## Step 4 Review（DESIGN.md v1.0，2027-01-02）

**方法**: DESIGN 完稿后独立复读 + 对照 RESEARCH v1.1（S1/S2/边界裁定）、`D:\RPC\spec\graph-shard-dependency\{DESIGN,IMPLEMENTATION,CHECKLIST}.md` v1.0 与 `D:\RPC` 工作树 `git status` 回读 + 子集/F 盘文档校验器复核。

**机械读数**: 子集校验器与 F 盘 `dc_validator` 读数见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。

| 编号   | 级别 | 发现                                                                                                      | 处置                                                                                                                                 |
| ------ | ---- | --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| F-D1-1 | P3   | `D:\RPC` 工作树有 68 个未提交改动（含 `agent-cli.ps1` 与 4 个测试），未登记隔离策略会在实施期混入他人提交 | DESIGN §7.2 登记三选一隔离策略（等待干净/仅暂存本批 hunk/worktree）；RESEARCH 增 U-3-W（实施前阻塞）；未确认前不改 `D:\RPC` 生产代码 |
| F-D1-2 | P3   | 设计基线与本批 DESIGN 可能形成「两份设计漂移」                                                            | DESIGN §0/§2.3 明确基线为 `D:\RPC\spec\graph-shard-dependency\DESIGN.md` v1.0，本批只做裁定记录、跨仓执行与验收计划；T9 同步回写     |
| F-D1-3 | P3   | S1/S2 裁定后 RESEARCH 仍写「待裁定/未批复不实施」                                                         | RESEARCH v1.1 §3.4 增「裁定结果（2027-01-02）」行、U-3-S1/S2/B 关闭、§6.2 更新为已裁定边界                                           |

**结论**: P1=0 / P2=0 / P3=3（均在文档处置）；**Step 4 通过（自查，RULE-4 已声明；RULE-5 见 REVIEW-R5-QWEN）**。

---

## Step 6 Review（IMPLEMENTATION.md v1.0，2027-01-02）

**方法**: IMPLEMENTATION 完稿后独立复读 + 对照 DESIGN §4/§5、`D:\RPC` 三提交 diff 与夹具读数逐项核对。

| 编号   | 级别 | 发现                                                                         | 处置                                                                                                           |
| ------ | ---- | ---------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| F-I1-1 | P3   | 基线只说「只比 manifest 显式声明 `digest` 的件」，未定义 `digest` 期望值来源 | IMPLEMENTATION §2.4 明确判定口径：`sha256:<64hex>` 比对；`sha256` 仅算法名不比期望；空不校验；其它 fail-closed |
| F-I1-2 | P3   | 甲1 起 `NEEDS-乙①②` 期望改为波次派发，与乙期「rc=2」读数表面冲突             | IMPLEMENTATION §4 与 CHECKLIST FUNC-1 记录乙期读数（`8aee7616`）与甲1 起期望变更；先验红 `fail=20` 含该两项    |

**结论**: P1=0 / P2=0 / P3=2（均已在文档处置）；**Step 6 通过（自查，RULE-4 已声明；RULE-5 见 REVIEW-R5-QWEN）**。

---

## Step 8 Review（文档一致性，2027-01-02）

**方法**: 五文档（RESEARCH v1.1/DESIGN/IMPLEMENTATION/CHECKLIST/ACCEPTANCE）对读 + 子集/F 盘校验器复核。

**对齐结论**: DOC-1~DOC-4 对读通过；无文档间矛盾；机械读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1 与 REVIEW-R5-QWEN。**Step 8 通过（自查，RULE-4 已声明）**。

---

## Step 10 Review（验收自查，2027-01-02）

**读数**: `D:\RPC` 夹具 `FM_GOLDEN_TEST pass=863 fail=0`（乙 838→甲1 854→甲2 861→收尾 863）；`rpc_check --quick` PASS（45 绿/2 黄/0 红）；子集/F 盘校验器 0 违规；41 项 = 40 通过 + 0 失败 + 1 待办（余真站 E5）。

| 编号 | 级别 | 发现                                                | 处置                                                                                                                                                                |
| ---- | ---- | --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F-A1 | P3   | 真站甲1/甲2 未真跑（E5），离线夹具不证明跨站搬运    | CHECKLIST PERF-1 记待办；ACCEPTANCE §4 如实标注；不声称「依赖边已可执行」                                                                                           |
| F-A2 | P3   | `SPLIT_TRANSFER_FAIL` 未单测                        | CHECKLIST ERR-7 记待办（读码 E3）；ACCEPTANCE §4 标注；**2027-01-02 后续：XPORT⑦a/⑦b 补测绿（`b32157f5`，pass=863），ERR-7 关闭**                                   |
| F-A3 | P3   | T9（`D:\RPC` `O-184` 台账/索引/三文档状态回写）未做 | CHECKLIST §9 与 ACCEPTANCE §4 记待办；**2027-01-02 后续：`b32157f5` 落 `O-184` ✅、三文档 `verified`/`accepted`、README/INDEX 重生成，已推送 origin/main，T9 关闭** |
| F-A4 | P3   | `D:\RPC` 三提交为本地 `main` 未推送                 | IMPLEMENTATION §6 与 ACCEPTANCE §4 标注「未推送，待确认」；**2027-01-02 后续：三提交 + 收尾 `b32157f5` 已推送 origin/main `5bd3d009..b32157f5`**                    |

**结论**: 自查无 P1/P2；RULE-5 见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。

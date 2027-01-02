---
id: p008-wave-scheduler-REVIEW-R5
type: discovery
version: 1.0
status: resolved
date: 2027-01-02
depends: 'p008-wave-scheduler-RESEARCH v1.1, p008-wave-scheduler-DESIGN v1.0'
upstream: null
---

# P-008 RULE-5 异基座复审报告（NVIDIA Nemotron 3 Ultra 550B A55B free）

> **复审结论**: Step 2 调研复审两轮：第一轮 **PASS-WITH-FIXES**（P1=1 / P2=2 / P3=4；其中 P3-4 复核不采纳）→ 修复后第二轮 **PASS**（P1=P2=P3=0，无新发现）；Step 4 设计复审两轮：第三轮 **PASS-WITH-FIXES**（P1=1 / P2=2 / P3=3）→ 修复后第四轮 **PASS**（P1=P2=P3=0，无新发现）；Step 5-10 实施复审两轮：第五轮 **PASS-WITH-FIXES**（P1=1 / P2=2 / P3=3）→ 修复后第六轮 **PASS**（P1=P2=P3=0，无新发现）。
> **审查者**: 主控站 opencode CLI 免费模型 `openrouter/nvidia/nemotron-3-ultra-550b-a55b:free`（NVIDIA 家族；A 站 Qwen 升级期间替代 `local/qwen3.8-flash-next`；非实施者 DeepSeek-V4.1-Flash）
> **审查输入**: 第一轮 bundle `.build/p008-review-bundle-round1.md`（sha256 `291017af112edf80dfd16fb5c2a6f3143789fe85fd0bd42e2c30e454deb4eb07`，177108 bytes）：P-008 RESEARCH/PROGRESS/REVIEWS/REVIEW-R5-QWEN、P-006 RESEARCH 全文、P-003 RESEARCH 头/§9/尾、DEVLOG 摘录、`D:\RPC` 调研 §0/§4/§5/§6 与 DESIGN §1.3、`agent-cli.ps1` L4038-L4235/L4425-L4435、验证读数。
> **权限**: 只读审查，不修改文件；发现由实施者回写。
> **原始输出**: `.build/p008-review-nemotron-round1-raw.txt`（本地临时文件，经本地 `.git/info/exclude` 排除）
> **bundle 哈希口径**：sha256/字节数为 `.build/` 磁盘文件实值（按写入字节计算）。

---

## 第一轮（2027-01-02）

**结论**: **PASS-WITH-FIXES**（P1 = 1，P2 = 2，P3 = 4）

**通过项摘要**（审查者独立核查）：

- P-008 四元块 U-3-S1/S2/B/T 四要素齐全（判据/触发条件/当前倾向/证据等级），证据等级 E1/E5 标注合理。
- P-008 现状事实与 `D:\RPC` 调研 §0/§1/§4/§5/§6/§8/§9 一致；S1/S2 与 `D:\RPC` DESIGN §1.3 L48-L59 逐字一致；`agent-cli.ps1` 函数名锚点（`Get-SplitDispatchPlan`/`Resolve-SplitNeeds`/`Invoke-SplitTask`/`needs_graph`）与代码定义位置一致。
- P-006 §6.1 U-1~U-8 四元块结构完整，U→B 互引一致（U-1→B-01 已完成、U-2→B-08、U-3→B-01、U-4→B-03、U-5→B-06、U-6→B-05、U-7→B-02、U-8→B-04）；§6.2「已完成对照」与 DEVLOG/P-003 §19/§20/§21 一致。
- P-003 §9 `needs=` 行指向 P-008 立项；§21 登记内容与 P-006 变更一致；文档契约（front-matter/链接/状态词表/DC1/DC2/DC5/DC6）0 违规；证据诚实性（E5 保留、未声称新外部检索、未改 `D:\RPC`、纯文档登记）通过。

| 编号 | 级别 | 发现与证据                                                                                                              | 处置                                                                                                                                                                               |
| ---- | ---- | ----------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| P1-1 | P1   | `REVIEW-R5-QWEN.md` 为占位（L13「第一轮待执行」），而 PROGRESS L30 称 RULE-5 done、REVIEWS L14 称已复审，证据诚实性不符 | 本报告回填第一轮真实结论、发现与处置；PROGRESS/REVIEWS 与本报告一致；第二轮复审确认最终状态                                                                                        |
| P2-1 | P2   | P-006 §6.2 计数口径把 B-07（上游提案）计入「已登记未立项 7」，与表内状态（上游提案）不一致                              | P-006 §6.2 计数口径改为「已立项 1（B-01）+ 已登记未立项 6（B-02～B-06、B-10）+ 上游提案 1（B-07）+ 非独立批次 1（B-08）+ 用户裁决/运维 1（B-09）」；P-003 v2.4 头/§21、DEVLOG 同步 |
| P2-2 | P2   | P-008 §7.1 未显式说明 `D:\RPC` 读取 HEAD（`e77ae7d6`）与 P-006（`161cc046`）不同，跨文档行号核对易误判                  | P-008 §7.1 表下加「版本差异说明」：P-006 读取 `161cc046`、本批读取 `e77ae7d6`，行号以各自读取版本为准、函数名为稳定锚点；§3.1 表下加「行号说明」                                   |
| P3-1 | P3   | P-003 front-matter `version: 2.0` 与头部 v2.4 及 P-008 `depends` 的 v2.4 不一致                                         | P-003 front-matter 改为 `version: 2.4`、`date: 2027-01-02`；DC5 检查无版本引用链接受影响                                                                                           |
| P3-2 | P3   | P-006 `depends` 仍引用 `p003-task-collaboration-RESEARCH v1.9`                                                          | P-006 `depends` 更新为 `p003-task-collaboration-RESEARCH v2.4`                                                                                                                     |
| P3-3 | P3   | P-008 §3.1 表内锚点易被读成固定行号（漂移注脚只在单元格内）                                                             | P-008 §3.1 表下加「行号说明」（见 P2-2 处置）                                                                                                                                      |
| P3-4 | P3   | 审查者称 P-008 §3.2 未列 HEFT/MAST/AFlow，只有 10 系统 + GitHub/Argo/Slurm                                              | **不采纳（复核为误报）**：P-008 §3.2 表已含 HEFT（L87）/MAST（L88）/AFlow（L89）三行；§7.2 亦列三条；无需修改                                                                      |

**修复后复测**: 子集校验器 `DC subset check passed: 57 files`；F 盘 `dc_validator --check-all` 57 文件 2 skip 0 违规；gate/audit 见 PROGRESS；第二轮复审见下。

---

## 第二轮（2027-01-02，最终状态增量确认）

**审查输入**: 修复后 bundle `.build/p008-review-bundle-round2.md`（sha256 `ce186313067cc4bc3b28e9b4077dd3e755e5dfa63fa57aa862ed808b8ccb15cf`，183060 bytes）：P1-1/P2-1/P2-2/P3-1~P3-3 修复后的 P-008 文档（RESEARCH `verified`）、P-006/P-003 回写、DEVLOG 摘录、源码摘录与验证读数。

**结论**: **PASS**（P1 = 0，P2 = 0，P3 = 0；无新发现）

**逐项确认**（审查者独立复核）：

- P1-1 通过：`REVIEW-R5-QWEN.md` 第一轮真实结论/发现/处置已回填（L22-L42）；PROGRESS/REVIEWS 状态一致（`open`/`verified`/`resolved`）。
- P2-1 通过：P-006 §6.2 计数口径为「已立项 1 + 已登记未立项 6 + 上游提案 1 + 非独立批次 1 + 用户裁决/运维 1」；P-003 §21 与 DEVLOG 同步。
- P2-2 / P3-3 通过：P-008 §3.1「行号说明」与 §7.1「版本差异说明」已在盘（P-006 `161cc046` vs 本批 `e77ae7d6`，函数名为稳定锚点）。
- P3-1 / P3-2 通过：P-003 front-matter `version: 2.4` / `date: 2027-01-02`；P-006 `depends` 引用 `p003-task-collaboration-RESEARCH v2.4`。
- P3-4 通过（误报已纠正）：P-008 §3.2 表含 HEFT/MAST/AFlow 三行，§5.1 引用验证表亦列三条；第一轮 P3-4 已标注「不采纳（复核为误报）」。
- 最终状态一致性通过：P-008 RESEARCH `verified`、PROGRESS `open`、REVIEWS/REVIEW-R5 `resolved`；P-003/P-006 front-matter 与头部/§21/§6.2 自洽；文档契约 0 违规；E5 保留、`D:\RPC` 只读未改、纯文档登记。

**新发现**: 无。

**最终结论**: 两轮复审（第一轮 P1-1/P2-1/P2-2/P3-1~P3-4 → 修复后第二轮 **PASS，P1=P2=P3=0，无新发现**）收敛关闭；第一轮 7 项中 6 项修复、1 项（P3-4）复核为误报不采纳。

---

## 第三轮（2027-01-02，Step 4 设计复审）

**审查输入**: 设计复审 bundle `.build/p008-review-bundle-round3.md`（sha256 `b66ffa0c103e74825c8124c3169c04c15dd7ea5222fd0ba45402fd63f89928b5`，211760 bytes）：P-008 RESEARCH v1.1 / DESIGN v1.0 / PROGRESS / REVIEWS / REVIEW-R5、P-006 全文、P-003 头/§9/尾、DEVLOG 摘录、`D:\RPC` 调研/DESIGN/agent-cli.ps1 摘录、验证读数（子集 58 files 0 违规；F 盘 58 文件 2 skip 0 违规）。

**结论**: **PASS-WITH-FIXES**（P1 = 1，P2 = 2，P3 = 3）

**通过项摘要**（审查者独立核查）：用户裁定落地（RESEARCH §3.4 裁定结果行、U-3-S1/S2/B 关闭、U-3-W 登记；PROGRESS/P-006 U-3/B-01/P-003 §9/§21/DEVLOG 一致）；DESIGN 与基线一致（G1-G5、T1-T9、接口、join.json、错误码、基线 8 条不变式）；跨仓执行计划可执行（§7.2 三选一、门禁、夹具 T8、先验红、证据/验收映射、E5 保留）；文档契约 0 违规；诚实性（未改 `D:\RPC`、未改 Orca 运行时、未声称工作树已隔离）。

| 编号 | 级别 | 发现与证据                                                                                   | 处置                                                                                                         |
| ---- | ---- | -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| P1-1 | P1   | DESIGN §3 T5（manifest 派生）为 T6 搬运前置，但未在表中标注依赖关系                          | DESIGN §3 T5 行目标列改为「G4（T5 为 T6 前置；无派生则无声明件可回收）」                                     |
| P2-1 | P2   | §6 把基线 8 条不变式与新增 2 条混编为 1-10，未区分验收对象                                   | §6 改为「基线不变式 I-1~I-8」+「批次补充约束 C-1~C-2」两节                                                   |
| P2-2 | P2   | §7.3 真站甲2 证据标准写「站上日志为证」，弱于基线「站上 scp/日志为证」                       | §7.3 改为「（站上 scp/日志为证）」                                                                           |
| P3-1 | P3   | RESEARCH §3.4/U-3-B 写「Orca 侧兜底不实施」，与 DESIGN「不做 Orca 侧分波调度兜底」口径不一致 | 两处统一为「Orca 侧不做分波调度兜底」                                                                        |
| P3-2 | P3   | §7.2 隔离策略②「`git apply --cached` 按 patch 隔离」未注明需先生成 patch                     | §7.2 改为「`git add -p` 交互式暂存，或 `git diff` 生成 patch 后 `git apply --cached`」                       |
| P3-3 | P3   | PROGRESS Step 2 未注明第一轮 P3=4 含 1 条审查者误报                                          | PROGRESS Step 2 备注「第一轮 PASS-WITH-FIXES P1=1/P2=2/P3=4（含 1 条审查者误报 P3-4 不采纳，实修 3 项 P3）」 |

**修复后复测**: 见第四轮。

---

## 第四轮（2027-01-02，Step 4 最终状态增量确认）

**审查输入**: 修复后 bundle `.build/p008-review-bundle-round4.md`（sha256 `dd4c22d1a439e9b4d223064c602680d3b1895942ba5af34ebe06384411db3dfa`，213273 bytes）：DESIGN `verified`、RESEARCH v1.1、P-006/P-003/DEVLOG 回写、验证读数。

**结论**: **PASS**（P1 = 0，P2 = 0，P3 = 0；无新发现）

**逐项确认**（审查者独立复核）：P1-1（DESIGN §3 T5 标注「T5 为 T6 前置」）、P2-1（§6 区分 I-1~I-8 与 C-1~C-2）、P2-2（§7.3「站上 scp/日志为证」）、P3-1（RESEARCH 与 DESIGN 口径统一）、P3-2（§7.2 补充 `git add -p`/`git diff` + `git apply --cached`）、P3-3（PROGRESS 注明 P3-4 误报）全部落地；最终状态一致（DESIGN `verified`、RESEARCH v1.1 `verified`、PROGRESS `open`、REVIEWS/REVIEW-R5 `resolved`；P-006/P-003/DEVLOG 一致）；文档契约 0 违规；E5 保留、未改 `D:\RPC`、未改 Orca 运行时。

**新发现**: 无。

**最终结论**: Step 4 设计复审两轮（第三轮 P1-1/P2-1/P2-2/P3-1~P3-3 → 修复后第四轮 **PASS，P1=P2=P3=0，无新发现**）收敛关闭；实施期前仅剩 U-3-W（`D:\RPC` 工作树隔离策略确认）实施前阻塞。

---

## 第五轮（2027-01-02，Step 5-10 实施复审）

**审查输入**: 实施复审 bundle `.build/p008-review-bundle-round5.md`（sha256 `5790c9e792c994341f062ff5fb8df6d2fb58a4f22401b86a775a4e6418cc117b`，255356 bytes）：P-008 八文档（RESEARCH/DESIGN/IMPLEMENTATION/CHECKLIST/ACCEPTANCE/PROGRESS/REVIEWS/REVIEW-R5）、P-006/P-003/DEVLOG 回写、`D:\RPC` 调研/DESIGN/agent-cli.ps1 摘录、验证读数；审查者可读取 `D:\RPC` 仓库并复跑夹具。

**结论**: **PASS-WITH-FIXES**（P1 = 1，P2 = 2，P3 = 3）

**通过项摘要**（审查者独立核查）：三提交（`8aee7616`/`1c848948`/`74eb5726`）与 IMPLEMENTATION 描述一致；`Get-SplitWaves` 边方向/唯一计算点正确（`indeg` 仅在 Get-SplitWaves）；`Get-SplitDispatchPlan -Width` 语义正确；`SPLIT_NEEDS_UNSUPPORTED`/`SPLIT_SKIPPED`/join.json 扩展/甲2 manifest 派生/回收/注入/digest 口径正确；夹具 NEEDS-乙①–④/WAVES①–⑩/O141-split⑩–⑫/NEEDS-甲1/XPORT①–⑥ 全存在且读数一致（836/2→838/0、834/20→854/0、856/5→861/0；`rpc_check --quick` PASS，ps1-golden 861/0）；CHECKLIST 41 项算术自洽（4+10+4+8+7+1+3+4=41，39+0+2=41）；未改 Orca 运行时；未夸大「依赖边已可执行」；待办如实登记。

| 编号  | 级别 | 发现与证据                                                                                                     | 处置                                                                                                                                                                |
| ----- | ---- | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F-006 | P1   | `D:\RPC` 三提交未推送 origin/main，但 P-003 §21、P-006 §6.2 B-01 等「实施已落/已实施」表述未显著标注本地未推送 | P-003 §21、P-006 U-3/B-01 加注「本地三提交，未推送 origin/main」；RESEARCH §2.2/IMPLEMENTATION §6/ACCEPTANCE §5/PROGRESS 同步标注                                   |
| F-001 | P2   | ACCEPTANCE 称「通过」同时列 2 项待办且 PROGRESS `open`，术语易误读为无待办                                     | ACCEPTANCE/CHECKLIST/PROGRESS 改为「**有条件通过**」（条件 = 真站 E5 与 T9 回写 + `D:\RPC` 推送完成后转正式通过）；CHECKLIST §10.2 勾选有条件通过                   |
| F-002 | P2   | IMPLEMENTATION `外部复用: N/A` 但复用了既有内部函数，表述不严谨                                                | 保留 DC6 要求的 `外部复用: N/A` 字面量并加注：指无外部库/外部方案复用；仓内复用既有内部函数不属外部复用                                                             |
| F-003 | P3   | RESEARCH §3.3 乙期完成判据未标注「甲1 起失效」                                                                 | RESEARCH §3.3 加注「※ 甲1 起乙期判据失效……乙期读数仅保留在 `8aee7616`」                                                                                             |
| F-004 | P3   | ACCEPTANCE 取证矩阵结构护栏行覆盖项标注不全（漏 API-1/2）                                                      | 覆盖项改为 `API-1/2/3、INV-3/7`                                                                                                                                     |
| F-005 | P3   | 称 P-006 未记录 `D:\RPC` HEAD `161cc046`                                                                       | **不采纳（复核为误报）**：P-006 RESEARCH §3.2.2/§3.2.3 标题均含「`D:\RPC` HEAD `161cc046`」；已在 P-008 RESEARCH §2.2 补注当前 HEAD 演进（`5bd3d009` + 本批三提交） |

**修复后复测**: 见第六轮。

---

## 第六轮（2027-01-02，最终状态增量确认）

**审查输入**: 修复后 bundle `.build/p008-review-bundle-round6.md`（sha256 `53d8f96b1ce5e7b2e3228957abc102ab3078d475e2394313d34c19c3e71941d0`，261070 bytes）：F-006/F-001/F-002/F-003/F-004 修复后的 P-008 八文档、P-006/P-003/DEVLOG 回写、`D:\RPC` 摘录与验证读数。

**结论**: **PASS**（P1 = 0，P2 = 0，P3 = 0；无新发现）

**逐项确认**（审查者独立复核）：

- F-006（P1）已修复：P-003 §21「本地 `main`，未推送 origin/main」；P-006 U-3「实施已落（本地三提交，未推送 origin/main）」、B-01「已实施（`D:\RPC` 本地三提交，未推送）」；P-008 IMPLEMENTATION/ACCEPTANCE/PROGRESS 同步标注。
- F-001（P2）已修复：ACCEPTANCE/CHECKLIST/PROGRESS 均改为「**有条件通过**」并写明条件（真站 E5 与 T9 回写 + `D:\RPC` 推送完成后转正式通过）；CHECKLIST §10.2 勾选有条件通过。
- F-002（P2）已修复：IMPLEMENTATION 保留 DC6 字面量 `外部复用: N/A` 并加注「指无外部库/外部方案复用；仓内复用既有内部函数不属外部复用」。
- F-003（P3）已修复：RESEARCH §3.3 加注「※ 甲1 起乙期判据失效……乙期读数仅保留在 `8aee7616`」。
- F-004（P3）已修复：ACCEPTANCE 取证矩阵结构护栏覆盖项为 `API-1/2/3、INV-3/7`。
- F-005（P3）确认误报：P-006 §3.2.2/§3.2.3 标题均含 `D:\RPC` HEAD `161cc046`；P-008 RESEARCH §2.2/§7.1 已补注 HEAD 演进（`e77ae7d6` → `5bd3d009` + 本批三提交）。
- 最终状态一致：CHECKLIST 41 项算术自洽（4+10+4+8+7+1+3+4=41，39+0+2=41）且 `accepted`；ACCEPTANCE `resolved`、PROGRESS `open`、REVIEWS/REVIEW-R5 `resolved`；文档契约 0 违规；待办如实登记（真站 E5、`SPLIT_TRANSFER_FAIL` E3、T9、`D:\RPC` 未推送）；未改 Orca 运行时。

**新发现**: 无。

**最终结论**: Step 5-10 实施复审两轮（第五轮 F-006/F-001/F-002/F-003/F-004/F-005 → 修复后第六轮 **PASS，P1=P2=P3=0，无新发现**）收敛关闭；第五轮 6 项中 5 项修复、1 项（F-005）复核为误报不采纳。P-008 累计 6 轮 RULE-5 复审（Step 2 / Step 4 / Step 5-10）全部收敛。

**推送状态更新（2027-01-02）**: `D:\RPC` 三提交已推送 `origin/main`（`5bd3d009..74eb5726 main -> main`；推送前 `rpc_check` 全量门禁 PASS 54 绿/4 黄/0 红）。第五/六轮中「未推送」为当时状态的历史记录；F-006 关闭。验收「有条件通过」剩余条件：真站实测 E5（PERF-1）与 T9 台账/索引回写。

**T9/ERR-7 关闭更新（2027-01-02）**: 收尾提交 `b32157f5`（已推送 `origin/main`，范围 `5bd3d009..b32157f5`）关闭 T9 与 ERR-7：夹具 `XPORT⑦a`（日志缺 `TASK_DONE dir=`）/`XPORT⑦b`（回收不全 pulled=1 expected=2）补测 `SPLIT_TRANSFER_FAIL` 路径绿，`FM_GOLDEN_TEST pass=863 fail=0`；`O-184` 转 ✅、`graph-shard-dependency` DESIGN/IMPLEMENTATION `verified`、CHECKLIST `accepted`（48 项 44/0/4）、`docs/research/README.md` C 节补实施状态、`docs/INDEX.md` 重生成（345 篇）；`rpc_check --quick` PASS（45 绿/2 黄/0 红）。第五/六轮及「推送状态更新」中登记的 T9 待办与「未推送」为当时状态的历史记录；P-008 验收「有条件通过」剩余条件仅余真站实测 E5（PERF-1）。本更新为已登记待办的关闭、`D:\RPC` gate 已绿，未改生产代码，不重跑全量复审。

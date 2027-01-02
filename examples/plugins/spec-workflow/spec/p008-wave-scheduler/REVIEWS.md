---
id: p008-wave-scheduler-REVIEWS
type: discovery
version: 1.0
status: resolved
date: 2027-01-02
depends: 'p008-wave-scheduler-RESEARCH v1.0'
upstream: null
---

# P-008 评审记录（Step 2）

> **审查者**: DeepSeek-V4.1-Flash 同一会话（单 Agent 自查，RULE-4 声明）
> **RULE-5 异质性**: 由 NVIDIA Nemotron 3 Ultra 550B A55B free（opencode CLI · `openrouter/nvidia/nemotron-3-ultra-550b-a55b:free`，NVIDIA 家族；主控站免费模型，A 站 Qwen 升级期间替代）独立复审：第一轮 PASS-WITH-FIXES（P1=1/P2=2/P3=4，其中 P3-4 复核误报不采纳）→ 修复后第二轮 **PASS（P1=P2=P3=0，无新发现）**，见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。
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

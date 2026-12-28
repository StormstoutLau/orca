---
id: p001-orca-spec-workflow-REVIEW-R1
type: discovery
version: 1.0
status: resolved
date: 2026-12-08
depends: [p001-orca-spec-workflow-RESEARCH v0.2, SPEC-PROCESS v1.7.8]
upstream: null
reviewer: Nemotron-550B
review_kind: 自查·单视角（RULE-4）
superseded_by: p001-orca-spec-workflow-REVIEW-R2
---

# P-001 第一轮复审（Nemotron-550B，自查·单视角）

> **复审对象**：`spec/p001-orca-spec-workflow/RESEARCH.md` v0.2
> **复审者**：Nemotron-550B
> **性质**：同一实现链路内的自查，**不是 RULE-5 异构第二会话**；结论必须由异构复审复核。
> **落档说明**：本文按用户要求补录第一轮复审结果；内容与 RESEARCH §13 一致，并保留其后续被 R2 纠正的记录。

---

## 1. 复审范围与方法

- 重读 RESEARCH v0.2 全文。
- 对照 `F:\Spec_Workflow\SPEC_PROCESS.md` v1.7.8 的 Step 2 检查清单与 RULE-1~6。
- 逐项检查 §7 的 A/B/C/H 断言、§10 的 F4 引用表、§11 的未决项。
- 未执行运行时 PoC；H-1/H-2 仍为开放。

---

## 2. Step 2 门禁检查

| 门禁 | 结果 | 证据位置 | 备注 |
| --- | --- | --- | --- |
| (a) FALSIFIED 断言已改写 | ✅ 通过 | §13.1 | 未发现被证伪的 A 类断言；CONFLICT-1 已改为显式冲突并给出降级路径 |
| (b) CONFLICT / STEP_GAP_OPEN 已仲裁 | ✅ 通过 | §13.1、§7、§8 | CONFLICT-1 仲裁：以本仓源码构建为目标 → PoC 验证 → 失败降级 terminal |
| (c) 阻断性断言双源 | ⚠️ 部分通过 | §13.1 | Orca 插件能力有文档 + 源码双锚点；外部框架仅 T2，未进入阻断结论；OpenSpec 只有 GitHub API README（单源）已标注 |
| (d) 假设转 A/B 或 [待定] | ✅ 通过 | §11、§7 | U-1~U-4、H-1~H-6 均已登记 |

---

## 3. 第一轮发现

| 编号 | 等级 | 内容 | 处置 |
| --- | --- | --- | --- |
| F-1 | P2 | **版本口径冲突（CONFLICT-1）**：`package.json`=1.4.214，文档标注 hooks since 1.4.248、mcpServers since 1.4.276；源码有实现 | 已写入 §3.2、§7、§8、§13.2；处置为 PoC + `engines.orca` + 降级 terminal |
| F-2 | P3 | **外部框架仅 T2**：Spec Kit / BMAD / MCP SDK 仅官方文档或仓库 README，未读源码 | 已明确“采用前补 T1”，不进入实施依赖 |
| F-3 | P3 | **hooks/MCP since 版本高于 package 版本** | 与 F-1 同源，合并处置 |

---

## 4. 第一轮质量问题

| 编号 | 等级 | 内容 | 第一轮建议 |
| --- | --- | --- | --- |
| N-Q1 | P3 | §2.2 降级链只写“超时”，未写具体错误码 | 补齐 exit 128 / `Connection timed out` |
| N-Q2 | P3 | H-6 与 CONFLICT-1 重复 | 合并或交叉引用 |
| N-Q3 | P2 | U-1 假设“trusted-worker 可运行 Python”，缺具体验证命令 | 在 PoC 计划中补命令 |
| N-Q4 | P3 | F4 引用表外部条目未给具体 URL + 访问日期 | 补齐 URL 与日期 |

---

## 5. 第一轮 RULE 合规性

| 规则 | 合规性 | 说明 |
| --- | --- | --- |
| RULE-1 时序独立 | ✅ | §13 独立于正文撰写 |
| RULE-2 统计溯源 | ✅ | 逐项给出证据位置 |
| RULE-3 环境确定性 | N/A | 本批无测试；PoC 在 Step 9 |
| RULE-4 单 Agent 自查声明 | ✅ | 标注 `自查（单视角）` |
| RULE-5 异构第二会话 | ❌ 未满足 | 本报告不是异构复审，必须由不同模型家族复核 |
| RULE-6 审计证据绑定 | N/A | Step 10 适用 |

---

## 6. 第一轮结论

- Step 2 门禁 (a)-(d) 通过（单视角）。
- **不得进入 Step 3**；须由异构第二会话按 RULE-5 复核 F-1/F-2/F-3。
- 重点验证项：
  1. 目标 build 的 `orca plugin validate` 是否接受 `contributes.mcpServers` 与 hooks；
  2. `trusted-worker` 的 `child_process`/Python 边界；
  3. 插件 API 在 1.4.214 源码构建上的实际可用子集。

---

## 7. 后续复核对第一轮的纠正（R2 回填）

| 第一轮项 | R2 判定 | 说明 |
| --- | --- | --- |
| F-1 | 保留并升级为 F-R2-1（P2） | 第一轮未追到 `pluginHostVersion()` 与 `plugin-engine-floor` 的版本门禁机制；H-6 应关闭 |
| F-2 | 保留 | 与 R2 一致 |
| F-3 | 被 F-R2-1 取代 | 机制已解释，不再单列 |
| N-Q1 | **失效** | v0.2 L69 已含 exit 128 + fatal 文本；第一轮引用了过期状态 |
| N-Q2 | **被取代** | 正确处置是关闭 H-6，而非交叉引用 |
| N-Q3 | 保留，降为 P3（F-R2-6） | 属 Step 3/9 计划缺口，非 Step 2 阻断 |
| N-Q4 | **部分错误** | Kiro/SpecKit/BMAD 行已有 URL+日期；仅 MCP 行缺解析记录 → F-R2-2 |

> 异构复审全文见 [REVIEW-R2.md](./REVIEW-R2.md)。本文保留第一轮原始判断，不追溯改写，以保持审计链。

---

## 8. 签字

- 复审者：Nemotron-550B
- 日期：2026-12-08
- 判定：Step 2 通过（单视角）；放行 Step 3 需 RULE-5 异构复核
- 落档：按用户要求补录；不改 RESEARCH 正文

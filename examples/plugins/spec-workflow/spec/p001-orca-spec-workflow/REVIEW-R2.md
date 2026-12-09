---
id: p001-orca-spec-workflow-REVIEW-R2
type: discovery
version: 1.0
status: resolved
date: 2026-12-08
depends: [p001-orca-spec-workflow-RESEARCH v0.2, SPEC-PROCESS v1.7.8]
upstream: null
reviewer: Qwen4-Max（异构第二会话）
prior_review: Nemotron-550B（自查·单视角，RESEARCH §13）
---

# P-001 二次独立复审（RULE-5 异构第二会话）

> **复审对象**：`spec/p001-orca-spec-workflow/RESEARCH.md` v0.2（含 §13 Nemotron 自查）
> **复审者**：Qwen4-Max（与实现者/一审 Nemotron-550B 不同模型家族）→ 满足 RULE-5 异质性
> **权限**：单向——本文件只标记问题与给出证据，**不改写 RESEARCH 正文**；回写由实现者执行
> **结论速览**：Step 2 门禁 (a)-(d) 复判通过；发现 7 项（P1=0 / P2=1 / P3=6）；**放行 Step 3 的条件 = F-R2-1 回写完成**

---

## 1. 复审方法

1. 全文重读 RESEARCH v0.2（E3）。
2. 对每条 A 类断言与关键锚点做**独立 T1 重验**（不信任一审结论），读取源码/文档原文。
3. 对 CONFLICT-1 追到**版本门禁的实现机制**（一审只到"源码有实现"，未追到门禁如何取值）。
4. 对 F4 外部引用补解析记录（npm registry 成功；GitHub raw/HTML 失败已记录）。
5. 对一审（Nemotron）发现逐条复核，标记失效/错误/被取代项。

**环境限制（诚实声明）**：`d:\orca-main` 非 git 仓库（`Test-Path .git` = no），故 E3 证据**无法绑定 commit hash**，按工作树快照出具并在此声明；不冒充 E1。

---

## 2. 取证矩阵（RULE-6）

| 取证手段（等级） | 覆盖项 | 结果 |
| --- | --- | --- |
| 读 `src/shared/plugins/installation/plugin-host-version.ts` L27-L65（E3，工作树） | F-R2-1、A-6、H-6 | 发现 `pluginHostVersion()`：appVersion < newest since 时门禁取 `PLUGIN_SCHEMA_NEWEST_SINCE`；注释 L54-L59 明说 dev/local build 保留旧 package version 但已读全部字段 |
| 读 `src/shared/plugins/manifest/plugin-engine-floor.ts` L82-L111（E3） | F-R2-1 | `validatePluginEngineFloor`：engines.orca 必须 >= 所用字段 newest since；mcpServers ⇒ >=1.4.276 |
| 读 `plugin-mcp-server-contribution.ts` L12、`plugin-schema-field-docs.ts` L21（E3） | A-6 | `PLUGIN_MCP_SERVERS_SINCE='1.4.276'`、`PLUGIN_HOOKS_SINCE='1.4.248'`，与 RESEARCH 数字一致 |
| 读 `docs/reference/plugin-host-api.md` L32-L33（E3） | F-R2-3 | `events.subscribe` 在 **L32**，`statusBar.update` 在 L33；RESEARCH §3.2 把 events.subscribe 标 L33 = off-by-one |
| 读 `src/shared/plugins/contributions/plugin-hook-contribution.ts` L7-L31（E3） | F-R2-3 | hook 名单 L7-L16、since map L22-L31；RESEARCH 锚 L11-L29 漏掉 L9-L10 的 workspace.create.* |
| 读 `src/shared/agent-launch/catalog/tui-agent.ts` L1-L48（E3） | F-R2-7、A-5 | 联合类型 47 个成员 ⇒ "40+" 成立；但 RESEARCH A-5 引 Code Wiki（二手）而非本源码 |
| 读 `orchestration-worker-start-params.ts` L24（E3） | F-R2-5 | `deps: OptionalString`（字符串字段）；"Orca 已有 task DAG" 需另锚 dispatch 语义，不能仅凭 deps 字段 |
| 读 `package.json` L3、L275（E3） | F-R2-2、A-6 | version=1.4.214；`@modelcontextprotocol/sdk`=1.32.2（本地 T1 依赖锚点存在） |
| GET `registry.npmjs.org/@modelcontextprotocol/sdk/1.32.2`（E1，可重放） | F-R2-2 | 命中：license=MIT、repository=官方 typescript-sdk、gitHead=3b73021a…；补上一审缺失的解析记录 |
| `Test-Path .git`（E1） | 环境限制 | no ⇒ E3 无 hash 可绑，已声明 |
| Glob `F:\Spec_Workflow\scripts\*.py`、`tools/spec_runner/*.md`（E1） | A-4 | dc_validator/step_enforce/m7_stats/repo_stats/console_gen 等 12 个脚本 + spec_runner README 存在 |

> 零发现项：无（本轮发现 7 项，见 §4）；未覆盖项：H-1/H-2 的运行时 PoC（属 Step 9，不在本轮）。

---

## 3. 断言复判

| 断言 | 复判 | 依据 |
| --- | --- | --- |
| A-1 脚手架模板 | ✅ 成立 | plugin.ts L14-L36 重读一致 |
| A-2 Host API 能力 | ✅ 成立 | plugin-host-api.md L31-L56 重读一致 |
| A-3 技能限制 | ✅ 成立 | manifest L51 + skills.ts L26/L78 重读一致 |
| A-4 Spec_Workflow 工具 | ✅ 成立 | SPEC_PROCESS L22-L115/L225-L288/L354-L400 + scripts Glob |
| A-5 40+ Agent | ✅ 成立但锚点二手 | tui-agent.ts 47 成员；见 F-R2-7 |
| A-6 版本冲突数字 | ✅ 数字正确 | 1.4.248 / 1.4.276 与源码常量一致 |
| B-1/B-2/B-3/B-4/B-5 | ✅ 推断合理 | 与 T1 事实相容 |
| C-1..C-5 | ✅ 决策可接受 | 方案 B 与能力矩阵匹配 |
| H-1/H-2 | ⏳ 保留 | 运行时边界，需 PoC（Step 9） |
| H-3/H-4/H-5 | ⏳ 保留 | 分发/版本/上游，非本轮阻断 |
| **H-6** | ❌ **应关闭** | 版本门禁已由 `pluginHostVersion()` 机制解决（F-R2-1），不应再留开放 |

---

## 4. 新发现（本轮）

| 编号 | 等级 | 内容 | 证据 | 建议回写（实现者执行） |
| --- | --- | --- | --- | --- |
| **F-R2-1** | **P2** | CONFLICT-1 仲裁**不完整**：一审只到"源码有实现"，未追到门禁取值机制。实际 `pluginHostVersion(appVersion)` 在 appVersion < `PLUGIN_SCHEMA_NEWEST_SINCE` 时把门禁抬到 newest since（plugin-host-version.ts L61-L65，注释 L54-L59 明说 dev build 保留旧 package version）；且 `validatePluginEngineFloor` 要求 engines.orca >= 所用字段 newest since（mcpServers ⇒ **>=1.4.276**）。故"以本仓源码构建为目标"**成立且有机制保障**，H-6 应关闭；§8/§9 应写明 engines.orca 具体下限而非"按实际支持版本" | E3：plugin-host-version.ts L27-L65；plugin-engine-floor.ts L94-L111；plugin-mcp-server-contribution.ts L12 | 关闭 H-6；§3.2 CONFLICT-1 补机制锚点；§8/§9 写 engines.orca >=1.4.276（或 validate 报告的计算下限）；PoC 仅保留 H-1/H-2 |
| F-R2-2 | P3 | F4 MCP TS SDK 行写作时**无解析记录**（官方 repo fetch 为空、搜索命中为 fork/镜像）；本轮已补 E1 记录（registry 1.32.2，MIT，gitHead 3b73021a），且本地 package.json L275 有 T1 依赖锚点 | E1：registry GET；E3：package.json L275 | F4 该行补 registry 解析记录 + gitHead + 本地 package.json 锚点；"MIT" 现已 T2 证实 |
| F-R2-3 | P3 | 锚点精度：events.subscribe 应 L32（非 L33）；hook contribution 范围应 L7-L31（非 L11-L29） | E3：plugin-host-api.md L32；plugin-hook-contribution.ts L7-L31 | 修正两处行号 |
| F-R2-4 | P3 | §0 验收终点用 P-001 自身作"真实 P 批次"验证插件，存在自指；可接受（dogfooding）但应显式声明自托管或另指一个小批次 | E4：§0 文本 | §0 加一句自托管声明或改指独立小批次 |
| F-R2-5 | P3 | §5 Kiro 行"Orca 已有 task DAG"缺 Orca 侧锚点；deps 仅为 OptionalString（L24），DAG/wave 语义在 dispatch，不能仅凭 deps 字段断言 | E3：orchestration-worker-start-params.ts L24 | 补 dispatch 锚点或把措辞降为"Orca 有 task deps 字段，调度语义见 orchestration dispatch" |
| F-R2-6 | P3 | U-1/PoC 缺具体验证命令（一审 N-P2 已提，本轮确认仍缺） | E4：§9/§11 | §9 补 PoC 命令（worker `child_process.spawn('python',…)`；MCP stdio 启动；`orca plugin validate` 读 engines floor） |
| F-R2-7 | P3 | A-5 引 Code Wiki（二手）而非一手 tui-agent.ts | E3：tui-agent.ts L1-L48 | A-5 改锚 tui-agent.ts L1-L48（47 成员） |

**诚实结果列**：发现 7 项（P1=0、P2=1、P3=6）；无定额化"必须发现问题"，零 P1 为真实结果。

---

## 5. 对一审（Nemotron-550B）发现的复核

| 一审编号 | 一审判级 | 本轮复判 | 说明 |
| --- | --- | --- | --- |
| N-F1（CONFLICT-1） | P2 | **保留并升级处置** → F-R2-1 | 一审处置"PoC+engines+降级"方向对，但缺机制锚点与具体下限；H-6 应关闭 |
| N-F2（外部仅 T2） | P3 | 保留 | 与本轮一致；MCP 行另见 F-R2-2 |
| N-F3（hooks since 高于 package） | P3 | **被 F-R2-1 取代** | 同源；机制已解释，不再单列 |
| N-质量①（§2.2 未写错误码） | P3 | **失效** | v0.2 L69 已含 exit 128 + fatal 文本；一审引用了过期状态 |
| N-质量②（F4 未给 URL+日期） | P3 | **部分错误** | Kiro/SpecKit/BMAD 行 L243-L246 已有 URL+日期；仅 MCP 行缺记录 → 归 F-R2-2 |
| N-质量③（H-6 与 CONFLICT-1 重复） | P3 | **被 F-R2-1 取代** | 正确处置是关闭 H-6，而非交叉引用 |
| N-质量④（U-1 缺验证命令） | P2 | **保留，降 P3** → F-R2-6 | 属 Step 3/9 计划缺口，非 Step 2 阻断 |

> 一审整体方向正确，但存在 2 处过期/错误引用与 1 处机制未追到底；本轮已纠正记录。

---

## 6. Step 2 门禁复判 (a)-(d)

| 门禁 | 复判 | 说明 |
| --- | --- | --- |
| (a) FALSIFIED 已改写 | ✅ | 无被证伪 A 类断言 |
| (b) CONFLICT 已仲裁 | ✅（需补强） | CONFLICT-1 已仲裁；F-R2-1 要求补机制与下限后更完整 |
| (c) 阻断断言双源 | ✅ | Orca 能力有文档+源码双锚；MCP 行本轮已补 E1 记录 |
| (d) 假设转 A/B/[待定] | ✅ | U/H 均登记；H-6 待关闭 |

---

## 7. 结论与放行条件

- **复审判定**：通过（有条件）。P1=0；Step 2 门禁 (a)-(d) 复判通过。
- **放行 Step 3 的条件**：实现者回写 **F-R2-1**（关闭 H-6、补版本门禁机制锚点、写明 engines.orca >=1.4.276 或 validate 计算下限）。
- **同批建议回写**：F-R2-2..F-R2-7（P3，不单独阻断）。
- **保留到后续步骤**：H-1/H-2（运行时 PoC，Step 9）；H-3/H-4/H-5（分发/版本/上游）。
- **RULE-5 合规**：复审者 Qwen4-Max ≠ 实现/一审 Nemotron-550B；新会话；单向标记，未改 RESEARCH 正文。

---

## 8. 给实现者的回写清单（单向）

1. §3.2 CONFLICT-1：补 `plugin-host-version.ts` L61-L65 + `plugin-engine-floor.ts` L94-L111 机制；说明 source build 门禁 = newest since。
2. §7 H-6：状态改"已关闭（T1 机制）"，保留 H-1/H-2 为 PoC。
3. §8/§9：engines.orca 下限写 >=1.4.276（mcpServers）或 `orca plugin validate` 报告的计算 floor；PoC 命令补齐（F-R2-6）。
4. §10 F4：MCP 行补 registry 解析记录（1.32.2 / MIT / gitHead 3b73021a）+ package.json L275 锚点。
5. §3.2/§7：修正 events.subscribe L32、hook 范围 L7-L31；A-5 改锚 tui-agent.ts。
6. §0：自托管声明；§5 Kiro 行补 Orca dispatch 锚点或降措辞。
7. §12 修订记录加 v0.3 行；§13 标题升级为"[已复核·异构 R2]"并链接本文件。

---

## 9. 签字

- 复审者：Qwen4-Max（异构第二会话）
- 日期：2026-12-08
- 判定：通过（有条件）；放行 Step 3 待 F-R2-1 回写
- 本文件为标记性产物，不含对 RESEARCH 正文的直接修改

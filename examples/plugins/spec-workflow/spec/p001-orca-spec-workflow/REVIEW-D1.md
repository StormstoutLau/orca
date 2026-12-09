---
id: p001-orca-spec-workflow-REVIEW-D1
type: discovery
version: 1.0
status: resolved
date: 2026-12-09
depends: [p001-orca-spec-workflow-DESIGN v1.2, p001-orca-spec-workflow-RESEARCH v0.6, SPEC-PROCESS v1.7.8]
upstream: null
reviewer: GLM-5.3-Flash（异构第二会话，全新上下文）
prior_review: 设计者自查（DESIGN §9；设计会话基座 DeepSeek-V4.1-Flash）
---

# P-001 DESIGN.md v1.2 独立复审（Step 4，RULE-5 异构）

> **复审对象**：`spec/p001-orca-spec-workflow/DESIGN.md` v1.2
> **复审者**：GLM-5.3-Flash（与设计会话不同模型家族、全新上下文取证）→ 满足 RULE-5 异质性
> **权限**：单向——本文件只标记问题与给出证据，**不改写 DESIGN 正文**；回写由实现者执行（→ DESIGN v1.3）
> **结论速览**：**PASS-WITH-FIXES**；P1=0 / P2=5 / P3=5；**放行 Step 5 的条件 = F-D1-1~F-D1-5 回写完成**

---

## 1. 复审方法

1. 全新上下文通读 DESIGN v1.2、RESEARCH v0.6、H1-H2-REAL、`poc/orca-plugin.json` 与 `poc/README.md`（E3/E1）。
2. 对版本门禁、hook `onError`、capabilities、settings 等关键断言做独立源码/文档重验（不信任设计自查）。
3. 与 `DESIGN_TEMPLATE.md` 逐节对照（§9 形态、§11.1 四元块、§11.2 Type-1/Type-2 处理）。
4. 内部一致性核查：错误码覆盖、缓存语义、Python 发现链、evidence 路径、输出上限、设置项。
5. 可行性缺口扫描：打包路径、依赖部署、配置传播。

**环境限制（诚实声明）**：`d:\orca-main` 非 git 仓库，E3 证据无法绑定 commit hash，按工作树快照出具；沿用 REVIEW-R2 声明。

---

## 2. 取证矩阵（RULE-6）

| 取证手段（等级） | 覆盖项 | 结果 |
| --- | --- | --- |
| 读 `plugin-mcp-server-contribution.ts` L12（E3） | D-12/I-9 | `PLUGIN_MCP_SERVERS_SINCE='1.4.276'`，与设计一致 |
| 读 `plugin-engine-floor.ts` L82-L111（E3） | A-6/D-12 | floor 机制属实：`engines.orca` ≥ 所用字段 newest since |
| 读 `docs/reference/plugin-manifest.md` L99-L102（E3） | F-D1-2 | `onError` 取 `pass`（默认 fail-open）/`deny`（fail-closed）；PoC 写死 `deny`，与 I-7 矛盾 |
| 读 `poc/orca-plugin.json` L26/L33-L36/L40-L45（E1） | F-D1-2/4/8 | `onError:"deny"`；mcpServers args 为开发机绝对路径；capabilities 无 `settings:own` |
| 读 DESIGN §4.2 vs §7（E3） | F-D1-1 | `EVIDENCE_READ_FAILED`/`AUDIT_FAILED` 在 §7 错误表缺席 |
| 读 DESIGN §3.4/§4.3/D-11（E3） | F-D1-3 | 5s TTL 与 30s 新鲜度语义冲突，deny 判据不可达 |
| 读 `plugin-manifest.md` L47/L205/L253（E3） | F-D1-8 | `contributes.settings` 与 `settings.get` 均要求 `settings:own` |
| 读 `F:\Spec_Workflow\tools\spec_runner\README.md` L28-L30（E1） | F-D1-9 | `gate --cmd` 为字符串命令面，需映射表装配规则 |
| 读 RESEARCH front-matter vs §12 修订表（E3） | F-D1-10 | front-matter `version: 0.4`，修订表已到 0.6（漂移） |
| Glob `tools/spec_runner/README.md`（E1） | A-4 | 存在 |

> 零发现项：无（本轮发现 10 项，见 §3）；未覆盖项：U-1~U-6/U-9/U-10 的实测（属 Step 5/9，不在本轮）。

---

## 3. 发现

| 编号 | 等级 | 内容 | 证据 | 建议回写（实现者执行） |
| --- | --- | --- | --- | --- |
| **F-D1-1** | **P2** | §7 错误表未覆盖 §4.2 声明的 `EVIDENCE_READ_FAILED` / `AUDIT_FAILED`；worker 级错误码在 MCP 层的映射未写明 | DESIGN §4.2 vs §7 | §7 补两行；注明 `GATE_EXIT_NONZERO` 属业务结果（`ok=false`）非协议错误；§4.2 补透传规则 |
| **F-D1-2** | **P2** | hook fail-open（I-7）未落到清单 `onError` 声明；PoC 用 `deny`，照抄会在 hook 抛错/超时时与 I-7 矛盾 | manifest.md L102；poc L26 | §4.1 明确生产清单 `agent.prompt.before` 用 `onError:"pass"`（deny 只来自 hook 返回 `{deny}`）；I-7 补清单层保证 |
| **F-D1-3** | **P2** | 缓存 5s TTL 与 30s 新鲜度语义含混：若 5s TTL 成立则 30s 判据永真、"stale→allow" 不可达；若 30s 成立则与 D-11"最多 5s 陈旧"矛盾 | DESIGN §3.4/§4.3/D-11 | 写死双层语义：面板/命令 5s TTL；hook deny 接受 ≤30s 的 gate 读数（避免 spawn） |
| **F-D1-4** | **P2** | mcpServers args 打包/安装后路径解析 + Python `mcp` SDK 依赖部署未处理且未登记未决项 | poc L33-L36；poc/README L73 自认 | 新增 U-9（路径解析）、U-10（依赖部署），四元块形态 |
| **F-D1-5** | **P2** | MCP server 如何获得 specRoot 等配置未定义（清单 `env` 为静态值，不承载用户设置） | DESIGN §3.3/§4.2/§4.3；poc L36 | §4.3 补"配置传播"：显式 `--root` > `SPEC_ROOT` env > `SPEC_ROOT_MISSING`；设置变更走 worker 显式传参 |
| F-D1-6 | P3 | §9 偏离模板勾选形态，缺"归因扭曲"检查项 | DESIGN §9；TEMPLATE §9；SPEC_PROCESS Step 4 要求 | §9 恢复三组 checkbox 并补归因扭曲自查 |
| F-D1-7 | P3 | Python 发现顺序三处口径不一（I-12 无 `py -3`；§10.1.7 无 pythonPath 优先级与裸 `python`） | DESIGN I-12/§10.1.2/§10.1.7 | 统一为单一发现链：`pythonPath` → `python` → `python3` → Windows 追加 `py -3` |
| F-D1-8 | P3 | 未声明 capabilities；`contributes.settings`/`settings.get` 要求 `settings:own`，PoC 缺失 | manifest.md L47/L205/L253；poc L40-L45 | §4.1 补生产 capabilities 最小集 |
| F-D1-9 | P3 | spec_runner `gate --cmd` 是字符串命令面，I-3/I-5 需落到 `--cmd` 装配规则 | spec_runner README L28-L30 | §10.1.5 补：gate/phase 名由内置映射表装配，禁止外部输入拼接 |
| F-D1-10 | P3 | 基线卫生：RESEARCH front-matter version=0.4 与修订表 0.6 漂移；H1-H2-REAL date 字段滞后于真机确认日 | RESEARCH L4 vs §12 | front-matter 升 0.6；H1-H2-REAL date 补正 |

**诚实结果列**：发现 10 项（P2=5、P3=5）；零 P1 为真实结果，非"必须凑数"。

---

## 4. 核实通过清单

- **版本门禁机制**（D-12/I-9）：`PLUGIN_MCP_SERVERS_SINCE='1.4.276'` + engine-floor 机制属实；A-6/F-R2-1 引用准确。
- **可追溯性**：§2.1/§9.1 全部条目映射 RESEARCH 断言（A-1/A-2/A-4/A-6、B-1/B-4、C-3/C-5）或真机证据（H-1/H-2）；唯一无锚点新增面 `py -3` 已并入 F-D1-7 统一。
- **模板符合性**：§11.1 四元块字段与顺序合规；§11.2 正确判定全 Type-2 不启动矩阵，且每项含被拒方案/理由/代价；ADR-0010 三问覆盖全部新增面。
- **范围纪律**：P-002（TaskContract/Verdict）明确不在本批；核心零改动；面板只读；evidence 只追加；不依赖 bundled skill。
- **安全不变式方向**：I-3（spawn args[]）/I-4（realpath 包含）/I-5（固定子命令）/I-7（fail-open）/I-11（输出上限）正确；H-1/H-2 真机证据链（SHA256+Authenticode+validate/check/dev load）足以支撑 Step 5 启动。

---

## 5. 结论与放行条件

- **复审判定**：PASS-WITH-FIXES（有条件通过）。
- **放行 Step 5 的条件**：实现者回写 **F-D1-1 ~ F-D1-5**（P2）。
- **同批建议回写**：F-D1-6 ~ F-D1-10（P3，不单独阻断）。
- **保留到后续步骤**：U-1~U-6/U-9/U-10（Step 5/9 实测项）；U-7/U-8（closed/deferred）。
- **RULE-5 合规**：复审者 GLM-5.3-Flash ≠ 设计会话基座（DeepSeek-V4.1-Flash）；全新上下文；单向标记，未直接改 DESIGN 正文。

---

## 6. 签字

- 复审者：GLM-5.3-Flash（异构第二会话）
- 日期：2026-12-09
- 判定：PASS-WITH-FIXES；放行 Step 5 待 F-D1-1~F-D1-5 回写完成
- 本文件为标记性产物，不含对 DESIGN 正文的直接修改

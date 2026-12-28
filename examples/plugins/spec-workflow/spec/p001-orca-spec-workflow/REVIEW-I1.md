---
id: p001-orca-spec-workflow-REVIEW-I1
type: discovery
version: 1.0
status: resolved
date: 2026-12-09
depends: [p001-orca-spec-workflow-IMPLEMENTATION v1.0, p001-orca-spec-workflow-DESIGN v1.4, SPEC-PROCESS v1.7.8]
upstream: null
reviewer: GLM-5.3-Flash（异构第二会话，全新上下文）
prior_review: 实施者自查（IMPLEMENTATION §9；实施会话基座 DeepSeek-V4.1-Flash）
---

# P-001 IMPLEMENTATION.md v1.0 独立复审（Step 6，RULE-5 异构）

> **复审对象**：`spec/p001-orca-spec-workflow/IMPLEMENTATION.md` v1.0
> **复审者**：GLM-5.3-Flash（与实施会话不同模型家族、全新上下文取证）→ 满足 RULE-5
> **权限**：单向——本文件只标记问题与给出证据，**不改写 IMPLEMENTATION 正文**；回写由实现者执行（→ IMPLEMENTATION v1.1 / DESIGN v1.5）
> **结论速览**：**PASS-WITH-FIXES**；P1=0 / P2=2 / P3=9；**放行 Step 9 的条件 = F-I1-1、F-I1-2 回写完成**

---

## 1. 复审方法

1. 全新上下文通读 IMPLEMENTATION v1.0、DESIGN v1.4、REVIEW-D1、`poc/orca-plugin.json`（E3/E1）。
2. 对所引外部锚点做独立源码重验：本机 site-packages 的 `mcp 2.3.0` / `filelock 3.24.3`；Orca docs 与 src；`F:\Spec_Workflow` runner/scripts（E3）。
3. 与 `IMPLEMENTATION_TEMPLATE.md` §1-§11 及 SPEC_PROCESS P-187/P-188（DC6）逐节对照。
4. 内部一致性：文件树↔模块↔步骤、CLI↔函数、错误码↔DESIGN §7、测试↔模块、设置键↔DESIGN §4.1。
5. 可行性推演：单根模型下的自管理归位、session 命名可达性、middleware 契约、hook 预算、清单校验兼容。

**环境限制（诚实声明）**：`d:\orca-main` 非 git 仓库，E3 证据无法绑定 commit hash，按工作树快照出具；沿用 REVIEW-D1 声明。

---

## 2. 取证矩阵（RULE-6）

| 取证手段（等级） | 覆盖项 | 结果 |
| --- | --- | --- |
| 读 mcp `server.py` / `exceptions.py` / `stdio.py`（E3） | §11 复用决策 | `class MCPServer` L157、`.tool()` L669、`run('stdio')` L404、ToolError→`is_error=True` L446-456 全部属实 |
| 读 mcp `context.py` L146-176 + `runner.py` L534-548（E3） | §3.7 middleware 方案 | ServerMiddleware 先于参数校验；middleware 抛 `MCPError(-32602)` 经 `handler_exception_to_error_data` 保留错误码到 wire——方案成立 |
| 读 filelock `_windows.py` / `_unix.py`（E3） | §3.5 | 双平台锁属实（msvcrt L48/L72；fcntl L18/L70） |
| 读 `spec_runner.py` L27/L35/L204-222/L962-974（E3+E1） | F-I1-2 | gate/gate-record flags 属实；`cmd_gate_record` 可独立建流（无 session_start 前置）；SID_RE `^[a-z0-9-]{1,64}$`；真实 sessions 文件名不以 batch 目录开头 → 前缀发现不成立 |
| 盘面实测：`d:\orca-main` 全树 + `F:\Spec_Workflow\spec\`（E1） | F-I1-1 | `d:\orca-main` 无 `SPEC_PROCESS.md`/`scripts/*.py`/`tools/`；`F:\Spec_Workflow\spec\` 56 个 batch 无 `p001-*` → 单根模型下自管理无可用 root |
| 读 Orca `plugin-host-api.md` L408/L420/L202-208 + `plugin-manifest.md` L102/L47/L205/L212/L241-245（E3） | §3.8/§3.11 | hook 2s 与 `agent.tool.after` 字段属实；确无 `panels.open`；SettingContribution 支持 `integer`/`minimum`/`maximum`；**hooks 无需能力**（L408）→ capabilities 注记失准（F-I1-10） |
| 读 `plugin-mcp-server-contribution.ts` L24-64/L73-79（E3） | §3.11 | args 原样透传；schema 一行/非空/trim/args≤64×4096 与 `__PYTHON__` 占位符及 `python` 均兼容 |
| 读 IMPLEMENTATION ↔ TEMPLATE/SPEC_PROCESS（E3） | F-I1-7 / DC6 | §11 五节齐全、决策陈述行 ×2、锚点格式合规；§3 部分瘦模块缺四部曲栏目 |
| 复跑 `dc_validator --check-reuse/--check-links`（E1） | DC6 | v1.0 落档时 0 违规 |

零发现项说明：无；未覆盖项：Step 9 真机与 TDD 实测（不在本轮）。

---

## 3. 发现

| 编号 | 等级 | 内容 | 证据 | 建议回写（实现者执行） |
| --- | --- | --- | --- | --- |
| **F-I1-1** | **P2** | 自管理 root/batch 归属未决：单根模型下无任何盘上 root 可同时满足文档、门禁脚本与 runner | IMPLEMENTATION L126/L174/L217-220；盘面实测（§2） | 双根模型：`specRoot`（工具根）+ `batchesDir`（批次根，默认 `<specRoot>/spec`）；P-001 自管理 `specRoot=F:\Spec_Workflow`、`batchesDir=D:\orca-main\spec`；gate 以批次四文档为 files 参数；复跑 E1 并注明所用 root |
| **F-I1-2** | **P2** | session 命名约定未定义，status 的 gate 读数前缀匹配不成立（真实 sessions 文件名不以 batch 目录开头） | IMPLEMENTATION L174/L220；adapter 模板 `{PREFIX}-{gate}-{yyyymmdd}`；spec_runner.py L35 SID_RE | §3.4 显式定义 `sid = f"{batch_dir}-{gate}-{yyyymmdd}"`（满足 SID_RE，PREFIX := batch_dir）；加 gate-record→status 闭环回归测试 |
| F-I1-3 | P3 | 依赖版本漂移：front-matter/§1 写 DESIGN v1.3，实为 v1.4 | IMPLEMENTATION L10/L19 vs DESIGN L4/L483 | depends/基于设计升至 DESIGN v1.5（本轮回写后）；§9.3 改「已回写完成」 |
| F-I1-4 | P3 | §3.2 新增错误码只列 3 个，漏 `PYTHON_EXIT_NONZERO`；「Step 8 回写」措辞过时 | IMPLEMENTATION L147 vs L328/L586 | 补第 4 码并改「已回写」 |
| F-I1-5 | P3 | §6 错误表缺 `PYTHON_EXIT_NONZERO` 行；其测试 `test_client.py` 不在 §8.1 | IMPLEMENTATION §6/§8.1 | §6 补行；测试归位 `worker.test.mjs` |
| F-I1-6 | P3 | §10 缺 `test_tools.py` 与 `schemas/*.schema.json` 生成步骤；§2.3 树无 `test/` 目录 | IMPLEMENTATION §2.3/§8.1/§10 | 补步骤/目录 |
| F-I1-7 | P3 | 模板形态不全：瘦模块缺「低效操作排除」栏；§8.1 列形态偏离模板（缺测试数/覆盖率目标） | TEMPLATE L60-83/L147-149 | 瘦模块补 1 行排除说明；§8.1 加覆盖率目标列 |
| F-I1-8 | P3 | hook 预算口径漂移（DESIGN 1.5s vs IMPLEMENTATION 1200ms）且未引 host 约束「deny 须在首个 await 前决策」 | DESIGN §3.4/§7 vs IMPLEMENTATION §3.8；host-api L408 | 统一 1500ms 并登记；注明 spawn 路径竞态属 fail-open 既定语义 |
| F-I1-9 | P3 | worker client 物理路径与 DESIGN §3.2 不一致且未入偏差表 | DESIGN L150 vs IMPLEMENTATION L83 | 补 DEV 行或统一（→ DESIGN v1.5 修 §3.2） |
| F-I1-10 | P3 | capabilities 注记失准：hooks 无需能力，`agent:read` 属过度声明 | host-api L408（no capability）vs DESIGN L213 | capabilities 收敛为 `settings:own`+`storage:own`（→ DESIGN v1.5） |
| F-I1-11 | P3 | ① §11.2 无「复杂度」字样（DC6 机械面扫描项）；② MCP `spec_gate` 无超时来源（读不到 Orca 设置） | dc_validator.py L591-592；IMPLEMENTATION §3.6/§4.2 | §11.2 补复杂度；§3.6 注明 MCP 侧固定 120000ms 默认 |

**诚实结果列**：发现 11 项（P2=2、P3=9）；零 P1 为真实结果。

---

## 4. 核实通过清单

- **mcp 2.3.0 全部锚点属实**：MCPServer/tool/run/ToolError→is_error/ServerMiddleware 先于校验/`MCPServer.middleware` 属性（L279-287）；middleware 抛 `MCPError(-32602)` 保留错误码到 wire——§3.7 方案成立。
- **filelock 3.24.3 双平台锁属实**；版本元数据（mcp 2.3.0/MIT/≥3.10；filelock 3.24.3/≥3.10）与文中一致。
- **Orca 锚点属实**：hook >2s、`agent.tool.after` 字段、`statusBar.update` 签名、确无 `panels.open`（DEV-1 成立）、onError/settings:own/SettingContribution/mcpServers 字段全对；args 原样透传（DEV-5 成立）；清单 schema 与占位符生成兼容。
- **Spec_Workflow 锚点属实**：runner VERSION/gate/gate-record；dc_validator 五个 `--check-*` 全存在；console_gen `--check`、repo_stats 可跑。
- **P-187/DC6 形态合规**：§11 五节、决策陈述行 ×2（`决策: Adopt`）、被拒候选理由+代价、锚点 `#Lx-Ly` 格式全部过验。
- **设计对齐**：模块↔DESIGN §3.2 一一对应；错误码覆盖 15/16（缺项见 F-I1-5）；I-1~I-12 全部有实施位置与验证方式；DEV-1~5 在 DESIGN v1.4 修订行确实存在；`python -m spec_workflow_mcp` 与 pyproject 布局自洽。
- **安全不变式方向全对**：argv-only、realpath 包含+设备名拒绝、白名单、输出上限、onError:pass fail-open、evidence 只追加+filelock。

---

## 5. 结论与放行条件

- **复审判定**：PASS-WITH-FIXES（有条件通过）。
- **放行 Step 9 的条件**：实现者回写 **F-I1-1、F-I1-2**（P2）。
- **同批建议回写**：F-I1-3 ~ F-I1-11（P3，不单独阻断）。
- **保留到后续步骤**：U-3/U-4/U-5/U-6/U-9/U-10 的 Step 9 实测项。
- **RULE-5 合规**：复审者 GLM-5.3-Flash ≠ 实施会话基座（DeepSeek-V4.1-Flash）；全新上下文；单向标记，未直接改 IMPLEMENTATION 正文。

---

## 6. 签字

- 复审者：GLM-5.3-Flash（异构第二会话）
- 日期：2026-12-09
- 判定：PASS-WITH-FIXES；放行 Step 9 待 F-I1-1/F-I1-2 回写完成
- 本文件为标记性产物，不含对 IMPLEMENTATION 正文的直接修改

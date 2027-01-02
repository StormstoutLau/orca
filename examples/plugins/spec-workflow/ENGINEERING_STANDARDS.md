---
id: spec-workflow-ENGINEERING-STANDARDS
type: process-spec
version: 1.2
status: active
date: 2027-01-01
depends: 'SPEC-PROCESS v1.8.2, ORCA-AGENTS, p004-engineering-standards-RESEARCH v1.0, p005-evidence-mapper-RESEARCH v1.0'
upstream: null
---

# Spec Workflow 项目工程规范（当前项目单一入口）

> **适用范围**：`examples/plugins/spec-workflow/` 插件项目与 `D:\orca-main` 主仓的集成改动。
> **建立批次**：P-004 `p004-engineering-standards`（T1 完整管线）
> **维护规则**：规则变更须走 T1 批次并同步本文件；与上游规范冲突时按 §1 权威层级裁决。

---

## 1. 权威层级

| 优先级 | 来源                                                                                   | 约束范围                                                                               |
| ------ | -------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| 1      | `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2 + `F:\Spec_Workflow\scripts\dc_validator.py` | 10 步流程、T1/T3 档位、RULE-1~6、E1-E5 取证、DC1-DC6 文档契约、模板                    |
| 2      | `D:\orca-main\AGENTS.md`、`docs/STYLEGUIDE.md`、`package.json`                         | Orca 主仓工程规则：测试节制、后台启动、禁止 raw tsc/vitest、check:changed、UI/设计系统 |
| 3      | 本文件 `ENGINEERING_STANDARDS.md`                                                      | 插件项目落点、命令清单、主仓集成边界                                                   |
| 4      | 批次文档（`spec/<batch>/RESEARCH.md` 等）                                              | 单批目标、设计、实施与验收读数                                                         |

- F 盘 `dc_validator.py` 是**全量文档契约权威**（本机复核）；仓内 `impl/scripts/check_spec_docs.py` 是**可移植子集**（CI 使用），不声称替代全量校验。
- 主仓规则不得被本文件削弱；本文件只做映射与补充。

---

## 2. 批次与文档契约

### 2.1 批次档位（档位定义源自 F 盘 v1.7.0；权威文档 v1.8.2 保留该节）

| 档位        | 适用                                                 | 必需产出                                                                                                                               |
| ----------- | ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| T1 完整管线 | 新 feature、契约/门禁/运行时改动、真值源变更         | `RESEARCH → DESIGN → IMPLEMENTATION → CHECKLIST` 四文档 + 偶数步 Review + 三校验器 + 测试 + 证据矩阵 + `PROGRESS.md` + `ACCEPTANCE.md` |
| T3 轻批     | Layer-0 纯文档/视图或测试-only、不改运行时/接口/门禁 | 1 份 `RESEARCH.md`（含档位与裁剪理由）+ 待办/结论；无四文档                                                                            |

- 判档无法确认时按 T1 处理（fail-closed）；T3 声明须写裁剪理由。
- 批次目录：`examples/plugins/spec-workflow/spec/<pNNN-kebab>/`；P-004 起新批次按 T1 执行。

### 2.2 文档契约（DC 子集 + F 盘全量）

| 规则 | 要求                                                                                                                                                                                                                                                            |
| ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| DC1  | front-matter 七字段：`id/type/version/status/date/depends/upstream`                                                                                                                                                                                             |
| DC2  | `type` 词表：`adr/design/discovery/framework/process-spec/template`；`status` 按 type 词表（`design` = draft/in-review/verified/superseded；`discovery` = open/resolved/toolized；`process-spec` = active/deprecated；CHECKLIST 用 pending/accepting/accepted） |
| DC5  | 头部声明行（`**基于设计/基于实施/基于调研/...**`）中的链接版本 `vX.Y` = 目标 front-matter `version`                                                                                                                                                             |
| DC6  | `IMPLEMENTATION.md` 写 `外部复用: N/A（理由）` 或 §11 五节（外部方案扫描/源码级锚点/复用决策/集成与回退/验证锚点）                                                                                                                                              |
| M4   | CHECKLIST `### 10.1 验收统计` 八类行 + 总计行，纯整数且算术自洽（行：总数=通过+失败+待办；总计=类行求和）                                                                                                                                                       |
| M5   | 仓内相对链接可解析（忽略代码跨度/围栏/引文/外链/占位符）                                                                                                                                                                                                        |

- 新批次从 `F:\Spec_Workflow\spec\templates\` 对应模板起草；无 front-matter 的日志/README 不属 DC 文档（跳过）。
- 四文档头部保留 `> **Spec 步骤**: Step N` 声明行。

### 2.3 Review 与证据（RULE-1~6）

- 偶数步 Review 必须在文档完稿后的独立 pass 执行并记录；单 Agent 自查须显式声明（RULE-4），不得声称满足 RULE-5 异基座审查。
- 证据分级 E1-E5：E1 可重放命令、E2 半自动、E3 读码、E4 推断、E5 未执行；E5 只能出现在未覆盖清单。
- Step 10 验收报告须含取证矩阵（审计项 ↔ 证据双向映射）与 ADD 四阶段；统计来自逐项核对（RULE-2）。
- TDD：代码/fixture 改动先写会失败的测试（红）并记录读数，再实现（绿）；仅文档改动写 `N/A + 理由`。

---

## 3. 代码 / 测试 / 格式门禁

| 门禁                   | 命令                                                                                                                                                                | 通过判据                            |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| Python 单测            | `python -m unittest discover -s examples/plugins/spec-workflow/impl/mcp/tests -v`                                                                                   | 全通过，无 skip/todo                |
| Node worker 测试       | `node --test examples/plugins/spec-workflow/impl/plugin/test/worker.test.mjs`                                                                                       | 全通过                              |
| 文档契约（可移植子集） | `python examples/plugins/spec-workflow/impl/scripts/check_spec_docs.py examples/plugins/spec-workflow/spec examples/plugins/spec-workflow/ENGINEERING_STANDARDS.md` | exit 0；CI 同命令                   |
| 文档契约（F 盘全量）   | `python F:\Spec_Workflow\scripts\dc_validator.py --check-all <文档...>`                                                                                             | 0 违规（本机提交前）                |
| 格式                   | `corepack pnpm exec oxfmt --write <files>` / `--check`                                                                                                              | 变更文件格式一致                    |
| 静态检查               | `corepack pnpm exec oxlint <paths>`                                                                                                                                 | 0 warnings / 0 errors               |
| 变更检查               | `ORCA_BACKGROUND_LAUNCH=1 corepack pnpm check:changed`                                                                                                              | 推送前一次通过                      |
| 插件清单               | `orca plugin validate impl/plugin --json` / `orca plugin check impl/plugin --json`                                                                                  | valid=true / 0 issues（涉及清单时） |

- **测试节制（Orca AGENTS）**：不默认新增测试；仅当能命名数据丢失/安全/竞态/线协议或解析器/跨平台路径缺陷时新增，并优先补进既有测试文件。新增 Node 测试文件必须登记 `config/scripts/ci/unit-selection/check-test-file-runners.mjs` 的 `TEST_RUNNERS`；Python 测试放 `impl/mcp/tests/test_*.py` 自动被 discover 收集。
- **禁止**：`tsc`/`npx tsc`/裸 `vitest`/`npx vitest`；用 `pnpm tc:node|tc:web|tc:cli`、`pnpm test <file> --maxWorkers=2`。
- **提交前**：`pnpm check:changed` 只跑一次；禁止 `--no-verify`；失败两次先停下报告。
- **UI**：涉及渲染器/面板时遵循 `docs/STYLEGUIDE.md` 与 `src/renderer/src/assets/main.css` 令牌；Orca UI 验证用 `$electron` + CDP，不用 computer-use。

---

## 4. 证据与验收

- 每次真机/命令验证记录**命令 + 实际读数 + 日期**；写入对应批次 `DEVLOG.md`、`ACCEPTANCE.md` 或 `evidence/`。
- 门禁执行：`python -m spec_workflow_mcp gate --name dc-validator|repo-stats --batch <batch>` 或插件 `spec_gate`；审计：`spec_audit --phase all|structure|reuse|namespace`；记录落 `F:\Spec_Workflow\tools\spec_runner\sessions/`。
- RPC 产物导入：`python -m spec_workflow_mcp import-rpc-evidence --path <agent-out|run目录|.agent-run.json> --batch <batch>`（或 MCP `spec_import_rpc_evidence`），映射为 `kind: cluster.task`（`station/stationSource/host/instance/traceId/model/runId/digest`；`stationSource` 四档 `loaded_snapshot`/`egress_pick`/`explicit`/`unknown`，`egress_pick` 取 `chosen` 回退 `route_station`；`host` ← `exec_host`、`instance` ← `instance_id`→`session_id`、`traceId` ← `trace_id`，缺失诚实 `unknown`；`--station` 仅显式兜底），按 `runId` 幂等去重且重复导入不改写既有归属。
- OCR 产物导入：`python -m spec_workflow_mcp import-ocr-evidence --path <result.json|report.sarif|目录> --batch <batch>`（或 MCP `spec_import_ocr_evidence`），映射为 `kind: ocr.review`（`runId/digest/ocrStatus/findings/disposition/usage/warnings`），按 `runId` 幂等去重；SARIF `partial`/`skipped` 映射为 `ok`（附 warnings），`error` 无法区分 critical/high（记 `high`），状态/严重度敏感场景优先 JSON。
- 交付前检查：四文档 0 违规、测试绿、格式/静态检查绿、`check:changed` 绿、工作树仅含本批变更、提交已推送 fork。
- 单 Agent 会话无法提供异基座复审时，在 `REVIEWS.md`/`ACCEPTANCE.md` 如实列为未覆盖项（E5），不得伪造 ✅。

---

## 5. 跨平台 / 远程 / 移动 / 文件夹工作区（第一公民）

- **跨平台**：Windows/macOS/Linux 路径用 `pathlib`/`path.join`；脚本避免 shell 拼接；CI matrix 覆盖 3 OS × Python 3.10/3.13（插件 workflow）。
- **远程主机 / WSL / SSH**：插件 P-001 范围不支持远程 MCP/worker；涉及远程行为须在设计显式声明或另行提案（如 g4 上游提案）。
- **移动**：插件 UI/面板改动须考虑移动端只读呈现约束（遵循 Orca 既有组件与响应式规则）。
- **文件夹工作区**：不假设所有工作区是 git worktree；`batchesDir` 可指向外部目录，路径校验用 realpath 包含检查。
- **后台运行**：测试/agent 启动 Orca 必须 `ORCA_BACKGROUND_LAUNCH=1`，不抢焦点、不 show/bringToFront；用隐藏渲染器 CDP 截图。

---

## 6. 提交与发布

- 提交信息使用 conventional commits（`feat|fix|docs|chore|test` + scope + 摘要），中文说明可写入正文。
- 推送目标：fork `origin`（`ssh://git@ssh.github.com:443/StormstoutLau/orca.git`）；设置 `GIT_NO_LAZY_FETCH=1` 避免部分克隆惰性抓取。
- 不提交临时脚本/截图/缓存（`.build/` 等）；不提交真实密钥/配置（仅 `impl/`、`spec/` 与插件 workflow 属于本批范围）。
- 涉及清单/插件行为变更后跑 `orca plugin validate/check`；涉及 CI 变更后观察 `spec-workflow-plugin` matrix。

---

## 7. 主仓集成边界（D:\orca-main）

- **允许改动**：`examples/plugins/spec-workflow/**` 与 `.github/workflows/spec-workflow-plugin.yml`（以及确有必要且属插件范围的配置）。
- **禁止改动**：Orca 核心 `src/**`、主仓根 `AGENTS.md`、`docs/STYLEGUIDE.md`、根 `package.json`/lockfile（除非单独上游提案/批次并说明理由）。
- **上游同步**：fork 与上游差异保持纯新增/插件目录内；不把旧快照残留带回主仓；同步前按 P-002 §7.1 流程备份/校验。
- **根检查权威**：主仓 `check:changed`、lint-staged、CI 仍是主仓工程门禁；插件 CI 不替代根检查，两者都需通过。
- **Spec 真值源**：插件不复制 Spec 规则数据库；批次文档/JSONL 与 `F:\Spec_Workflow` 工具为真值源；插件存储仅缓存/fallback。

---

## 8. 命令清单（复制即用）

```powershell
# 文档契约（可移植子集，CI 同命令）
python examples/plugins/spec-workflow/impl/scripts/check_spec_docs.py `
  examples/plugins/spec-workflow/spec `
  examples/plugins/spec-workflow/ENGINEERING_STANDARDS.md

# F 盘全量复核（本机）
& 'C:\ProgramData\Anaconda3\python.exe' F:\Spec_Workflow\scripts\dc_validator.py --check-all `
  (Get-ChildItem D:\orca-main\examples\plugins\spec-workflow\spec -Recurse -Filter *.md | ForEach-Object FullName) `
  D:\orca-main\examples\plugins\spec-workflow\ENGINEERING_STANDARDS.md

# 插件测试
python -m unittest discover -s examples/plugins/spec-workflow/impl/mcp/tests -v
node --test examples/plugins/spec-workflow/impl/plugin/test/worker.test.mjs

# RPC agent-out 产物 → Spec evidence（按 runId 幂等）
python -m spec_workflow_mcp import-rpc-evidence --path D:\orca-main\agent-out --batch <batch> --json

# OCR review 产物 → Spec evidence（按 runId 幂等）
python -m spec_workflow_mcp import-ocr-evidence --path <result.json|report.sarif|dir> --batch <batch> --json

# 主仓变更检查（推送前一次）
$env:ORCA_BACKGROUND_LAUNCH='1'; corepack pnpm check:changed
```

---

## 9. 违规处置

| 违规                                   | 处置                                                      |
| -------------------------------------- | --------------------------------------------------------- |
| 文档契约 P1（front-matter/§10.1 算术） | 阻断提交/CI；修复后重跑子集 + F 盘校验                    |
| 文档契约 P2（断链/版本引用/DC6 形态）  | 阻断 CI；同批修复或登记豁免理由（不静默跳过）             |
| 测试/格式/静态检查失败                 | 修复根因后重跑；连续两次失败停下报告，不绕过              |
| 单 Agent 自查未做异基座复审            | 在评审/验收显式标注 RULE-5 未满足，列入待办；不得声称通过 |
| 主仓核心需改动                         | 停止并改走上游提案/新批次，不扩本批边界                   |

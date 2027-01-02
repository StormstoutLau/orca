# P-001 开发日志（DEVLOG）

> 批次：`p001-orca-spec-workflow`（Orca × Spec Workflow 适配层）
> 时间跨度：2026-12-08 ~ 2026-12-31
> 会话基座：调研/设计/实施主体 = DeepSeek-V4.1-Flash；Step 4/6 独立复审与 Step 10 自评 = GLM-5.3-Flash（RULE-5 异构）

## 时间线

| 日期  | 步骤       | 事件与读数                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| ----- | ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 12-08 | Step 1-2   | RESEARCH v0.1~v0.6；PoC 离线 21/21；R1（Nemotron）/R2（Qwen4-Max）复审；F-R2-1 回写关闭 H-6                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| 12-08 | H-1/H-2    | 源码构建 CLI/orcad；`plugin validate/check` 通过；orcad 无 PluginService                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| 12-09 | H-1/H-2    | 安装版 v1.4.299（SHA256+Authenticode 校验）真机确认：worker `spawnSync('python')`、MCP 注入 `env=ok`；H-1/H-2 关闭                                                                                                                                                                                                                                                                                                                                                                                                                            |
| 12-09 | Step 3-4   | DESIGN v1.0→v1.3；REVIEW-D1（GLM 异构）PASS-WITH-FIXES：P1=0/P2=5/P3=5，全部回写                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| 12-09 | Step 5     | 外部复用取证（mcp 2.3.0 MCPServer、filelock 3.24.3、E2 冒烟）；IMPLEMENTATION v1.0 + §11 五节；DC6/链接 0 违规；实施偏差 DEV-1~5 回写 DESIGN v1.4                                                                                                                                                                                                                                                                                                                                                                                             |
| 12-09 | Step 6     | REVIEW-I1（GLM 异构）PASS-WITH-FIXES：P1=0/P2=2/P3=9；双根模型 batchesDir、session 命名 sid 回写；IMPLEMENTATION v1.1 + DESIGN v1.5                                                                                                                                                                                                                                                                                                                                                                                                           |
| 12-09 | Step 7     | CHECKLIST v1.0：95 项（DoR/DoD），DC `--check-all` 0 违规                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| 12-09 | Step 8     | 机械校验修复 RESEARCH DC2 type；三对一致性对读 17/18 通过；统计 95=17+0+78                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| 12-09 | Step 9     | TDD 红 6 errors → 绿 Python 25/25 + Node 4/4；oxlint 0/0；真机 validate/check/dev load running/MCP initialize/面板截图/hooks continue                                                                                                                                                                                                                                                                                                                                                                                                         |
| 12-09 | Step 10    | E2 边界取证、卸载演练（I-10）、ADD 四阶段、取证矩阵；ACCEPTANCE.md；统计 95=80+0+15；有条件通过                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| 12-09 | RULE-5     | Qwen4-Max 异构复审 **BLOCK**：P1=INV-12 发现链未实现；P2×5（F-A1 误判/坏行报数/统计漂移/证据工件/弱断言）；P3×2。修复：`resolvePython` 链、64KB 对抗单测、坏行 warnings、工件归档、limit 夹紧与穿越向量；重评 4.4/B；Python 30/30 + Node 6/6                                                                                                                                                                                                                                                                                                  |
| 12-09 | 真机补验   | 官方 `settings.set`（`spec.configure`）配置 root；strict fresh-fail → deny、fresh-pass → continue；`plugin shot --act` 刷新 ok；三命令经共享实现验证；evidence 主路径新增行；status p95 1.4ms；Python 30/30 + Node 10/10；统计 95=91+0+4                                                                                                                                                                                                                                                                                                      |
| 12-09 | 面板修复   | UI 报 `spec_workflow_mcp is not installed for this Python`：GUI PATH 把 `python` 解析到 Python 3.12（无包）。修复：`resolvePython` 增加 import 探针；清单默认 `pythonPath` 写绝对 Anaconda 路径；修正 Orca 持久化 settings 与 MCP command（已备份）。复验面板 `P-001/Step 7/gate passed/evidence 1`                                                                                                                                                                                                                                           |
| 12-09 | P0 收口    | 可移植清单（`python -m spec_workflow_mcp`、无绝对 env、无 publisher）+ 配置传播（worker 写 `%APPDATA%\orca-spec-workflow\config.json`，MCP 读取，`SPEC_WORKFLOW_CONFIG` 可覆盖）+ `resolvePython` import 探针；install 脚本、MIT LICENSE/README、pyproject 元数据；CI matrix（ubuntu/macos/windows × Py3.10/3.13）。本地 Python 31/31、Node 11/11、`plugin validate` valid=true                                                                                                                                                               |
| 12-09 | 仓库迁移   | Orca 根目录守卫拒绝新增顶层 `impl`/`spec` → 迁移到 `examples/plugins/spec-workflow/{impl,spec}`，同步 manifest repository 与 CI paths；oxfmt/oxlint 修正；移除误提交的 `.orca` 类型与 egg-info。PR #1 合并（b4c8964），修复提交 f1dff88                                                                                                                                                                                                                                                                                                       |
| 12-09 | Git 恢复   | `github.com` 的 HTTPS git 通道被重置 → 改用 `ssh.github.com:443`；`main` 以 `--depth=1 --filter=blob:none` 部分克隆接入并跟踪 `origin/main`；repo-local `core.autocrlf=false`、`gc.auto=0`（避免 CRLF 误报与 auto-gc 卡顿）                                                                                                                                                                                                                                                                                                                   |
| 12-09 | CI 读数    | `spec-workflow-plugin` matrix（run 48285952965）：ubuntu 3.10/3.13、windows 3.10/3.13 通过；macOS 两作业排队 25 分钟后被 GitHub 取消（runner 不可用，非测试失败）；main push lint 与 blocking guards 通过                                                                                                                                                                                                                                                                                                                                     |
| 12-09 | 设置修复   | 批次路径迁移后同步：插件设置 `batchesDir`、全局 `devPluginPaths`（payload+sha256+revision）、bot-tools MCP 参数/env、便携 config。重启 Orca：因清单变更需重新审批（ap1-d3a9c4ed…，权限不变）；editable 包仍指旧路径 → 新路径重装；`spec.status` 返回 `P-001 / Step 7 / gate passed / evidence 1`，面板截图无错误                                                                                                                                                                                                                              |
| 12-09 | 开发版启动 | `pnpm dev` 连续失败：先报 Electron dist 缺失、GitHub 下载超时；恢复后仍报 `[profile-state]`。最小 Electron 探针定位：`ELECTRON_FORCE_IS_PACKAGED=true` 使 `app.isPackaged=true`，worker 被解析到 `resources/app.asar/out/main/...` 后退出。修复：缓存恢复 Electron 45.6.1 + `path.txt`、持久化 `ELECTRON_CACHE`/`ELECTRON_MIRROR`、移除强打包变量。dev 实例 ready，插件 running，`spec.status` = P-001/Step 7/gate passed，面板截图无错误                                                                                                     |
| 12-09 | 开发版闪退 | dev 运行中 Rolldown 多线程 `oxc_allocator out of memory`，Electron 以 `-1073740791`（`0xC0000409` fail-fast）退出。Windows Event 2004：node.exe 9.44GB + Trae CN 约 6GB，提交内存不足。判定为构建 OOM（非插件问题）；清理残留实例。缓解参数 `ORCA_DEV_BUNDLED=0`（旧基线 v1.4.299；v1.4.324+ 见 P-002 §7.4）、单实例、限制并发/内存；尚未复跑验证                                                                                                                                                                                             |
| 12-09 | 缓解复跑   | `ORCA_DEV_BUNDLED=0`（旧基线 v1.4.299）+ `NODE_OPTIONS=--max-old-space-size=4096` + 单实例，直接执行三段 dev 脚本（绕过 pnpm 每次 install）。运行约 10 分钟无 OOM：node 峰值约 0.83GB、Electron 约 0.43GB；插件 running，`spec.status` = P-001/Step 7/gate passed。`graphState` 仍 unavailable，`plugin shot` 超时（隐藏窗口 + 非打包渲染器），RPC 验证通过；实例已停止                                                                                                                                                                       |
| 12-28 | 对齐上游   | 上游最新正式版 `v1.4.324`（12-27）；fork 基线 `6b1314b8`（12-07）落后 11,229 commits / 28 个 release。方案 A：备份并 restore 10 个旧快照残留 → 提交文档 `9e8ec79` → GitHub API 以 `v1.4.324` tree 为 base 重放 75 个新增文件 → fork main `d180f392`；备份 tag `backup/pre-v1.4.324`；相对上游仅 75 files +7,556 insertions                                                                                                                                                                                                                    |
| 12-28 | 升级验证   | `pnpm install --frozen-lockfile`（npmmirror 临时 registry）：Electron 45.6.1→45.8.2、Vite 8.4.1→8.4.4、rolldown 新增 1.5.1（electron-vite 仍 1.2.16）。Python 31/31、Node 11/11；后台 dev 运行 10.6 分钟无 OOM：node ~842MB、Electron 合计 ~1.4GB；插件 running，`spec.status` = P-001/Step 7/gate passed/evidence 1；实例已停止                                                                                                                                                                                                              |
| 12-28 | 去重复跑   | `pnpm-workspace.yaml` `overrides` 加 `rolldown: 1.5.1`（pnpm 12 不读 `package.json` 的 `pnpm` 字段）；lockfile 移除 1.2.16 条目；electron-vite 与 vite 均解析到 `rolldown@1.5.1`。复跑 10.4 分钟无 OOM：node ~850MB、Electron 合计 ~1.3GB（主进程 ~390MB、renderer ~519MB）；插件 running，`spec.status` = P-001/Step 7/gate passed/evidence 1；实例已停止                                                                                                                                                                                    |
| 12-30 | 回归验证   | `corepack pnpm check:changed --base=2aeb16b2` 触发 63 项：62 通过、1 失败（`test file runners`：`worker.test.mjs` 未被任何 runner 收集）；在 `TEST_RUNNERS` 登记 `spec-workflow-plugin.yml` 的 `node --test` runner 后复跑 64/64 通过（57.8s）；提交 `8ae9d7bc` 并推送。另：默认基线 `origin/main` 下仅检查到未跟踪的 `.codebuddy/settings.local.json`，已按 oxfmt 格式化                                                                                                                                                                     |
| 12-30 | CI 回填    | 以 CI run 48285952965 回填 COMPAT-2（Linux）/COMPAT-5（Py3.10/3.13）为通过（ubuntu/windows × 3.10/3.13 四作业成功）；验收统计 95=91+0+4 → 95=93+0+2；剩余待办 macOS（COMPAT-3）与 PERF-5 纯净首屏                                                                                                                                                                                                                                                                                                                                             |
| 12-31 | P-003 修正 | 替换“3 类常驻角色 + 任务级临时 agent”提案：改为前沿闭源指挥（CodeBuddy/Claude，规划/裁决/疑难）+ 开源/本地执行（RPC 任务卡）+ OpenCodeReview 确定性审查臂 + 异构评审；外部锚点 Delegent（-67%/-59%）、TokenArb（-34~65%）、Humanize、Adversarial Review、OpenCodeReview（2.17× SEM-F1、5–15× 少 token）；常驻只保留 1 个指挥/入口 Bot。详见 `../p003-task-collaboration/RESEARCH.md` §10                                                                                                                                                      |
| 12-31 | P-003 追加 | v1.2：借 RPC 框架派发子代理（agent-cli task/split/batch/review + 任务卡 accept/readonly 锁）；评估三站异构基座（mistral-5-nano/qwen3.8-flash-next/glm-5.3-flash，Mistral/Qwen/GLM 三族）内存可行，但需停 StrixFold dsv41 pair、重配隧道/cc-switch、补 ROUTE_TABLE/JUDGE_TABLE；详见 `../p003-task-collaboration/RESEARCH.md` §11                                                                                                                                                                                                              |
| 12-31 | P-002 补档 | v1.3：§7.1 前补「上游版本更新评估（12-27）」（基线落后 v1.4.324 11,229 commits/28 release、main 领先 1,640/落后 12、1.4.214 占位号、发布亮点、兼容检查、依赖差异）；修正 §7 未完成验证（overrides 已完成）与 §0 第 5 条过期表述                                                                                                                                                                                                                                                                                                               |
| 12-31 | P-003 补档 | v1.3：§12 补档 New Agent vs New Bot 功能价值分析；§13 补档 RPC 原生派发 vs Orca 编排的优点与不可替代性（人的决策面、组织身份与多入口、代码生命周期；吸收协议与结果，不接管调度器与引擎）                                                                                                                                                                                                                                                                                                                                                      |
| 12-31 | P1 验证    | P-003 P1 单 Bot 全流程：dev 用默认 bundled 模式（`ORCA_DEV_BUNDLED=0` 在 v1.4.324 下渲染器因 `agent-hook-relay.ts` 引入 `node:crypto` 被 Vite 外部化而崩溃）；创建 `Spec Commander`（claude/sonnet-5/full-access），写入 SOUL.md、`skillProjects=[orca-main]`、`hostMcpServers=true`、`strictGate=true`；Bot 调用 `spec_status/spec_step/spec_gate/spec_audit/spec_evidence` 全部成功，gate 记录落盘 `F:\Spec_Workflow\tools\spec_runner\sessions\p001-orca-spec-workflow-dc-validator-20261231.jsonl`（22:16:40 pass）；`evidenceCount` 仍 1 |
| 12-31 | P1 缺口    | 自动 evidence 未新增：Bot 走 structured session，子进程环境删除 `ORCA_PANE_KEY`（`structured-session-child-env.ts:35-46`），`claude-hook.cmd` 直接退出，`agent.tool.after` 不触发；需新增显式 evidence 写入工具（见 P-003 §14.3）；另 `spec.status.strict` 硬编码 false（`spec_service.py:205`）                                                                                                                                                                                                                                              |
| 12-31 | P1 修正    | g1+g2：新增第 6 个 MCP 工具 `spec_record_evidence`（只追加，字段白名单，返回 id/evidenceCount；SOUL.md 每步调用）；`SpecStatus.strict` 改读便携 config `strictGate`（worker activate/`spec.configure` 写入）；Python 34/34、Node 11/11。真机 Bot 复跑：strict=true，evidenceCount 1→2（`ev-5780ca15248d`，kind=agent.step，files=CHECKLIST.md），gate 2026-12-31T23:38:30+08:00 passed、warnings=[]；g3：P-002 v1.4 §7.4 标注 `ORCA_DEV_BUNDLED=0` 仅旧基线（v1.4.324 下渲染器 `node:crypto` 外部化崩溃）                                     |

## 决策依据（12-09 P0 收口与开发版排障）

1. **仓库位置**：Orca CI 根目录守卫拒绝新增顶层条目 → 采用 `examples/plugins/spec-workflow/`，保持 `impl/`、`spec/` 内部相对结构不变，避免改动文档内相对引用。
2. **提交通道**：`github.com` HTTPS git 持续 `Connection was reset`，且仓库约 4.3 GB → 用 GitHub Git Data API 生成 commit（等价 push）；本地恢复改用 `ssh.github.com:443` + `--depth=1 --filter=blob:none` 部分克隆。
3. **本地仓库修复**：`core.autocrlf=false` 消除「字节相同却报 modified」的 CRLF 假阳性；`gc.auto=0` 规避 partial clone 下 auto-gc 卡顿。
4. **设置迁移**：批次目录移动后同步四处——插件 `plugins-data/settings.json`、全局 `devPluginPaths`（含 sha256/revision）、`bot-tools` MCP env/args、`%APPDATA%\orca-spec-workflow\config.json`；前两者分别按 PluginKvStore 与 profile-state 文档格式写入并校验哈希。
5. **macOS 判定**：两个 macOS job 排队 25 分钟后被取消且无步骤日志 → 判定为 runner 不可用而非测试失败，保留待办，不以「跳过」记通过。
6. **插件授权**：清单变更导致 fingerprint 变化 → 按同权限重新授权并记录指纹；不对 PoC 插件做未经请求的卸载。
7. **Electron 恢复**：本机缓存已有官方 `electron-v45.6.1-win32-x64.zip`，GitHub 不可达 → 离线解压到 `node_modules/electron/dist` 并补 `path.txt`，避免 151MB 重下载；同时持久化 `ELECTRON_CACHE` 与 npmmirror。
8. **启动失败定位**：`profile-state` 通用文案掩盖了真实 `MODULE_NOT_FOUND` → 临时打印原始错误 + 最小 Electron 探针（直接 spawn built worker）分层定位；真实 DB 初始化返回 `ok:true, revision:0`，排除 DB/worker 本身。
9. **不改核心代码**：根因是环境变量触发 Electron `isPackaged` 误判（Windows 实现为 exe 名 ≠ `electron.exe`，`ELECTRON_FORCE_IS_PACKAGED` 则直接短路为 true）→ 清环境变量即可，不 patch Orca 源码。
10. **闪退判定**：Windows Event 2004 直接点名 node.exe 占用 9.44GB、提交内存不足，Rolldown 报 `oxc_allocator out of memory` → 判为构建 OOM，而非插件/业务逻辑故障。
11. **缓解优先环境侧**：单实例 + `ORCA_DEV_BUNDLED=0`（仅旧基线 v1.4.299；v1.4.324+ 下该参数会让渲染器崩溃，见 P-002 §7.4）+ 限制并发/关闭大内存应用；不改源码，避免把环境内存问题误修成代码问题。
12. **绕过重复安装**：`pnpm dev` 的依赖校验每次重跑 install/postinstall，会清空 `node_modules/electron/dist` 并重新下载；复跑改为直接执行 `build-workspace-packages → ensure-native-runtime → run-electron-vite-dev` 三段脚本，保留已恢复的 Electron 与稳定内存。
13. **RPC 可作无 UI 验证**：隐藏窗口下 `ORCA_DEV_BUNDLED=0`（旧基线）的 UI graph 未就绪（`plugin shot` 超时），但 `plugin dev request spec.status` 正常，功能验证不依赖截图；v1.4.324+ 默认 bundled 模式下隐藏窗口 CDP 截图可用。

## 关键命令与读数

```text
python -m unittest discover -s tests -v        # 红：6 tests/6 errors → 绿：25/25 OK（2.45s）
node --test impl/plugin/test/worker.test.mjs   # 4/4 pass
pnpm exec oxlint impl/plugin impl/scripts      # 0 warnings / 0 errors
python scripts/dc_validator.py --check-all <四文档>  # 4 文件 0 违规
orca plugin validate d:\orca-main\impl\plugin --json  # valid=true（evidence/plugin-validate.json）
orca plugin check   d:\orca-main\impl\plugin --json  # ok=true，4 elements，0 issues（evidence/plugin-check.json）
orca plugin dev load  ... --approve ap1-adc21b57b1409f287e20fddbd864859b  # status=running
orca mcp list --json   # spec-runner-2 / pluginKey=local.spec-workflow
orca mcp connect <id> --agent claude --outside-workspace  # initialize → serverInfo.name=spec-runner
python -m spec_workflow_mcp status --root F:\Spec_Workflow --batches-dir D:\orca-main\spec --batch P-001 --json
                       # P-001 / Step 7 / CHECKLIST
python C:\...\p001_step10_evidence.py  # 已归档：evidence/p001_step10_evidence.py（E2 边界取证）
git -C d:\orca-main fetch --depth=1 --filter=blob:none origin main  # ssh.github.com:443 部分克隆
python -m unittest discover -s examples/plugins/spec-workflow/impl/mcp/tests -v  # 31/31 OK
node --test examples/plugins/spec-workflow/impl/plugin/test/worker.test.mjs      # 11/11 pass
python -m pip install -e examples/plugins/spec-workflow/impl/mcp                 # editable 重装
orca plugin dev request local.spec-workflow spec.status --json  # P-001 / Step 7 / CHECKLIST
orca plugin shot local.spec-workflow --panel console --out .build/p001-verify-final.png
# 开发版排障与验证
electron.exe <probe-app> D:\orca-main\out\main\profile-state-writer-worker-entry.js  # 最小探针
[IO.Compression.ZipFile]::ExtractToDirectory($zip, 'node_modules\electron\dist')     # 缓存恢复
Set-Content node_modules\electron\path.txt 'electron.exe' -NoNewline
setx ELECTRON_MIRROR https://npmmirror.com/mirrors/electron/
setx ELECTRON_CACHE %LOCALAPPDATA%\electron\Cache
Remove-Item Env:ELECTRON_FORCE_IS_PACKAGED -ErrorAction SilentlyContinue
corepack pnpm dev
D:\orca-main\out\bin\orca-dev.cmd status
D:\orca-main\out\bin\orca-dev.cmd plugin dev request local.spec-workflow spec.status --json
D:\orca-main\out\bin\orca-dev.cmd plugin shot local.spec-workflow --panel console --out .build/p001-dev-final.png
# 闪退取证与缓解
Get-WinEvent -FilterHashtable @{LogName='System'; Id=2004; StartTime=(Get-Date).AddHours(-3)}  # 虚拟内存不足
Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 15 Id,ProcessName,WorkingSet64
$env:ORCA_DEV_BUNDLED='0'; $env:NODE_OPTIONS='--max-old-space-size=4096'; corepack pnpm dev  # 仅旧基线 v1.4.299；v1.4.324+ 不要设 ORCA_DEV_BUNDLED=0（P-002 §7.4）
# 缓解复跑（绕过 pnpm install）
node config/scripts/workspace-package-build/build-workspace-packages.mjs
node config/scripts/native-build/node-addons/ensure-native-runtime.mjs --runtime=electron
node config/scripts/development/launch/run-electron-vite-dev.mjs
# 对齐 v1.4.324（12-28）
git restore -- src                                   # 清除 10 个旧快照残留（先备份 diff）
git tag backup/pre-v1.4.324 9e8ec79                  # 备份旧 fork main
git fetch --depth=1 --filter=blob:none upstream refs/tags/v1.4.324
powershell -File .build/gh-sync-plan.ps1             # GitHub API 生成 tree/commit（base=v1.4.324）
gh api -X PATCH repos/StormstoutLau/orca/git/refs/heads/main -f sha=d180f392 -F force=true
git fetch --depth=1 --filter=blob:none origin main   # 本地浅取新 main
git sparse-checkout disable                          # 补齐 34,413 个 blob 并物化工作区
$env:npm_config_registry='https://registry.npmmirror.com'; corepack pnpm install --frozen-lockfile
Remove-Item Env:ELECTRON_FORCE_IS_PACKAGED; $env:ORCA_BACKGROUND_LAUNCH='1'; $env:ORCA_DEV_BUNDLED='0'; $env:NODE_OPTIONS='--max-old-space-size=4096'  # ORCA_DEV_BUNDLED=0 仅旧基线 v1.4.299；v1.4.324+ 用默认 bundled 模式（P-002 §7.4）
node config/scripts/development/launch/run-electron-vite-dev.mjs
D:\orca-main\out\bin\orca-dev.cmd plugin list
D:\orca-main\out\bin\orca-dev.cmd plugin dev request local.spec-workflow spec.status --json
# rolldown 去重（12-28 晚）
# pnpm-workspace.yaml overrides: rolldown: 1.5.1
$env:npm_config_registry='https://registry.npmmirror.com'; corepack pnpm install --no-frozen-lockfile
corepack pnpm install --frozen-lockfile
node -e "for (const m of ['electron-vite','vite']) console.log(m, require(require.resolve('rolldown/package.json',{paths:[require('path').dirname(require.resolve(m+'/package.json'))]})).version)"
# 12-30 回归验证
ORCA_BACKGROUND_LAUNCH=1 corepack pnpm check:changed --base=2aeb16b2  # 63 → 修复后 64/64 pass（57.8s）
```

## 教训与发现

1. **mcp 2.x 改名**：`FastMCP`→`MCPServer`，旧导入直接抛错；Step 5 取证避免了幻觉 API。
2. **Orca Job Object**：前台 Shell 命令结束会杀掉 `Start-Process` 启动的 Orca；必须后台命令 + `Wait-Process` 保活（两次踩坑）。
3. **`plugin check` 的 check harness 无 statusBar**：worker 需判空（`orca.statusBar?`）；`Button` 用 `onPress` 不是 `onClick`、`Text` 无 `tone="muted"`。
4. **mcpServers args 原样透传**：Orca 不做插件根解析 → `python -m` + `prepare-manifest` 注入 env 是唯一可行路径。
5. **CLI 只能触达 panel handler**：命令 handler 的真机验证需 UI（H1-H2-REAL 既有观察）。
6. **取证方法**：PowerShell 字符串 hash 对照有编码假阳性；文件级 mtime 对照更可靠。
7. **自评必须对抗复核**：F-A1「64KB 分支不可达」被异构复审的对抗重跑证伪——边界结论要用超阈值场景验证，不能只用「通常情况」推理。
8. **不变式逐条 grep 实现**：INV-12 发现链只写了设计没写代码，自评却标通过；P0 不变式验收前必须对实现做存在性检索。
9. **根目录守卫**：Orca CI 拒绝新增顶层目录；插件与批次应放在既有目录（本批用 `examples/plugins/spec-workflow/`）。
10. **CRLF 假阳性**：证据 JSON 由 PowerShell 写为 CRLF，`core.autocrlf=true` 会把字节相同的文件误报 modified；本仓设 `core.autocrlf=false`。
11. **editable 安装绑定路径**：移动 `impl/mcp` 后 `spec_workflow_mcp` 导入失败；搬移后必须在新路径重装 editable 包。
12. **面板 atoms 缓存**：包修复前挂载的面板会保留旧错误；验证需干净重启出新实例，仅刷新不足。
13. **Electron 安装缓存**：`install-electron-package-binary.mjs` 仅在设置 `ELECTRON_CACHE` 时复用持久缓存，否则 `force:true` 下载；本机必须同时配置镜像。
14. **强打包环境变量**：`ELECTRON_FORCE_IS_PACKAGED=1` 会让 dev 的 `app.isPackaged=true`，Orca 因而把 worker 指进 `app.asar`；dev 启动前必须清除。
15. **通用错误文案不可用于定位**：`profile-state` 的 UI 文案吞掉了 writer 退出的 `MODULE_NOT_FOUND`；分层探针（最小 app → worker → 真实 DB）比反复重启更快。
16. **Windows OOM 取证**：Event 2004 会列出占用虚拟内存最高的进程；Rolldown/Oxc 的 `memory allocation of 128 bytes failed` 是进程级分配失败，先查系统提交内存而不是代码。
17. **多实例叠加**：后台保留的 dev 实例与手动启动的实例会同时构建；dev 日志 skills 扫描从 `roots=24/skills=0` 变为 `roots=58/skills=412` 可作为多实例线索，启动前必须确认无残留 electron/Vite。
18. **退出码语义**：`-1073740791` = `0xC0000409`（fail-fast/abort），常为 Rust panic 或分配失败后的强制终止，不等同于普通 JS 异常。
19. **`pnpm dev` 的隐式重装**：依赖校验会每次执行 install/postinstall，重置 Electron dist；内存排障时应固定运行环境，避免把重装开销误判为应用内存增长。
20. **隐藏窗口 UI 限制**：`ORCA_DEV_BUNDLED=0`（旧基线 v1.4.299）下隐藏窗口的 UI graph 可能长期未就绪；用 RPC/`spec.status` 验证功能。v1.4.324+ 必须用默认 bundled dev 模式（`ORCA_DEV_BUNDLED=0` 会因 `agent-hook-relay.ts` 的 `node:crypto` 被 Vite 浏览器外部化而渲染器崩溃），隐藏窗口 CDP 截图可用（P-002 §7.4）。
21. **上游同步走 API**：网络约 60–100KB/s，直接 fetch 11,000+ 提交会在 ~50MB 断开；用 GitHub API 以目标 tag 的 tree 为 `base_tree` 重放新增文件，再 `PATCH main`，本地浅取后补齐 blob。
22. **旧快照残留**：工作区 10 个核心文件差异时间戳早于基线提交，内容恰好撤销上游修复（#59493 等）；同步前必须确认并 restore，否则会把旧版回归带进新基线。
23. **进程环境变量**：`ELECTRON_FORCE_IS_PACKAGED=true` 可能只存在于当前 Shell 进程（用户/系统环境为空）；dev 启动前在进程内清除，否则误入 `app.asar` 并误用 `Roaming\orca` 配置。
24. **pnpm 12 配置位置**：`package.json` 的 `pnpm` 字段不再被读取（`pnpm.overrides` 被忽略并告警）；override 必须写在 `pnpm-workspace.yaml` 的 `overrides` 下。
25. **新增测试文件要登记 runner**：`check:changed` 改到 `pnpm-workspace.yaml`/`pnpm-lock.yaml` 会触发全量检查；`worker.test.mjs` 虽由独立 workflow 执行，未登记 `TEST_RUNNERS` 仍会被 `test file runners` 判失败（`8ae9d7bc` 修复）。
26. **structured/Bot 会话不触发 `agent.tool.after`**：子进程环境删除 `ORCA_PANE_KEY`，`claude-hook.cmd` 直接退出；需要显式 evidence 写入通道（`spec_record_evidence`），不能只依赖 hook。
27. **便携 config 是 worker→MCP 的设置传播通道**：`strictGate` 等设置需由 worker 写入 `%APPDATA%/orca-spec-workflow/config.json`，MCP 侧 `SpecStatus` 才能反映真实值；仅存 Orca settings 会导致 Python 服务看不到。

## 遗留（更新于 12-31）

- 平台实测：macOS 待补（GitHub hosted runner 被取消）；Linux/Windows 与 Python 3.10 已由 CI matrix（run 48285952965）证明，12-30 已回填 COMPAT-2/COMPAT-5
- PERF-5 纯净首屏
- 本地仓库仍有 10 个 P-001 之外的既有核心文件差异（7 M / 3 D），未提交 → 12-28 已确认是 12-07 旧快照残留，备份后 `git restore` 清除
- PoC 插件已卸载，MCP `spec-runner` 已由 Orca 自动清理；源码保留作取证
- dev profile `%APPDATA%\orca-dev` 已授权并配置插件；验证后 dev 实例已停止，诊断探针与 Electron 40 已清理
- 已持久化 `ELECTRON_MIRROR` / `ELECTRON_CACHE`；`ELECTRON_FORCE_IS_PACKAGED` 仅当前执行环境存在，启动前移除
- 开发版闪退已定位为构建 OOM；`ORCA_DEV_BUNDLED=0` + 4GB 堆 + 单实例/三段脚本在旧基线（v1.4.299）复跑通过（约 10 分钟无 OOM），但隐藏窗口下 UI graph 未就绪；v1.4.324 起 `ORCA_DEV_BUNDLED=0` 会触发渲染器崩溃（`agent-hook-relay.ts` 的 `node:crypto` 被 Vite 外部化），改用默认 bundled dev 模式（见 `../p002-rolldown-oom/RESEARCH.md` §7.4）；当前无 dev 实例运行
- 12-30 任务协作派发分析：结合 Spec Workflow 插件 + Orca Bot 编排 + RPC 三机集群，形成分层派发策略。插件不自动驱动 Agent，需常驻指令显式调用 MCP 工具；Orca Bot 三层（身份/编排/派发）；RPC 铁律每站 1 并发、readonly 共享锁、分波调度；成本策略默认本地模型、仅评审 escalation 到 CodeBuddy（硬性额度上限）；证据统一回收映射为 Spec evidence。完整分析见 `../p003-task-collaboration/RESEARCH.md`
- 12-30 回归完成：`check:changed --base=2aeb16b2` 64/64 通过；补齐 `worker.test.mjs` 的 `TEST_RUNNERS` 登记（`8ae9d7bc`，已推送，详见 `../p002-rolldown-oom/RESEARCH.md` §7.3）；剩余待办仍为 macOS 实测与 PERF-5 纯净首屏
- 12-31 P-003 修正：§10 取代原“3 类常驻角色”提案；核心为前沿指挥 + 开源执行 + OpenCodeReview 审查臂 + 异构评审；待办新增 OCR recall 偏低、前沿跑腿风险、OCR JSON → Spec evidence 映射（详见 `../p003-task-collaboration/RESEARCH.md` §10）
- 12-31 P-003 v1.2 追加：子代理派发（RPC `agent-cli` 任务卡）与三站异构基座评估（mistral-5-nano / qwen3.8-flash-next / glm-5.3-flash）；前置缺口为停 pair、隧道/cc-switch、ROUTE_TABLE/JUDGE_TABLE 条目（详见 `../p003-task-collaboration/RESEARCH.md` §11）
- 12-31 P-002 v1.3 补档：上游版本更新评估细节入档（§7.1），修正 §7 未完成验证与 §0 第 5 条过期表述
- 12-31 P-003 v1.3 补档：§12 New Agent vs New Bot 价值分析、§13 RPC 原生派发 vs Orca 编排不可替代性（此前仅对话分析，现全部落档）
- 12-31 P1 单 Bot 验证：核心流程通过（`Spec Commander` 完成 5 个 MCP 工具调用，gate 记录落盘），自动 evidence 缺口待补（P-003 §14）；dev 实例验证后已停止
- 12-31 P1 缺口关闭：g1 新增 `spec_record_evidence`（MCP 6 工具）并复跑 Bot 写入 `ev-5780ca15248d`（evidenceCount 1→2）；g2 `strict` 读便携 config `strictGate`（真机 strict=true）；g3 P-002 §7.4/DEVLOG 旧 dev 参数标注；dev 实例已停止
- 01-01 g4 评估完成：structured/Bot 会话 `agent.tool.after` 推荐 B1（主进程 structured 事件 sink 观察 `tool-call` 终态后 `notifyPluginHook`，复用 `AgentSessionRecord.provider/location.workspaceId`；历史回放跳过 + 终态去重），否决 B2（保留 hook 环境+会话身份）；作为上游提案，本 fork 不改核心，详见 `../p003-task-collaboration/RESEARCH.md` §15
- 01-01 P-004 工程规范批次：T1 完整管线（`spec/p004-engineering-standards/`）；新增 `ENGINEERING_STANDARDS.md`（权威层级/批次文档/代码测试门禁/证据/第一公民/提交/主仓边界/命令/违规处置）、`impl/scripts/check_spec_docs.py`（DC1/DC2/DC5/DC6/M4 §10.1/M5 链接可移植子集）、`impl/mcp/tests/test_spec_docs.py`（初版 10 测试，TDD 红 10 errors → 绿 10/10；RULE-5 补测 3 项 → 13/13）；CI `spec-workflow-plugin.yml` 增加文档契约 step；修复 `H1-H2-REAL.md` type/status 基线违规；Python 47/47、Node 11/11、子集 25 files pass（264.5ms）、F 盘 `dc_validator` 25 文件 0 违规；RULE-5 异基座复审由 Qwen 3.8 Flash Next（opencode CLI · local/qwen3.8-flash-next）三轮完成：首轮 PASS-WITH-FIXES（P2=3/P3=4）→ 第二轮 P2=0/P3=4（G-Q1~G-Q4）→ 第三轮最终 PASS（P1=P2=P3=0）；F-Q1~F-Q7、G-Q1~G-Q4 已全部修复回写（REVIEW-R5-QWEN.md）
- 01-01 P-004 验收收尾：COMPAT-2/3 结案 → 63/63 最终通过，CHECKLIST 置 `accepted`；fork `spec-workflow-plugin` workflow 为 `disabled_manually`（2026-12-31 21:33 +08），507f2006 之后提交未触发 matrix；既有运行 52970050243/52972396808 提供 Linux/Windows × Py3.10/3.13 E1（基线提交），本机 3.10.20 补跑校验器 25 files pass + `test_spec_docs` 13/13；macOS 降级 E3 读码（脚本仅 stdlib/pathlib，无平台分支）
- 01-01 P-001 验收收尾：COMPAT-3 macOS 按 P-004 同降级方法降级 E3（无 macOS E1、补 `runner.py` killpg/shlex 锚点，声明强度弱一档）；PERF-5 用 dev 隐藏窗口（bundled、CDP 9350）+ `plugins.shot` 解除节流 + MutationObserver 实测 12/12 <1000ms（fresh 551–981ms、stale 818–838ms；隐藏 click fresh 136–176ms）；修复 `__main__.py` 顶层导入 `mcp_server`（改为 serve 路径惰性导入）使 CLI status spawn 1205–1313ms → 206–240ms、worker 缓存过期请求 1343ms → 271ms；删除 serve 死代码 set_defaults、§4.2 serve 参数修正；Qwen 3.8 Flash Next RULE-5 复审六轮：首轮 PASS-WITH-FIXES（P2=1/P3=10，F-Q1~F-Q11）→ 第二轮 P2=0/P3=3（G-Q1~G-Q3）→ 第三轮 P3=1（N-Q1）→ 第四轮 P2=1（M-Q1，ADD-5 级联 99→100）→ 第五轮 P3=1（R-Q1）→ 第六轮 **PASS（P1=P2=P3=0）**；全部发现已回写（REVIEW-R5-CLOSE.md）；验收 100/100 最终通过，CHECKLIST 置 `accepted`
- 01-01 P2 第 1-4 项：注册 `orca-main` 到 `D:\RPC\inventory\projects.yaml`（`rpc_check --only projects` PASS，6 条 active）；新建任务卡 `examples/plugins/spec-workflow/cards/task-card-Step1-research.md`（`flash-next-a`/local-only/readonly，`timeout_s 600`）与 `.agentsync`（排除 `node_modules/out/mobile/.cache/.build/.tmp/.screenshots/native/src/resources/dist/...`，同步包 40–41MB）；站 A 建工作区并跑通单卡冒烟（`agent-out/202701011339241152`：exit 0、accept 1、collect ok、run_s 210；`cluster.py agent runs` 可读 `orca-main` 台账）；串行 vs 并行 wall-clock：分片 s1（`flash-next-a`→A 站 qwen）与 s2（`strixfold/dsv41`→18084 B+C pair）无附件 readonly 共享锁，串行 wall 67.6s+41.2s=108.8s（run_s 53+26），并行 wall 48.5s（run_s 33+29、两卡均 exit 0/accept 1，`agent-out/202701011412324675` 与 `202701011412340298`）→ 2.24×、省 55.4%

- 01-01 P-005 RPC 证据映射（P3-2/3）：T1 完整管线（`spec/p005-evidence-mapper/`）；新增 `rpc_evidence.py`（`discover_runs/read_run/map_run`：`utf-8-sig` 兼容 PowerShell BOM、512KB 上限、station 四档 `loaded_snapshot → egress_pick.route_station → --station → unknown`）、`evidence.append_unique`（FileLock 内按 `runId` 幂等，复用既有 `_prepare/_write`）、MCP 第 7 工具 `spec_import_rpc_evidence` 与 CLI `import-rpc-evidence`；`EVIDENCE_KINDS` 加 `cluster.task`、schema 增 `runId/station/model/digest`；TDD 红 4 模块 → 绿 57/57 → Qwen 首轮补测 59/59；Node 11/11；7 个真实 `agent-out` 样本导入 `spec/p005-evidence-mapper/evidence/agent-tool.jsonl`（7 条 `cluster.task`：ok=5/failed=2、station A=3/unknown=4；run1 247ms、重跑 skipped=7 210ms）；RULE-5 Qwen 3.8 Flash Next 三轮复审：首轮 PASS-WITH-FIXES（P1=0/P2=1/P3=6，F-Q1~F-Q7 全部回写）→ 第二轮 PASS-WITH-FIXES（P1=0/P2=0/P3=4，G-Q1~G-Q4 全部回写）→ 第三轮 **PASS（P1=P2=P3=0，H-Q=0）**；验收 44/44 通过、0 待办，CHECKLIST 置 `accepted`

- 01-01 P-006 剩余未决事项调研支撑评估（T3 纯调研，`spec/p006-unresolved-research/RESEARCH.md`）：评估 P-005 U-1/U-2 + P-003 §9 共 9 项；补 OCR JSON/SARIF 源码字段（`LlmComment`/`jsonOutput`/SARIF v2.1.0）与 OASIS SARIF/SLSA/OTel GenAI/W3C Trace Context 标准锚点 + CodeReviewBench/ICSE 2027/Roblox/Second Opinions/self-review/Review Beats Planning/FlashCodeReview/cost-of-a-bug/CodeReviewer 论文锚点；U-2 补 OTel Resource/W3C/SLSA/K8s Downward API + RouteLLM/FrugalGPT/Orca OSDI'22/HEFT；`needs=` 评估为设计调研充足（`D:\RPC` 2026-10-31 调研）并补 HEFT/MAST/AFlow；「OCR recall 偏低」改写为可测假设；P-003 RESEARCH v1.9 加 §18 回写；RULE-5 Qwen 3.8 Flash Next 四轮复审最终 PASS（P1=P2=P3=0，累计 11 项发现全部闭环）；子集校验器 36 files、F 盘 dc_validator 36 文件 2 skip 0 违规

- 01-01 P-007 OCR 证据映射（P-006 建议第 1 项）：T1 完整管线（`spec/p007-ocr-evidence-mapper/`）；新增 `ocr_evidence.py`（`discover_outputs/read_output/map_output`：JSON/SARIF 双格式、`utf-8-sig`、512KB 上限、`digest` sha256、状态 fail-closed、`findings` ≤20/`files` ≤50/`warnings` ≤10、JSON 自算 16hex 指纹/SARIF 取 `ocrFinding/v1`、`disposition=unrecorded`、`usage/budgetExceeded`、message 脱敏）、`evidence._redact` 公开为 `redact`、MCP 第 8 工具 `spec_import_ocr_evidence` 与 CLI `import-ocr-evidence`、`EVIDENCE_KINDS` 加 `ocr.review`、schema 增 OCR 字段；TDD 红 3 模块 → 绿 70/70（基线 59→70，+11）；Node 11/11；3 个合成 fixture（`result.json`/`partial.json`/`report.sarif`，基于 OCR 源码结构体与官方 `cli-reference.md` 示例）导入 3 条 `ocr.review`（ok=2/failed=1；run1 244ms、重跑 skipped=3 230ms）；真实 OCR 产物复核仍 E5（P-006 U-1）；RULE-5 Qwen 3.8 Flash Next 五轮复审最终 PASS（P1=P2=P3=0，J-Q=0；首轮 9 P3 R5-1~R5-9 → 第二轮 G-Q1 → 第三轮 H-Q1 → 第四轮 I-Q1/I-Q2 → 第五轮 PASS，累计 13 项全部回写）；验收 44/44 通过、0 待办；子集校验器 44 files、F 盘 dc_validator 44 文件 0 违规；P-003 RESEARCH v2.0 加 §19 回写
- 01-02 P-007 后续（真实产物导入 + SARIF 修复）：OCR v1.15.7 经 A 站 halogen Qwen（`127.0.0.1:18083`，直连不争抢 dsv41）对 `fe1312f4` 真实运行 `ocr review --commit HEAD --format json` → `status=complete`、5 findings、6/6 文件、10m7s、1,032,916 tokens；导入第 4 行 `ev-90d109115c3e`（step=7，2,826 bytes，重跑幂等），真实 JSON 样本 E5 关闭；修复 OCR findings 的 2 个 medium（SARIF `endLine` 缺省回退 `startLine`、`runs[]` 全量汇总 + 全 run invocation fail-closed），既有测试补断言 70/70 绿；真实 SARIF 样本仍 E5
- 01-02 P-007 真实 SARIF 取证（2 次运行，A 站 Qwen）：`--commit HEAD`（`e3f389ab`，1 文件 112s，空 `results=[]`）导入 `ev-b75da6b55330`（`ocr-720daefdaaf1253b`）；`--commit fe1312f4`（2 findings：`warning→medium`/`note→low` + `ocrFinding/v1` 64hex 指纹）导入 `ev-f0ecc59f7fe8`（`ocr-f64a5e0675828029`）；evidence 共 6 行（3 合成 + 1 真实 JSON + 2 真实 SARIF）；剩余真实 SARIF `partial` 场景 E5；OCR 另指出 low：`region.startLine` 缺省应默认 1（未修）
- 01-02 P-007 low 修复：4 个 low（iterdir OSError→OCR_RUN_INVALID、SARIF 外部指纹 `_clean` 脱敏、level 缺省→warning/medium、region.startLine 缺省→1）全部修复并在既有测试补断言（Python 70/70、Node 11/11）；P-007 ACCEPTANCE §7.4 / DESIGN §6.2/§6.4/§7 / RESEARCH §3.2.3 / IMPLEMENTATION §8.3/§10 Step 6 / CHECKLIST §8.2/§11 / PROGRESS / REVIEWS / P-003 §19 同步
- 01-02 P-007 真实 SARIF `partial` 取证（关闭剩余 E5）：`OCR_NO_UPDATE=1 ocr review --commit fe1312f4 --format sarif --max-tokens-budget 600000`（A 站 Qwen，OCR v1.15.7）→ `terminal_state=partial`（6 selected/4 completed/2 failed budget，336.8s）；真实 SARIF `executionSuccessful=true` + 3 条 `toolExecutionNotifications` + `results=3`；P-007 mapper → `status=ok`/`ocrStatus=success`/`findings=3`/`warnings=3`（验证登记有损行为）；导入第 7 行 `ev-3ea8857d28b9`（`runId=ocr-c473128bdda848a5`，2,367 bytes），`evidenceCount=7`；真实样本 E5 关闭（P-006 U-1 关闭）；ACCEPTANCE §7.5 / DESIGN §6.4/§11.1 / RESEARCH §3.2.3/§4.3/§5.1/§6.4 / IMPLEMENTATION Step 7 / CHECKLIST / PROGRESS / REVIEWS / P-003 §19 / P-006 U-1 同步
- 01-02 P-006 U-4 OCR 质量度量首轮 pilot（`spec/p006-unresolved-research/U4-QUALITY-PILOT.md`）：数据集 `fe1312f4`（6 文件 1,185 行）+ R1 JSON 全量（`ebe867c4`，5 findings，1,032,916 tokens/606.6s）、R2 SARIF 全量（`71211d1e`，2 findings，750,743 tokens/390.4s）、R3 SARIF 预算截断（`1b108fc1`，partial，3 findings，637,818 tokens/336.8s）、R4 修复后复跑（`6a9ab6cd`，1 文件 0 findings，182,959 tokens/112.3s）；裁定 6 唯一 findings（U1–U5 确认并修复，U6 刻意 fail-closed ignored）；JSON 全量 precision 5/5、serious 2/2、actionability 5/5、cost 516,458 tokens/303.3s per confirmed serious bug；并集 precision 5/6（serious 2/3）、cost 1,210,739 tokens/666.9s；单跑 recall 相对并集 0–100% 波动；真 recall（独立人工真值）与异构 reviewer 对比仍 E5；P-006 §4.2.4/§5.2/§6.1 U-4、P-003 §9/§10.4/v2.2 同步
- 01-02 U-4 度量工具化 + 跨运行去重：新增 `spec_workflow_mcp/ocr_quality.py`（跨运行 finding 聚类：同 path+category+行区间重叠或同 path 精确指纹；裁定锚点 path+line；runId→tokens/duration 指标补全；输出 per-run/union precision/seriousPrecision/actionability/recall/cost）与 CLI `ocr-quality`、`evidence.read_all`；pilot 输入/输出入库 `spec/p006-unresolved-research/u4-pilot/{adjudication.json,run-metrics.json,report.json}`（6 clusters：U1–U6；union precision 0.8333/serious 0.6667/actionability 0.8333/tokens 2,421,477/tokensPerConfirmedSerious 1,210,738.5/seconds 666.9，与 U-4 pilot 表一致）；新增 `test_ocr_quality.py` 4 测试 → 全量 Python 74/74、Node 11/11；U4-QUALITY-PILOT §7 / USAGE / P-006 U-4 同步
- 01-02 P-009 RPC station 归属增强（P-006 §6.2 第 3 项 / P-005 U-2）：T1 完整管线（`spec/p009-station-attribution/`）；`rpc_evidence.py` 增 `stationSource`（四档 `loaded_snapshot`/`egress_pick`/`explicit`/`unknown`）+ `host`（`exec_host`，截 128）+ `instance`（`instance_id`→`session_id`→`unknown`）+ `traceId`（`trace_id`→`unknown`），缺失/空白/非字符串诚实 `unknown`；修正 `egress_pick` 取实际派发站 `chosen`（回退 `route_station`，锚点 `agent-cli.ps1` L2545-L2604/L5472-L5496）；`spec_service.import_rpc_evidence` 汇总 `records[]` 增 `stationSource` 并取落盘记录（重复导入不改写既有归属）；`__main__.py` `--station` help 明确仅兜底（`stationSource=explicit`）；schema 增 `stationSource`（enum）/`host`/`instance`；TDD 红 1（errors=4+1）→ 绿 1（75/75）→ 红 2（`chosen` 优先 failures=1）→ 绿 2（75/75，基线 74→75，+1；`test_rpc_evidence.py` 8、`test_tools.py` 10）；Node 11/11；真实 7 样本导入 7 行（277ms；host=`scott-lau-NEX.local` 7/7、instance/traceId=`unknown` 7/7、stationSource loaded_snapshot 3/unknown 4）+ 合成 3 run 导入 3 行（202ms/213ms，**合成，非真实 B/C 站派发**：egress_pick→C、explicit C、instance_id=worker-7+trace_id），重跑 `skipped=7/2/1`、`evidenceCount=10`；真实 B/C 站覆盖仍 E5；RULE-5 Qwen 3.8 Flash Next 三轮复审最终 PASS（P1=P2=P3=0，无新发现；第一轮 P3-1~P3-3 → 第二轮 N-1 澄清 → 第三轮 PASS），验收 40/40 通过、0 待办；P-003 RESEARCH v2.3 加 §20、P-006 U-2、USAGE、ENGINEERING_STANDARDS 同步
- 01-02 P-008 立项 + 未立项调研补登记（T3 登记）：新建 `spec/p008-wave-scheduler/`（RESEARCH/PROGRESS/REVIEWS/REVIEW-R5-QWEN）——P-006 §6.2 原第 2 项 / U-3 `needs=` 分波调度器立项，RESEARCH 整合 `D:\RPC` 2026-10-31 调研、`D:\RPC\spec\graph-shard-dependency`（DESIGN §1.3 status draft）与 P-006 §4.2.3 锚点（乙→甲1→甲2、S1/S2 裁定、U-3-B 实施边界、U-3-T 真站实测），PROGRESS `open` 阻塞 O-184 S1/S2；P-006 §6.1 新增 U-7（RPC `trace_id`/`instance_id` 注入）/U-8（OCR `disposition`）并更新 U-3/U-4/U-5/U-6，§6.2 改为候选批次登记表 B-01～B-10（已立项 1 / 已登记未立项 6 / 上游提案 1 / 非独立或裁决 2）；P-003 RESEARCH v2.4 加 §21 与 §9 指向；RULE-5 异基座复审（A 站 Qwen 升级期间改用主控站 opencode CLI 免费模型 NVIDIA Nemotron 3 Ultra 550B A55B free）：第一轮 PASS-WITH-FIXES（P1=1/P2=2/P3=4，P3-4 复核误报不采纳）→ 修复后第二轮 PASS（P1=P2=P3=0，无新发现），见 P-008 REVIEW-R5-QWEN
- 01-02 P-008 O-184 S1/S2 裁定 + Step 3-4 设计：用户批复 **S1 `needs=` = 数据依赖、S2 固定 `all_success`、P-008 边界优先 `D:\RPC` 侧**；P-008 RESEARCH v1.1 关闭 U-3-S1/S2/B、新增 U-3-W（`D:\RPC` 工作树隔离策略，读取 2027-01-02 有 68 个未提交改动含 `agent-cli.ps1` 与 4 个测试文件；未确认前不改 `D:\RPC` 生产代码）；新增 P-008 DESIGN v1.0（映射 `D:\RPC\spec\graph-shard-dependency` G1-G5/T1-T9、跨仓执行与验收计划、不变式 I-1~I-10、回退、风险）；P-006 U-3/B-01、P-003 §9/§21 同步；RULE-5 异基座复审（nemotron free）见 P-008 REVIEW-R5-QWEN；未改 `D:\RPC`、未改 Orca 运行时
- 01-02 P-008 Step 5-10 实施（`D:\RPC` 侧，用户确认工作树已提交干净 HEAD `5bd3d009` 后）：三提交——`8aee7616` 乙（`Invoke-SplitTask` 在 `Resolve-SplitNeeds` 后、model 解析前加闸 `SPLIT_NEEDS_UNSUPPORTED` exit 2 零子进程；撤销「对执行零影响」注释口径；探针卡期望更新；夹具 NEEDS-乙①–④ 先验红 836/2 → 绿 838/0）；`1c848948` 甲1（新增 `Get-SplitWaves` Kahn 分层 + `width_max` + fail-closed；`Get-SplitDispatchPlan` 参数 `-ShardCount`→`-Width`；`Invoke-SplitTask` 逐波派发 + 失败传播 `SPLIT_SKIPPED` + join.json `waves/width_max/skipped/skipped_count` + `status=skipped`；夹具 WAVES①–⑩、O141-split⑩–⑫、NEEDS-甲1；先验红 834/20 → 绿 854/0）；`74eb5726` 甲2（子卡 manifest 仅带 needs 派生；波末 `Invoke-EvmStatePull` 回收 + `--Attach` 注入 + digest 校验；`SPLIT_PRODUCT_MISSING`/`SPLIT_DIGEST_MISMATCH`/`SPLIT_TRANSFER_FAIL`；夹具 XPORT①–⑥；先验红 856/5 → 绿 861/0）；`rpc_check --quick` PASS（45 绿/2 黄/0 红；ps1-golden pass=861 fail=0；ps1-bom 22/0）；P-008 IMPLEMENTATION/CHECKLIST（41 项 39/0/2）/ACCEPTANCE/PROGRESS/REVIEWS 落盘，P-006 U-3/B-01、P-003 §9/§21 同步；待办：真站实测 E5（U-3-T/PERF-1）、`SPLIT_TRANSFER_FAIL` 未单测 E3（ERR-7）、T9 `D:\RPC` 台账/索引/三文档状态回写、`D:\RPC` 三提交已推送 origin/main（`5bd3d009..74eb5726`）；验收结论 = 有条件通过（41 项 = 39 通过 + 0 失败 + 2 待办）；RULE-5 异基座复审（nemotron free）两轮 PASS（第五轮 P1=1/P2=2/P3=3，F-005 复核误报不采纳 → 第六轮 PASS，P1=P2=P3=0）
- 01-02 P-008 收尾（T9 回写 + ERR-7 补测，`D:\RPC` 侧）：提交 `b32157f5`（已推送 origin/main，范围 `5bd3d009..b32157f5`）——新增夹具 `XPORT⑦a`（日志缺 `TASK_DONE dir=`）/`XPORT⑦b`（回收不全 pulled=1 expected=2）补测既有 `SPLIT_TRANSFER_FAIL` 路径，`FM_GOLDEN_TEST pass=863 fail=0`（861→863），无生产代码改动；T9 回写：`spec/d6-agent-standard/OPEN-ISSUES.md` O-184 转 ✅、`graph-shard-dependency` DESIGN/IMPLEMENTATION `verified` + CHECKLIST `accepted`（48 项 44/0/4 有条件通过）、`docs/research/README.md` C 节补实施状态、`docs/INDEX.md` 重生成（345 篇）；`rpc_check --quick` PASS（45 绿/2 黄/0 红；ps1-golden pass=863 fail=0；ledger-status 数据行 200/可机读 200/✅闭环 189/仍开着 11；doc-index PASS；md-tables 0 新增违规）；P-008 IMPLEMENTATION/CHECKLIST/ACCEPTANCE/PROGRESS 同步为 41 项 = 40 通过 + 0 失败 + 1 待办（余真站 E5），P-006 U-3/B-01、P-003 §21、DEVLOG 同步；未改 Orca 运行时

## Orca API 路径与主窗口对话链路（12-10 分析）

### 自有 API 配置

| 用途            | 默认地址                       | 覆盖变量                                     | 定义                                                             |
| --------------- | ------------------------------ | -------------------------------------------- | ---------------------------------------------------------------- |
| Cloud 登录/会话 | `https://login.onorca.dev`     | `ORCA_CLOUD_API_URL` 及同文件 `ORCA_CLOUD_*` | `src/main/orca-profiles/cloud-auth/profile-cloud-auth-config.ts` |
| Relay 调度      | `https://relay.onorca.dev`     | `ORCA_RELAY_URL`                             | 同上                                                             |
| 手机推送        | `https://push.onorca.dev`      | `ORCA_PUSH_GATEWAY_URL`                      | `src/main/runtime/push/push-gateway-origin.ts`                   |
| Artifacts 分享  | `https://share.onorca.dev`     | `ORCA_ARTIFACTS_API_URL`                     | `src/main/artifacts/artifact-cloud-config.ts`                    |
| 反馈            | `https://orca.dev/v1/feedback` | 无                                           | `src/main/ipc/feedback/feedback-request.ts`                      |

### 本地 Runtime RPC

- 元数据：`<userData>/orca-runtime.json`；dev 为 `%APPDATA%\orca-dev\orca-runtime.json`
- Windows：`\\.\pipe\orca-<pid>-<runtimeId 前4位>`；macOS/Linux：`<userData>/o-<pid>-<4>.sock`（长路径迁至 `/tmp/.orca-daemon-<uid>/<hash12>/`）
- 协议：NDJSON、1MB 帧、authToken；CLI 侧见 `src/cli/runtime/connection/transport.ts`

### 主窗口对话链路

```text
Composer
 → sendStructuredAgentSessionMessage
 → callStructuredAgentSession('agentSession.send')
 → callRuntimeRpc → window.api.runtime.call (本地) / 环境 WebSocket (远程)
 → main ipcMain 'runtime:call' → RpcDispatcher
 → sendStructuredAgentSessionForClient → StructuredAgentSessionHost.send
 → provider adapter → 本机 agent CLI（Claude: stream-json；ACP: Gemini/Cursor 等）
 → CLI 自行调用模型 API
```

- 远程/配对目标：renderer → Runtime WebSocket / Cloud Relay → 对端 Orca 执行同样的 Host 逻辑。
- Orca 不代理模型请求、不保存模型 API base；只拉起本机 CLI（Claude 经 `@anthropic-ai/claude-agent-sdk`）。
- 本机实测（12-10）：`claude.ps1` 已安装；`~/.claude/settings.json` 设 `ANTHROPIC_BASE_URL=http://127.0.0.1:15721`；该端口由 `cc-switch.exe`（PID 33728）监听 → Claude 对话实际走向 CC Switch 本地路由再到上游。
- 结论：API 路径与 Rolldown OOM 无因果关系；OOM 属构建期内存问题。

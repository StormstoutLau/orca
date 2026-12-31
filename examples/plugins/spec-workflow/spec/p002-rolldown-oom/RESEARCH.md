---
id: p002-rolldown-oom-RESEARCH
type: design
version: 1.4
status: in-review
date: 2026-12-31
depends: [p001-orca-spec-workflow-DEVLOG]
upstream: null
---

# P-002 Rolldown OOM 排查与 1.3.4 影响分析

> **Spec 步骤**: Step 1-2
> 批次：`p002-rolldown-oom`（诊断轻批，T3 口径）
> 时间：2026-12-09 ~ 2026-12-31
> 裁剪说明：纯排查/分析，零运行时与接口变更；四件套合并为本文件，后续若实施升级再补 DESIGN/CHECKLIST。
> **v1.3 补档（12-31）**：§7.1 前补“上游版本更新评估（12-27）”小节；修正 §7“未完成验证”中已完成的 `pnpm.overrides` 条目与 §0 第 5 条过期表述。
> **v1.4 补档（12-31）**：新增 §7.4：v1.4.324 下 `ORCA_DEV_BUNDLED=0` 渲染器崩溃（`agent-hook-relay.ts` 的 `node:crypto` 被 Vite 浏览器外部化），默认 bundled dev 正常；旧缓解参数仅适用旧基线（v1.4.299 及之前）。

## 0. 结论摘要

1. 闪退是**构建期原生内存分配失败**（Rust panic → fail-fast），不是插件或业务代码异常。
2. 本仓 dev 进程同时加载两份 Rolldown native binding：`electron-vite@6.0.0` 的 `1.2.16` 与 `vite@8.4.1` 的 `1.3.4`。
3. `1.3.4` 之前的 Rolldown 不会在空闲时把内存还给 OS；`1.3.4`（#11655）修复了这一点，并在 Windows 默认开启 mimalloc 的 `PAGE_COMMIT_ON_DEMAND`。
4. 升级/去重是当前最接近根治的动作；但 `oxc_allocator out of memory` 本身无上游补丁，系统提交内存压力仍是触发条件。
5. 已复跑验证：升级对齐 `v1.4.324`（Vite 侧 Rolldown 1.5.1）后 10.6 分钟无 OOM（node ~842MB / Electron ~1.4GB）；`pnpm.overrides` 去重到 `rolldown@1.5.1` 后 10.4 分钟无 OOM（node ~850MB / Electron ~1.3GB）。
6. 上游评估（12-27）：fork 基线 `6b1314b8` 落后 `v1.4.324` **11,229 commits / 28 个 release**；上游 `main` 领先 1,640 / 落后 12；`package.json` 的 `1.4.214` 是占位号，判断落后看 tag。详见 §7.1。
7. dev 参数（12-31 复核）：v1.4.324 下 `ORCA_DEV_BUNDLED=0` 会使渲染器因 `agent-hook-relay.ts` 引入 `node:crypto` 被 Vite 浏览器外部化而崩溃；**默认 bundled dev 模式正常**。§7 旧缓解参数仅适用旧基线（v1.4.299 及之前），详见 §7.4。

## 1. 现象与时间线

| 时间  | 事件             | 读数 / 证据                                                                                                                                                                   |
| ----- | ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 12-09 | dev 启动阶段闪退 | Rolldown 报 `oxc_allocator out of memory`；Electron 退出码 `-1073740791`（`0xC0000409`，fail-fast/abort）                                                                     |
| 12-09 | 系统提交内存取证 | Windows Event ID 2004 列出占用最高进程：`node.exe (35212) 9.44GB`、Trae CN 约 6GB；判定为提交内存不足                                                                         |
| 12-09 | 缓解参数复跑     | `ORCA_DEV_BUNDLED=0` + `NODE_OPTIONS=--max-old-space-size=4096` + 单实例，直接执行三段 dev 脚本；约 10 分钟无 OOM                                                             |
| 12-09 | 功能验证         | 插件 running；`spec.status` = `P-001 / Step 7 / gate passed / evidence 1`；RPC 验证通过                                                                                       |
| 12-09 | 复跑遗留         | `graphState` 仍 `unavailable`；`plugin shot` 超时（隐藏窗口 + 非打包渲染器）                                                                                                  |
| 12-09 | 社区检索         | 定位 Rolldown #11655 / 1.3.4、#11185 panic、rolldown-vite #577、#9330                                                                                                         |
| 12-10 | 1.3.4 影响分析   | 确认本仓双版本共存与两份 native binding；形成升级/去重方案                                                                                                                    |
| 12-10 | 立项归档         | 本文件建立，汇总全部排查与分析记录                                                                                                                                            |
| 12-28 | 上游版本评估     | 上游最新正式版 `v1.4.324`（12-27）；fork 基线 `6b1314b8`（12-07）落后 11,229 commits / 28 个 release；上游 lockfile 仍双 rolldown（1.2.16 + 1.5.1）                           |
| 12-28 | 对齐 v1.4.324    | 方案 A：备份并 restore 10 个旧快照残留 → 提交文档 → GitHub API 以 `v1.4.324` tree 为 base 重放 75 个新增文件 → fork main `d180f392`；备份 tag `backup/pre-v1.4.324`           |
| 12-28 | 依赖升级         | `pnpm install --frozen-lockfile`（npmmirror 临时 registry）：Electron 45.6.1→45.8.2、Vite 8.4.1→8.4.4、rolldown 新增 1.5.1（electron-vite 仍 1.2.16）                         |
| 12-28 | 升级后验证       | Python 31/31、Node 11/11；后台 dev 运行 10.6 分钟无 OOM：node ~842MB、Electron 合计 ~1.4GB；插件 running，`spec.status` = P-001/Step 7/gate passed/evidence 1                 |
| 12-30 | 去重后回归验证   | `check:changed --base=2aeb16b2` 首次 63 项 62 通过，`test file runners` 失败（`worker.test.mjs` 未登记）；补 `TEST_RUNNERS` 后 64/64 通过（57.8s）；提交 `8ae9d7bc` 已推送    |
| 12-31 | dev 参数过期复核 | v1.4.324 下 `ORCA_DEV_BUNDLED=0` 渲染器崩溃（`agent-hook-relay.ts` 的 `node:crypto` 被 Vite 外部化）；默认 bundled dev 正常；P1 Bot 验证即用默认模式通过（§7.4、P-003 §14.1） |

## 2. 环境与版本事实（12-10 复核）

| 项                         | 值                                                                              |
| -------------------------- | ------------------------------------------------------------------------------- |
| OS                         | Windows 10 `10.0.19045.6456`                                                    |
| 内存                       | 31.8GB（排查时可用约 13.7GB）                                                   |
| Orca                       | `1.4.214`                                                                       |
| Electron                   | `45.6.1`                                                                        |
| Node                       | `v24.14.1`                                                                      |
| pnpm                       | `12.18.0`                                                                       |
| Vite                       | `8.4.1` → `rolldown ~1.3.4`                                                     |
| electron-vite              | `6.0.0` → `rolldown ~1.2.10`（实装 `1.2.16`）                                   |
| 根 `node_modules/rolldown` | 符号链接到 `.pnpm/rolldown@1.2.16`                                              |
| Vite 实际解析              | `.pnpm/rolldown@1.3.4`                                                          |
| native binding             | `1.2.16`: 22.1MB；`1.3.4`: 23.2MB（`.pnpm/@rolldown+binding-win32-x64-msvc@*`） |

双版本加载证据：

- `node_modules/electron-vite/dist/index.js:16` 为裸 `import 'rolldown'`，加载其依赖 `1.2.16`。
- `vite@8.4.1` 的依赖声明为 `rolldown ~1.3.4`，从自身 `.pnpm` 链路解析到 `1.3.4`。
- 一个 dev Node 进程内因此存在两套 Rolldown Rust 运行时与两套静态 mimalloc 堆。

## 3. 已排除项（不是 OOM 根因）

| 项                                  | 现象                                                              | 结论                                                   |
| ----------------------------------- | ----------------------------------------------------------------- | ------------------------------------------------------ |
| `ELECTRON_FORCE_IS_PACKAGED=true`   | `profile-state` worker 报 `MODULE_NOT_FOUND`，路径指向 `app.asar` | dev 启动前必须清除；与 OOM 无因果关系                  |
| Electron dist 缺失 / 下载超时       | 启动报 Electron 二进制缺失                                        | 环境问题；用本地缓存解压 + `path.txt` 修复             |
| `pnpm dev` 每次 install/postinstall | Electron dist 被重置                                              | `verifyDepsBeforeRun` 行为；排障期改为直接执行三段脚本 |
| 多实例叠加                          | skills 扫描从 `roots=24/skills=0` 变为 `roots=58/skills=412`      | 旧 dev 实例残留；启动前确认无残留 electron/Vite        |
| 插件与 MCP                          | 复跑期 `spec.status`、RPC 正常                                    | 插件不是内存异常来源                                   |

## 4. 根因分析

### 4.1 直接原因

- 报错为 `oxc_allocator out of memory`，属于 Rust 侧分配失败后的 panic；Electron 以 `0xC0000409` fail-fast 退出。
- 同批教训还记录到 `memory allocation of 128 bytes failed`：进程级分配失败，而非 JS 堆溢出。
- `NODE_OPTIONS=--max-old-space-size=4096` 只约束 V8 老生代；对 Rust/native 内存无效，故不能单独解决。

### 4.2 放大因素

1. **双 Rolldown 运行时**：`1.2.16` + `1.3.4` 同时驻留，基线原生内存与提交内存翻倍。
2. **旧版不归还内存**：`1.2.16` 无空闲回收；构建结束后 arena 长期保留。
3. **系统提交内存紧张**：Event 2004 显示 node 9.44GB + Trae 约 6GB，接近提交上限。
4. **高并发构建**：Rolldown 多线程各自持有 arena；线程越多，峰值越高。
5. **多实例/重复安装**：额外 Node 与 Electron 进程进一步挤压可用内存。

### 4.3 结论

`oxc_allocator out of memory` 是 Rolldown 的 panic（上游 #11185 同款，因缺最小复现已关闭）。不存在“修一行代码”的根治补丁；可行的根治方向是**消除双运行时 + 使用带内存回收的新版本 + 控制并发与系统压力**。

## 5. 上游社区方案

| 方案                                            | 版本/时间                    | 作用                                                       | 对本仓可用性                                      |
| ----------------------------------------------- | ---------------------------- | ---------------------------------------------------------- | ------------------------------------------------- |
| #11655 空闲归还内存                             | Rolldown `1.3.4`，2026-11-26 | 空闲 500ms 后把原生内存归还 OS；release notes 称峰值也更低 | Vite 侧已生效；electron-vite 侧需升级             |
| `ROLLDOWN_MEMORY_RECLAIM_DELAY`                 | `1.3.4+`                     | 毫秒值，默认 500；`off` 关闭                               | 升级后可用；构建变慢时再关                        |
| Windows `PAGE_COMMIT_ON_DEMAND=1`               | `1.3.4` 默认                 | 降低 Windows 提交内存占用                                  | 升级 `1.3.4` 即默认生效                           |
| mimalloc `3.6.1 → 3.7.0`                        | `1.3.4`                      | 新分配器行为与回收配合                                     | 随升级生效                                        |
| `ROLLDOWN_WORKER_THREADS` / `RAYON_NUM_THREADS` | 既有                         | 降并发、降峰值                                             | Orca 已内建：dev 限 4，构建限 8                   |
| `MIMALLOC_PURGE_DELAY=0`                        | 既有缓解                     | 让 mimalloc 更积极 purge                                   | Orca dev 已设置；升级后与新回收器可能重复，需实测 |
| panic 报告                                      | #11185（已关闭）             | 上游要求最小复现 + debuginfo                               | 若可复现再提交；无现成补丁                        |

参考：

- Rolldown v1.3.4 release notes（#11655、mimalloc 3.7.0）
- Rolldown `crates/rolldown_binding/src/memory_reclaim.rs`（`CHECKED_MIMALLOC=30700`、`PAGE_COMMIT_ON_DEMAND` 默认）
- rolldown-vite #577（Vite 8 dev 内存约为 Vite 5 的 4 倍）
- Rolldown #9330（dev 内存约 7 倍）、#11143（mimalloc 未归还）——由 #11655 关闭
- Rolldown #11185（`oxc_allocator out of memory` panic）

## 6. Rolldown 1.3.4 对本仓的影响

| 维度      | 影响                                                                                                                      |
| --------- | ------------------------------------------------------------------------------------------------------------------------- |
| 去重      | 若把 electron-vite 的 `1.2.16` 对齐到 `1.3.4`，dev 进程只剩一份 Rolldown/native binding，少一套 Rust 运行时与 mimalloc 堆 |
| 内存      | 空闲 500ms 自动归还；峰值下降；Windows 提交内存默认下降                                                                   |
| 磁盘/安装 | 少一份 binding（约 22MB）与一个 rolldown 副本；`1.3.4` 已在 pnpm store，可离线安装                                        |
| 构建行为  | 空闲后首次重建需重新取回内存，可能略慢；可用 `ROLLDOWN_MEMORY_RECLAIM_DELAY=off` 回退                                     |
| 兼容风险  | electron-vite 声明 `~1.2.10`，强制 `1.3.4` 超出范围；但其仅裸 import，未调用具体 API，风险主要在行为面                    |
| 验证要求  | 必须实跑 dev（≥10 分钟）+ 构建 + `pnpm check:changed`；观察插件面板与 `spec.status`                                       |
| 残余风险  | 若闪退实际来自 Vite 的 `1.3.4` 链路，升级只降低基线内存；系统提交内存压力仍是触发条件                                     |

落地方案（12-28 已随上游 `v1.4.324` 对齐执行，见第 7 节）：

```jsonc
// package.json
"pnpm": { "overrides": { "rolldown": "1.3.4" } }
```

```powershell
pnpm install --offline
# 用缓解参数复跑，观察 node/Electron 工作集与提交内存
```

> 12-28 实际结果：上游 `v1.4.324` 已把 Vite 升到 `8.4.4`（rolldown `1.5.1`），但 `electron-vite@6.0.0` 仍带 `1.2.16`，双版本未去重；`pnpm.overrides` 去重方案仍未执行。

> 12-28 晚更新：去重已执行（见 §7.2）。pnpm 12 不再读取 `package.json` 的 `pnpm` 字段，override 写在 `pnpm-workspace.yaml` 的 `overrides` 下。

## 7. 复跑与验证记录

缓解组合（已执行，12-09）：

```text
ORCA_DEV_BUNDLED=0
NODE_OPTIONS=--max-old-space-size=4096
单实例
直接执行三段 dev 脚本（绕过 pnpm dev 的隐式 install）
```

> **基线适用范围（12-31 复核）**：以上 `ORCA_DEV_BUNDLED=0` 仅适用旧基线（v1.4.299 及之前）；对齐 `v1.4.324` 后该参数会导致渲染器崩溃，必须使用默认 bundled dev 模式。见 §7.4。

读数：

| 指标          | 结果                                        |
| ------------- | ------------------------------------------- |
| 运行时长      | 约 10 分钟                                  |
| node 峰值     | 约 0.83GB                                   |
| Electron 峰值 | 约 0.43GB                                   |
| OOM           | 未复现                                      |
| 插件          | running                                     |
| `spec.status` | `P-001 / Step 7 / gate passed / evidence 1` |
| UI graph      | `unavailable`（隐藏窗口）                   |
| 插件截图      | 超时（隐藏窗口 + 非打包渲染器）             |

未完成验证（12-31 复核）：

- `pnpm.overrides` 去重 `rolldown` 后的同口径复跑与读数对比 —— **已完成**，见 §7.2
- `graphState unavailable` 与 `plugin shot` 超时的根因
- 闪退时的完整 Rolldown worker 堆栈（用于判断触发链路）

### 7.1 对齐上游 `v1.4.324` 后的复跑（12-28）

**上游版本更新评估（12-27）**：

| 项                | 结果                                                                                                         |
| ----------------- | ------------------------------------------------------------------------------------------------------------ |
| 上游仓库          | `stablyai/orca`（fork 的 parent）                                                                            |
| 上游最新正式版    | `v1.4.324`（2026-12-27，tag commit `d785a30f`）                                                              |
| 上游 `main`       | `8e178774`（2026-12-28 10:22Z）；领先 `v1.4.324` **1,640** / 落后 **12**（已分叉，release 分支 cherry-pick） |
| 本仓 fork 基线    | `6b1314b8`（2026-12-07，落在 v1.4.295 与 v1.4.296 之间）                                                     |
| 基线 → `v1.4.324` | **11,229** commits；基线 → 上游 main **12,857** commits                                                      |
| 漏掉的 release    | 28 个（v1.4.296–v1.4.324）；fork 合并后漏 22 个（v1.4.302–v1.4.324）                                         |
| 版本号口径        | `package.json` 的 `1.4.214` 是上游 main 占位号（上游 main 至今也是 1.4.214），判断落后看 tag                 |

上游发布亮点（v1.4.296–v1.4.324 摘要）：

| 版本         | 日期  | 主题                                                            |
| ------------ | ----- | --------------------------------------------------------------- |
| v1.4.300     | 12-09 | 一步浏览器导入、Workspace Cleanup 改进、手机连接更稳            |
| v1.4.310     | 12-14 | 多窗口、Antigravity 登录、Telegram 连接器、性能                 |
| v1.4.320/321 | 12-23 | 可定制侧边栏分组、可拖动终端面板                                |
| v1.4.322     | 12-24 | 跨窗口拖拽、重开已关闭会话（Ctrl+Shift+T）、Muse Code 支持      |
| v1.4.323     | 12-25 | Bot 置顶、Needs You 徽标、Claude subagent 跟踪、远程终端更快    |
| v1.4.324     | 12-27 | GitHub 任务直派 bot、agent 控制浏览器标签标识、Android 视频保存 |

插件兼容性检查：

| 检查项                                                       | 结果                                                                                     |
| ------------------------------------------------------------ | ---------------------------------------------------------------------------------------- |
| 清单格式 `manifestVersion: 2`                                | 仍现行（1.4.245+ 用 2）；官方明确新字段/贡献点只做增量、`manifestVersion` 仅语义变更时升 |
| `trusted-worker` / `pluginApi: 1` / `contributes.mcpServers` | 上游仍在；`mcpServers` 自 1.4.276 起支持；本插件 `engines.orca >=1.4.276` 满足           |
| Hooks `agent.prompt.before` / `agent.tool.after`             | 上游文档仍保留，语义未变                                                                 |
| 插件依赖的宿主文件                                           | `mcp-plugin-server-sync.ts`、`terminal-send-plugin-hook.ts`、`agent-hooks/` 均仍在       |
| 路径冲突                                                     | 上游无 `examples/`；本仓 `examples/plugins/spec-workflow` 纯新增，无冲突                 |
| CI                                                           | 插件 workflow 只跑本插件测试，不受上游测试精简影响                                       |

依赖差异与风险：

| 依赖          | 对齐前                         | 上游 v1.4.324 / main | 说明                                             |
| ------------- | ------------------------------ | -------------------- | ------------------------------------------------ |
| electron      | 45.6.1                         | 45.8.2               | 本地缓存只有 45.6.1/40.9.3，升级需重新下载       |
| vite          | ^8.4.1                         | ^8.4.4               | 含 rolldown 1.5.1                                |
| rolldown      | 无根依赖（vite 8.4.1 → 1.3.4） | 根依赖 ^1.5.1        | 上游 lockfile 仍双版本（1.2.16 + 1.5.1），未去重 |
| electron-vite | ^6.0.0                         | ^6.0.0               | 仍带 1.2.16                                      |
| node / pnpm   | 24 / 12.18.0                   | 24 / 12.18.0         | 一致                                             |

风险与阻塞（同步前）：

- **10 个未提交核心文件是旧快照残留**：时间戳 12-07 21:06（+08），早于基线提交 12-07 21:38；内容恰好撤销上游 #59493（插件 worker fatal 日志 + crash window 重启预算）、worktree 删除的 `symlinked-git-marker` 防护、CLI `--on bot` 文案；未进入 fork 历史。同步前已备份到 `.build/stale-core-revert-20261228.diff` 并 `git restore`。
- 本地浅克隆 + partial clone，不能直接 merge 1.1 万+ 提交，需浅取新基线再重放 4 个提交。
- 上游 `main` 是移动靶：12-28 单日 07:17–10:22 UTC 约 200 条提交；且 main 含未发布改动，不作同步目标。

**同步方式（方案 A）**：

| 步骤         | 结果                                                                                                                          |
| ------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| 旧快照残留   | 10 个核心文件（7 M / 3 D）为 12-07 旧快照，备份到 `.build/stale-core-revert-20261228.diff` 后 `git restore`                   |
| 文档提交     | `9e8ec79 docs(spec-workflow): archive P-002 rolldown OOM analysis and API path notes`                                         |
| 备份         | tag `backup/pre-v1.4.324` → `9e8ec79`（已推送 fork）                                                                          |
| 上游基线     | `v1.4.324` → `d785a30f`（2026-12-27）；fork 新增 tag `v1.4.324`                                                               |
| 重放         | GitHub API：以 `v1.4.324` tree 为 `base_tree`，引用 73 个插件 blob + 上传 2 个文档 blob → tree `816bf1bf` → commit `d180f392` |
| fork main    | `PATCH` 到 `d180f392`；本地浅取并补齐 34,413 个 blob，关闭 sparse-checkout；`main == origin/main`                             |
| 相对上游差异 | 75 files, +7,556 insertions（仅新增，无修改/删除）                                                                            |

依赖升级（`pnpm install --frozen-lockfile`，2m47s；npmjs 直连超时，临时使用 `registry.npmmirror.com`，未持久化）：

| 依赖          | 对齐前         | 对齐后                     |
| ------------- | -------------- | -------------------------- |
| Electron      | 45.6.1         | 45.8.2                     |
| Vite          | 8.4.1          | 8.4.4                      |
| Rolldown      | 1.2.16 + 1.3.4 | 1.2.16 + 1.5.1（仍双版本） |
| electron-vite | 6.0.0          | 6.0.0                      |

验证读数：

| 指标                      | 结果                                                                                                                                          |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Python 测试               | 31/31 OK                                                                                                                                      |
| Node worker 测试          | 11/11 pass                                                                                                                                    |
| dev 启动                  | `ORCA_BACKGROUND_LAUNCH=1` 隐藏窗口，`ORCA_DEV_BUNDLED=0`（旧基线参数，v1.4.324 下不可用，见 §7.4），`NODE_OPTIONS=--max-old-space-size=4096` |
| 运行时长                  | 10.6 分钟                                                                                                                                     |
| node（electron-vite dev） | 稳定 ~842MB                                                                                                                                   |
| Electron 进程合计         | ~1.4GB（主进程 ~448MB、renderer ~564MB、其余 ~424MB）                                                                                         |
| OOM / panic               | 未复现                                                                                                                                        |
| 插件                      | `local.spec-workflow 0.1.0 running trusted-worker, dev`                                                                                       |
| `spec.status`             | `ok: true`，`P-001 / Step 7 (CHECKLIST) / gate passed / evidenceCount 1`（仅“gate reading older than 24h”提示）                               |
| 实例状态                  | 已停止，残留进程 0；`%APPDATA%\orca-dev` 保留；误建的 `%APPDATA%\orca` 已清理                                                                 |

排障插曲：首次启动失败是当前 Shell 进程环境仍带 `ELECTRON_FORCE_IS_PACKAGED=true`（用户/系统环境变量为空），导致 Electron 走入 `app.asar` 路径并误用 `Roaming\orca` 配置；清除该进程变量后重启正常。

结论：对齐 `v1.4.324` 后，Vite 侧 Rolldown 从 `1.3.4` 升到 `1.5.1`（含 #11655 空闲回收），10 分钟复跑无 OOM；但 `electron-vite` 仍带 `1.2.16`，双运行时未消除，`pnpm.overrides` 去重仍是下一步。

### 7.2 rolldown 去重复跑（12-28 晚）

改动：

| 文件                  | 变更                                                                                                           |
| --------------------- | -------------------------------------------------------------------------------------------------------------- |
| `pnpm-workspace.yaml` | `overrides` 新增 `rolldown: 1.5.1`（pnpm 12 不再读取 `package.json` 的 `pnpm` 字段，写入该字段会被忽略并告警） |
| `pnpm-lock.yaml`      | 移除 `rolldown@1.2.16` 与 `@rolldown/binding-win32-x64-msvc@1.2.16` 等条目（-179 行）                          |

安装与解析：

| 项                 | 结果                                                                                                                  |
| ------------------ | --------------------------------------------------------------------------------------------------------------------- |
| 安装               | `pnpm install --no-frozen-lockfile`（npmmirror 临时 registry），1m38s；随后 `--frozen-lockfile` 通过                  |
| electron-vite 解析 | `rolldown@1.5.1`（`.pnpm/rolldown@1.5.1`）                                                                            |
| vite 解析          | `rolldown@1.5.1`（同一路径）                                                                                          |
| lockfile           | 仅 `rolldown@1.5.1` 与 `@rolldown/binding-win32-x64-msvc@1.5.1`                                                       |
| 残留清理           | 手动删除 `.pnpm/rolldown@1.2.16`、`.pnpm/@rolldown+binding-win32-x64-msvc@1.2.16`、`.pnpm/@oxc-project+types@0.156.0` |

复跑读数（同口径：`ORCA_BACKGROUND_LAUNCH=1`、`ORCA_DEV_BUNDLED=0`（旧基线参数，v1.4.324 下不可用，见 §7.4）、`NODE_OPTIONS=--max-old-space-size=4096`、单实例）：

| 指标                      | 去重前（§7.1）                      | 去重后（§7.2）                      |
| ------------------------- | ----------------------------------- | ----------------------------------- |
| 运行时长                  | 10.6 分钟                           | 10.4 分钟                           |
| node（electron-vite dev） | ~842MB                              | ~850MB                              |
| Electron 主进程           | ~448MB                              | ~390MB                              |
| Electron renderer         | ~564MB                              | ~519MB                              |
| Electron 合计             | ~1.4GB                              | ~1.3GB                              |
| OOM / panic               | 未复现                              | 未复现                              |
| 插件                      | running                             | running                             |
| `spec.status`             | P-001/Step 7/gate passed/evidence 1 | P-001/Step 7/gate passed/evidence 1 |
| 实例状态                  | 已停止                              | 已停止，残留进程 0                  |

结论：去重后 dev 进程只加载一份 Rolldown native binding，Electron 侧内存约降 100MB，10 分钟复跑无 OOM；node 侧峰值基本持平（~850MB）。

### 7.3 去重后回归验证（12-30）

基线 `origin/main` 已包含去重提交，默认 `check:changed` 只看到未跟踪的 `.codebuddy/settings.local.json`，因此改用 `--base=2aeb16b2` 覆盖去重提交（含 `pnpm-workspace.yaml`、`pnpm-lock.yaml` 与文档改动）。

| 步骤     | 结果                                                                                                                                     |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| 首次运行 | 63 项：62 通过、1 失败；`test file runners` 报 `No test runner collects examples/plugins/spec-workflow/impl/plugin/test/worker.test.mjs` |
| 修复     | `config/scripts/ci/unit-selection/check-test-file-runners.mjs` 的 `TEST_RUNNERS` 登记 `spec-workflow-plugin.yml` 的 `node --test` runner |
| 复跑     | 64/64 通过（57.8s），含 `oxlint`、typecheck（5 个 tsconfig）、`test file runners` 等                                                     |
| 提交     | `8ae9d7bc fix(ci): register spec workflow plugin test runner in TEST_RUNNERS`（已推送 `origin/main`）                                    |

### 7.4 `ORCA_DEV_BUNDLED=0` 在 v1.4.324 下失效（12-31 复核）

- 现象：对齐 `v1.4.324` 后，带 `ORCA_DEV_BUNDLED=0` 启动 dev 时渲染器崩溃；移除该参数（默认 bundled dev）后正常。
- 根因：`config/build-plugins/renderer-bundled-dev.ts` 在 `ORCA_DEV_BUNDLED=0` 时关闭 `bundledDev`；渲染器模块链 `src/shared/agent-status/contracts/agent-status-run.ts` → `src/shared/agent-hook-listener/transport/agent-hook-relay.ts` 引入 `node:crypto`，非 bundled 模式下被 Vite 当作浏览器外部模块处理，渲染器启动失败。
- 结论：旧缓解参数（§7 的 `ORCA_DEV_BUNDLED=0`）仅适用旧基线（v1.4.299 及之前）；v1.4.324 及之后统一用默认 bundled dev 模式（可继续保留 `NODE_OPTIONS=--max-old-space-size=4096`、单实例与三段脚本）。
- 复验：P1 单 Bot 全流程验证即用默认 bundled 模式 + `--shared-profile` + 显式 `REMOTE_DEBUGGING_PORT=9348` 通过（详见 `../p003-task-collaboration/RESEARCH.md` §14.1）。

## 8. 建议下一步

1. **已完成**：`pnpm-workspace.yaml` 的 `overrides` 对齐 `rolldown: 1.5.1`，去重后按第 7 节口径复跑通过（§7.2）。
2. **已完成**：`check:changed --base=2aeb16b2` 64/64 通过（§7.3，修复 `8ae9d7bc`）；插件面板/`spec.status` 未在 12-30 重跑，沿用 12-28 §7.2 读数。
3. **可选**：复跑时对比 `MIMALLOC_PURGE_DELAY=0` 保留/移除的 CPU 与重建耗时；如有回退再调 `ROLLDOWN_MEMORY_RECLAIM_DELAY`。
4. **上游**：若升级后仍能稳定复现 panic，按 Rolldown 模板提交最小复现与 debuginfo binding。
5. **环境**：保持单实例；OOM 复现时先看 Event 2004 与系统提交内存，再怀疑代码。
6. **dev 启动参数**：v1.4.324+ 不要设置 `ORCA_DEV_BUNDLED=0`（渲染器会因 `node:crypto` 外部化崩溃）；默认 bundled dev 即可（§7.4）。

## 9. 证据索引

| 证据                   | 位置                                                                                                       |
| ---------------------- | ---------------------------------------------------------------------------------------------------------- |
| dev 运行面板截图       | `.build/p001-verify-dev-2218.png`                                                                          |
| 安装版面板截图         | `.build/p001-verify-final.png`                                                                             |
| p001 时间线与缓解记录  | `../p001-orca-spec-workflow/DEVLOG.md`                                                                     |
| dev 启动环境封装       | `config/scripts/development/launch/dev-rolldown-runtime-env.mjs`                                           |
| 构建线程上限           | `config/scripts/tool-invocation/rolldown-thread-limit.mjs`                                                 |
| Runtime RPC / API 路径 | `../p001-orca-spec-workflow/DEVLOG.md`「Orca API 路径与主窗口对话链路」节                                  |
| 对齐 v1.4.324 同步产物 | `.build/gh-sync-plan.ps1`、`.build/gh-sync-result.json`、`.build/pnpm-install.log`、`.build/dev-4-run.log` |
| 去重复跑产物           | `.build/pnpm-install-override.log`、`.build/dev-5-override.log`                                            |
| 去重后回归修复         | 提交 `8ae9d7bc`；`config/scripts/ci/unit-selection/check-test-file-runners.mjs`（§7.3）                    |
| 旧快照残留备份         | `.build/stale-core-revert-20261228.diff`、`.build/pre-sync-status-20261228.txt`                            |

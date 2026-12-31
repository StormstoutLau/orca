---
id: p001-orca-spec-workflow-ACCEPTANCE
type: discovery
version: 1.5
status: resolved
date: 2027-01-01
depends: 'p001-orca-spec-workflow-CHECKLIST v1.3, p001-orca-spec-workflow-IMPLEMENTATION v1.4, p001-orca-spec-workflow-DESIGN v1.7'
upstream: null
---

# P-001 Step 10 审查验收报告（ADD 四阶段 + 取证矩阵）

> **执行日**: 2026-12-09（v1.2：真机 UI 5 + 真机读数 6/7 复验回写；v1.3：2026-12-30 回填 CI 平台证据；v1.4：2026-12-31 P1 增量 MCP-6/MCP-7/SIG-6；v1.5：2027-01-01 验收收尾——COMPAT-3 降级 E3、PERF-5 CDP 实测、lazy import 优化、RULE-5 收尾复审）
> **验收结论**: **通过**（100/100 通过、0 失败、0 待办；口径见 CHECKLIST §10.2 与本文 §8）
> **本文件角色**: Step 10 审计报告——ADD 四阶段、Iron Law、取证矩阵（RULE-6）；逐项验收状态在 [CHECKLIST.md](./CHECKLIST.md)；异构复审见 [REVIEW-A1.md](./REVIEW-A1.md)

---

## 1. 取证矩阵（RULE-6）

| 取证手段（等级）                          | 覆盖项                                           | 结果                                                                                                                                                                                                                                                                           |
| ----------------------------------------- | ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Python `unittest discover`（E1）          | ERR-1/6/7/9/12/16、SIG、BATCH-1/2、INV-3/4/5/6/8 | 25/25 OK（2.45s）                                                                                                                                                                                                                                                              |
| Node `node --test`（E1）                  | HOOK deny 逻辑、worker 接线、fallback            | 4/4 pass                                                                                                                                                                                                                                                                       |
| `oxlint impl/plugin impl/scripts`（E1）   | 代码卫生、禁止空 catch                           | 0 warnings / 0 errors                                                                                                                                                                                                                                                          |
| `dc_validator --check-all` × 4 文档（E1） | DOC-1~4、DC1-DC6                                 | 4 文件 0 违规                                                                                                                                                                                                                                                                  |
| E2 边界脚本（E2，含对抗场景）             | ERR-10、I-11 截断、ERR-5、BATCH-2、I-4 穿越      | [step10-boundary.json](./evidence/step10-boundary.json) 全符合                                                                                                                                                                                                                 |
| `tools/list` schema 导出（E1）            | SIG-1~5                                          | [tools-schema.json](./evidence/tools-schema.json) 与 IMPLEMENTATION §3.6 一致                                                                                                                                                                                                  |
| 真机 UI（E1）                             | PLUG-1/2/3、PANEL-1/2、CMD-1/2/3、HOOK-1/2       | validate/check/running；`plugin shot --act` 刷新 `ok=true`；`dev request` 三命令摘要；fresh fail → deny / fresh pass → continue（[step10-ui-readings.json](./evidence/step10-ui-readings.json)）                                                                               |
| 真机读数（E1/E2）                         | HOOK-3、ERR-2/4/13、PERF-1/2                     | evidence 主路径新增行；Node 10/10；hook 缓存 0.43ms、超时 1505ms；status p95 1.4ms（[perf-status.json](./evidence/perf-status.json)）                                                                                                                                          |
| CI matrix（E1）                           | COMPAT-2、COMPAT-5                               | [run 48285952965](https://github.com/StormstoutLau/orca/actions/runs/48285952965)：ubuntu/windows × Python 3.10/3.13 四作业通过（`pip install -e`、unittest 含 MCP 协议、`node --test`）；macOS 两作业 cancelled；fork workflow 已 `disabled_manually`（2026-12-31 21:33 +08） |
| 真机首屏 CDP（E1，2027-01-01）            | PERF-5                                           | [perf5-first-screen.json](./evidence/perf5-first-screen.json)：dev 隐藏窗口（bundled、CDP 9350）`plugins.shot` 解除节流路径 12/12 <1000ms（fresh 551–981ms；缓存过期 818–838ms）；隐藏 click 路径 fresh 136–176ms；lazy import 后 CLI status spawn 206–240ms                   |
| 读码 + 锚点（E3，COMPAT-3 降级）          | COMPAT-3                                         | 同降级方法（P-004 COMPAT-2；证据强度弱一档：无 macOS E1 且存在平台分支）：POSIX 锚点 `resolvePython` python3 回退、`filelock/_unix.py` fcntl、便携 config XDG 分支、`runner.py` `os.killpg`/`shlex.join`；本地 Windows Python 47/47、Node 11/11                                |
| 目录对照（E2，方法降级）                  | INV-2 零核心改动                                 | 本批写入仅 `impl/**` 与 `spec/p001-orca-spec-workflow/**`；非 git 仓库无法 `git diff`，如实声明                                                                                                                                                                                |
| 读码（E3，锚点）                          | INV-1、ERR-13、I-12 POSIX                        | `evidence.py#_redact`、`filelock/_unix.py#L18/L70`；锚点以 sha256+mtime 绑定（非 git 仓替代 commit hash），见 [e3-anchors.json](./evidence/e3-anchors.json)                                                                                                                    |
| 卸载快照工件（E1）                        | INV-10                                           | [unload-drill.json](./evidence/unload-drill.json)：卸载后批次目录全文件 sha256+mtime 快照                                                                                                                                                                                      |
| E2 探针脚本归档（E2）                     | ERR-10/15、INV-4/11、BATCH-2                     | [p001_step10_evidence.py](./evidence/p001_step10_evidence.py)、[p001_tools_schema.py](./evidence/p001_tools_schema.py)（可重跑）                                                                                                                                               |
| P1 增量验证（12-31，E1）                  | MCP-6、MCP-7、SIG-6                              | Python 34/34、Node 11/11；真机 Bot 复跑：`spec_record_evidence` → `ev-5780ca15248d`，evidenceCount 1→2；`spec_status` strict=true；gate 2026-12-31T23:38:30+08:00 passed（§7）                                                                                                 |
| 收尾增量（E1，2027-01-01）                | PERF-5、worker CLI 延迟                          | `__main__.py` 惰性导入 `mcp_server`：CLI status spawn 1205–1313ms → 206–240ms；worker 缓存过期请求 1343ms → 271ms；Python 47/47、Node 11/11；`perf5-first-screen.json`                                                                                                         |

> 矩阵风险分级：P0 审计项（不变式、隔离边界、安全相关）均已绑定 E1/E2 证据；E3 仅用于非阻断项；E5 只出现在未覆盖清单。

---

## 2. ADD Phase 0：Spec 质量门（RULE-5 复审后重评）

> 阈值自声明：A≥4.5 / B≥3.5 / C<3.5。v1.0 自评 4.6/A 被 REVIEW-A1 F-R5-7 指出依据过强；修复后重评如下。

| 维度       | 得分（0-1） | 依据（收敛到已验证范围）                                                                                |
| ---------- | ----------- | ------------------------------------------------------------------------------------------------------- |
| 可测试约束 | 0.8         | I-1~I-12 均有单测或 E1/E2；但 ERR-11/面板 50 条的 DoD 经 DEV-9/实现回写才闭合                           |
| 模块映射   | 0.9         | DESIGN §3.2 ↔ IMPLEMENTATION §2.3 一一对应（DEV-2/7 布局偏差已回写）                                    |
| 接口契约   | 0.9         | tools/list schema / CLI / worker 读数一致；GATE_PARSE_ERROR 归属经 DEV-10 澄清                          |
| 修正项     | 1.0         | REVIEW-D1（5 P2）/REVIEW-I1（2 P2）/REVIEW-A1（1 P1+5 P2）全部修复并带回归测试                          |
| 跨模块契约 | 0.8         | 读路径有协议测试+真机 CLI；evidence **写主路径**真机仅 fallback 日志（F-A5），worker 测试为 mock client |
| **总分**   | **4.4 / 5** | **档位：B（重评）**                                                                                     |

## 3. ADD Phase 1：审计发现

| 编号 | 严重性 | 发现                                                                                                                                                | 证据                                                                         | 处置                                                                                                                                                                                                                                                                     |
| ---- | ------ | --------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| F-A1 | P3     | ~~64KB 硬上限分支不可达~~ **更正（F-R5-2）**：两分支均可达（50×1400 files → truncated=true；70KB 附加字段 → 抛码）；v1.0 的 E2 场景未超阈值导致误判 | 对抗单测 `test_truncation_policy_drops_files`/`test_hard_limit_raises`（E1） | 已修复：补对抗回归；表述更正                                                                                                                                                                                                                                             |
| F-A2 | P3     | 坏行静默跳过不计数                                                                                                                                  | `test_bad_lines_skipped`                                                     | **已修复（F-R5-3）**：`read_report.badLines` + status warnings `evidence_bad_lines=N`（DEV-9）                                                                                                                                                                           |
| F-A3 | P3     | 命令 handler 无法从 CLI 直接触发                                                                                                                    | H1-H2-REAL 同类观察                                                          | **已缓解**：注册 panel 别名，`dev request spec.refresh/runGate/showStatus` 验证同一实现；命令面板点击仍属框架 guarantee（F-A3 保留说明）                                                                                                                                 |
| F-A4 | P2     | REVIEW-I1 两项 P2（双根模型、session 命名）的修复回归                                                                                               | `test_paths` batches_dir、`test_gate` session 前缀闭环                       | 已修复并验证                                                                                                                                                                                                                                                             |
| F-A5 | P3     | evidence 主路径真机未验证（真机未配置 SPEC_ROOT，走 fallback）                                                                                      | v1.1 前日志                                                                  | **已解除**：官方 `settings.set` 配置后，`agent.tool.after` 成功写入 `evidence/agent-tool.jsonl`（`ev-a45988958a2a`），status `evidenceCount=1`                                                                                                                           |
| F-A6 | P3     | 取证方法记录：PowerShell 字符串 hash 对照出现假阳性（编码差异），mtime 对照为准                                                                     | 卸载演练读数                                                                 | 方法声明，不改产物                                                                                                                                                                                                                                                       |
| F-A7 | P3     | PERF-5 首屏指标不可得：端到端 `plugin shot` 4.6s 含 CLI 启动/截图，不等于首屏渲染                                                                   | [panel-refresh.json](./evidence/panel-refresh.json)                          | **已关闭（2027-01-01）**：CDP MutationObserver 实测（[perf5-first-screen.json](./evidence/perf5-first-screen.json)）12/12 <1000ms；lazy import 修复 worker CLI spawn；见 §8                                                                                              |
| F-A8 | P2     | 真机面板报 `spec_workflow_mcp is not installed for this Python`：GUI PATH 把 `python` 解析到 Python 3.12（无包）                                    | 用户 UI 报错；`Get-Command python/python3/py` 显示 3.12/Store alias          | **已修复**：`resolvePython` 增加 import 探针；清单默认 `pythonPath` 写绝对 Anaconda；修正持久化 settings 与 MCP command（已备份）。复验 [panel-fixed.png](./evidence/panel-fixed.png)                                                                                    |
| F-A9 | P3     | COMPAT-3 macOS 无可用 runner：CI run 48285952965 两作业 cancelled；fork workflow 已 `disabled_manually`                                             | CHECKLIST §7 COMPAT-3                                                        | **已关闭（降级 E3）**：同降级方法（P-004 COMPAT-2）读码 + POSIX 锚点（`resolvePython` python3 回退、`filelock/_unix.py` fcntl、XDG config 分支、`runner.py` `os.killpg`/`shlex.join`）；证据强度弱于 P-004（无 macOS E1 且存在平台分支），已在 §8 说明；不再等待 fork CI |

## 4. ADD Phase 2/3：修复与 Iron Law

- Phase 2：Phase 1 中无 P1；P2（F-A4）已在 Step 5/6 回写中修复；P3 全部登记。
- Iron Law 四类盲区：
  - [x] 断言恒真式：测试断言具体值（batch/step/错误码/文件名），无恒真断言
  - [x] 单文件检查盲区：7 个测试文件覆盖 7 个实现模块（paths/status/runner/evidence/tools/protocol/worker）
  - [x] 设计独有约束有测试或取证：I-3/I-4/I-5/I-6/I-8/I-11 单测；I-2/I-7/I-9/I-10 E1/E2；I-1/I-12 E3+部分 E1
  - [x] 修正阻断项有测试：F-I1-1→`test_paths` 双根；F-I1-2→`test_gate` session 前缀 + `test_status` 前缀读数闭环
- TDD 红→绿：红 6 errors（`ModuleNotFoundError`）→ 绿 25/25；Node 4/4；无 skip/无 todo。

## 5. 验收决定（同步 CHECKLIST §10.2）

**通过**（100/100 通过、0 失败、0 待办）。收尾口径：

1. COMPAT-3（macOS）：按 P-004 COMPAT-2 的同降级方法降级 E3——CI run 48285952965 macOS 两作业 cancelled，fork workflow 已 `disabled_manually`（2026-12-31 21:33 +08）无法补跑；读码 + POSIX 锚点见 CHECKLIST §7。证据强度弱于 P-004（P-001 无 macOS E1 且代码含平台分支，已补 `runner.py` `os.killpg`/`shlex.join` 锚点）。
2. PERF-5（面板首屏）：dev 隐藏窗口（bundled、CDP 9350）`plugins.shot` 解除节流路径 12/12 <1000ms（fresh 551–981ms；worker 缓存过期 818–838ms）；隐藏 click 路径 fresh 136–176ms；lazy import 后 CLI status spawn 206–240ms（原 1205–1313ms）。测量细节与 caveat 见 [perf5-first-screen.json](./evidence/perf5-first-screen.json) 与 §8。
3. RULE-5：P-001 原复审（[REVIEW-A1.md](./REVIEW-A1.md)，Qwen4-Max）保持有效；收尾增量经 Qwen 3.8 Flash Next（opencode CLI）复审，见 [REVIEW-R5-CLOSE.md](./REVIEW-R5-CLOSE.md)。

## 6. 签字

| 角色                      | 签字                                                                            | 日期       |
| ------------------------- | ------------------------------------------------------------------------------- | ---------- |
| 实施者（自评+修复）       | GLM-5.3-Flash 会话                                                              | 2026-12-09 |
| 独立审查者（RULE-5）      | Qwen4-Max（[REVIEW-A1.md](./REVIEW-A1.md)：BLOCK→修复后 resolved）              | 2026-12-09 |
| 实施者（收尾增量）        | DeepSeek-V4.1-Flash 会话                                                        | 2027-01-01 |
| 独立审查者（收尾 RULE-5） | Qwen 3.8 Flash Next（opencode CLI，[REVIEW-R5-CLOSE.md](./REVIEW-R5-CLOSE.md)） | 2027-01-01 |

## 7. 增量修订（2026-12-31，P1 缺口 g1/g2）

- **g1 显式 evidence 写入**：新增 MCP 工具 `spec_record_evidence(summary, batch?, kind?, tool?, status?, files?)`；只追加 `evidence/agent-tool.jsonl`，`batch`/`step` 由服务层推导，字段非法抛 `MCP_INVALID_INPUT`；返回 `{ok, id, path, batch, step, evidenceCount, record}`。SOUL.md 要求每步结束调用。
- **g2 strict 修正**：`SpecStatus.strict` 由硬编码 `false` 改为读取便携 config 的 `strictGate`（worker 在 activate/`spec.configure` 写入）。
- **读数**：Python 34/34、Node 11/11；真机 dev 默认 bundled 模式，`Spec Commander` Bot 复跑：`spec_status` strict=true/evidenceCount=1 → `spec_gate` ok=true/exitCode=0 → `spec_audit` ok=true → `spec_record_evidence` 写入 `ev-5780ca15248d`（kind=agent.step，files=CHECKLIST.md）→ `spec_status` evidenceCount=2、gate 2026-12-31T23:38:30+08:00 passed、warnings=[]。
- **g3 文档**：P-002 v1.4 §7.4 与 DEVLOG 标注 `ORCA_DEV_BUNDLED=0` 仅适用旧基线（v1.4.299）；v1.4.324 下该参数导致渲染器因 `agent-hook-relay.ts` 的 `node:crypto` 被 Vite 外部化而崩溃，默认 bundled dev 正常。

## 8. 验收收尾（2027-01-01）

- **COMPAT-3 降级 E3**：fork `spec-workflow-plugin` workflow 已 `disabled_manually`（2026-12-31 21:33 +08），CI run 48285952965 macOS 两作业此前 cancelled；按 P-004 COMPAT-2 的同降级方法降级 E3（POSIX 锚点见 CHECKLIST §7，含 `runner.py` `os.killpg`/`shlex.join`），不再等待 fork CI。证据强度弱于 P-004：无 macOS E1 且代码含平台分支，如实声明。
- **PERF-5 实测与优化**：
  - 测量：dev 隐藏窗口（`ORCA_BACKGROUND_LAUNCH=1`、`--shared-profile`、默认 bundled、CDP 9350）；`plugins.shot` 打开面板期间解除后台节流，CDP MutationObserver 记录 DOM 可见时间；另测隐藏窗口 click 路径与 worker RPC 延迟。原始读数见 [perf5-first-screen.json](./evidence/perf5-first-screen.json)。
  - 发现：worker 每次状态缓存（5s TTL）过期会 spawn `python -m spec_workflow_mcp status`；`__main__.py` 顶层导入 `mcp_server` 导致每次多加载 MCP SDK 约 1s（CLI spawn 1205–1313ms）。隐藏窗口 click 路径在缓存过期时因 background throttling 出现 1.15–1.18s 渲染延迟（首跑 954.9ms 亦为缓存过期/冷启动混合）；`plugins.shot` 解除节流后同状态 818–838ms。
  - 优化：`__main__.py` 仅在 serve 路径惰性导入 `mcp_server`；CLI status spawn 206–240ms，worker 缓存过期请求 1343ms → 271ms。
  - 结果：`plugins.shot` 路径 12/12 <1000ms（fresh 551–981ms，最大值距阈值 19ms；stale 818–838ms）；隐藏 click 路径 fresh 136–176ms；冷启动首次面板 chunk 由 Vite dev 按需编译约 1.24s 属 dev-only（打包构建预编译 chunk 为 E3 推断、未实测），不计入 DoR「worker 已热」口径。每次 shot 运行前均切回主页使面板卸载重挂（`panel_surface_ms` 21–37ms）；MutationObserver 记录 DOM 变更作为「可见」代理（解除节流条件下），非像素级测量。
- **回归**：Python 47/47 OK（2.473s）、Node 11/11 pass；子集文档校验 `DC subset check passed: 26 files`；F 盘 `dc_validator --check-all` `26 文件，2 结果(skip 无 front-matter)，0 违规`；`spec_gate dc-validator` ok=true exit=0（257ms）；`spec_audit --phase all` ok=true（259ms）。
- **RULE-5 收尾复审**：Qwen 3.8 Flash Next（opencode CLI · `local/qwen3.8-flash-next`）独立复审增量与文档，报告与回写见 [REVIEW-R5-CLOSE.md](./REVIEW-R5-CLOSE.md)。
- **状态口径**：CHECKLIST 置 `accepted`；ACCEPTANCE/PROGRESS/REVIEWS 为 `resolved`；验收决定更新为**通过（100/100）**。

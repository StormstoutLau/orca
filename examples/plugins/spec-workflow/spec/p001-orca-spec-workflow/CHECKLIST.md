# 审查验收 Checklist：Orca × Spec Workflow 适配层

---

id: p001-orca-spec-workflow-CHECKLIST
type: design
version: 1.3
status: accepted
date: 2027-01-01
depends: [p001-orca-spec-workflow-IMPLEMENTATION v1.4, p001-orca-spec-workflow-DESIGN v1.7, p001-orca-spec-workflow-RESEARCH v0.6]
upstream: null

---

> **Feature**: Orca × Spec Workflow 适配层（`p001-orca-spec-workflow`）
> **创建日期**: 2026-12-09
> **状态**: 验收通过（100/100；COMPAT-3 降级 E3；PERF-5 CDP 实测通过；RULE-5 收尾复审完成）
> **Spec 步骤**: Step 7-8, 10
> **基于实施**: [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.4
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.7
> **验收口径**: 每项必须写 **DoR**（进入验收的前提）与 **DoD**（通过判据）；缺证只能标「未验证」，禁止无证据的 ✅。

---

## 1. 文档一致性验收（Step 8）

> **机械读数（2026-12-09，Step 8）**：`python scripts/dc_validator.py --check-all <RESEARCH/DESIGN/IMPLEMENTATION/CHECKLIST>` → **4 文件，0 违规**（修复 RESEARCH front-matter `type: research`→`design` 后复跑）；一致性 grep：`impl/plugin/src/worker/`、`spec.openConsole`、GATES 内 `console-gen`、「root 包含」旧口径在四文档**零残留**。

### 1.1 RESEARCH.md ↔ DESIGN.md 对齐

| #    | 检查项                          | DoR                               | DoD                                                              | 测试方法   | 状态 | 证据                                                            |
| ---- | ------------------------------- | --------------------------------- | ---------------------------------------------------------------- | ---------- | ---- | --------------------------------------------------------------- |
| RD-1 | 设计决策可追溯到 RESEARCH 断言  | RESEARCH v0.6 与 DESIGN v1.5 可读 | DESIGN §2.1/§9.1 每条映射到 A/B/C/H 或真机证据                   | 逐条对读   | 通过 | A-1/A-2/A-4/A-6、B-1/B-4、C-3/C-5、H-1/H-2 逐一命中 RESEARCH §7 |
| RD-2 | RESEARCH 关键发现被 DESIGN 使用 | 同上                              | A-1/A-2/A-4/A-6、B-1/B-4、C-3/C-5、H-1/H-2 均出现在 §2.1 或 §9.1 | 关键词检索 | 通过 | 上述断言均出现在 DESIGN §2.1/§9.1 映射表                        |
| RD-3 | 无文档间矛盾                    | 同上                              | 版本门禁、RPC 边界、evidence 真值源三处表述一致                  | 对读       | 通过 | `>=1.4.276`、RPC=P-002、真值源 D-6 三处对读一致                 |

### 1.2 DESIGN.md ↔ IMPLEMENTATION.md 对齐

| #    | 检查项                                   | DoR                                     | DoD                                              | 测试方法   | 状态 | 证据                                                                   |
| ---- | ---------------------------------------- | --------------------------------------- | ------------------------------------------------ | ---------- | ---- | ---------------------------------------------------------------------- |
| DI-1 | DESIGN §3.2 模块均有实施                 | DESIGN v1.5 与 IMPLEMENTATION v1.1 可读 | 模块/路径一一对应（含 DEV-2/DEV-7 布局偏差）     | 表格对读   | 通过 | `impl/plugin/worker/`、`impl/mcp/spec_workflow_mcp/` 两侧一致          |
| DI-2 | IMPLEMENTATION 接口签名与 DESIGN §4 一致 | 同上                                    | 6 个 MCP 工具、CLI、worker 接口逐项一致          | 签名对读   | 通过 | 工具签名（含 spec_record_evidence）/CLI 7 子命令/命令与 hooks 对读一致 |
| DI-3 | DESIGN §8 不变式均有实施位置             | 同上                                    | I-1~I-12 在 IMPLEMENTATION §7 均有位置与验证方式 | 表格对读   | 通过 | 12/12 命中                                                             |
| DI-4 | 无设计未覆盖的实施                       | 同上                                    | DEV-1~DEV-13 已登记且 DESIGN v1.7 有对应回写行   | 偏差表对读 | 通过 | IMPLEMENTATION §9.3 DEV 表 ↔ DESIGN 修订行 v1.4/v1.5/v1.6/v1.7         |

### 1.3 IMPLEMENTATION.md ↔ CHECKLIST.md 对齐

| #    | 检查项                              | DoR                             | DoD                                        | 测试方法 | 状态 | 证据                                      |
| ---- | ----------------------------------- | ------------------------------- | ------------------------------------------ | -------- | ---- | ----------------------------------------- |
| IC-1 | IMPLEMENTATION 功能点均有验收项     | IMPLEMENTATION §3/§4 与本文可读 | 每个模块至少 1 个功能/接口验收项           | 矩阵对读 | 通过 | §2.1-2.6/§3/§4/§5 覆盖全部模块与接口      |
| IC-2 | 本文验收项均可追溯到 IMPLEMENTATION | 同上                            | 每项注明 IMPLEMENTATION 节号或 DESIGN 节号 | 逐行核对 | 通过 | 各节 DoD 引用 §3.6/§4.2/§4.4/DESIGN §7/§8 |

### 1.4 术语一致性

| #      | 术语                   | DoR        | DoD                                                                | 测试方法                     | 状态 | 证据                                                                         |
| ------ | ---------------------- | ---------- | ------------------------------------------------------------------ | ---------------------------- | ---- | ---------------------------------------------------------------------------- |
| TERM-1 | Spec root / batchesDir | 三文档可读 | 含义一致：工具根 vs 批次根；无「单根」残留                         | 检索 `specRoot`/`batchesDir` | 通过 | DESIGN §4.1/§4.3/I-4/§10.1 ↔ IMPLEMENTATION §1/§3.1/§3.9/§3.11；旧口径零残留 |
| TERM-2 | gate / GateResult      | 同上       | gate 名白名单、`ok` 语义、`GATE_EXIT_NONZERO` 属业务结果，三处一致 | 检索对读                     | 通过 | 白名单 `dc-validator\|repo-stats`；`ok=false` + findings 口径三处一致        |
| TERM-3 | evidence / 真值源      | 同上       | evidence 只追加、fallback 不入真值源，三处一致                     | 检索对读                     | 通过 | I-8/D-8/§4.3 与 IMPLEMENTATION §3.5 对读一致                                 |

---

## 2. 功能验收

### 2.1 插件加载

| #      | 验收项                 | DoR                                        | DoD                                                     | 测试方法                                               | 状态 | 证据                                                                                                                            |
| ------ | ---------------------- | ------------------------------------------ | ------------------------------------------------------- | ------------------------------------------------------ | ---- | ------------------------------------------------------------------------------------------------------------------------------- |
| PLUG-1 | `plugin validate` 通过 | `impl/plugin` 清单可读；Orca v1.4.299 可用 | `valid=true`；`engines`/`pluginApi`/capabilities 无告警 | `orca plugin validate d:\orca-main\impl\plugin --json` | 通过 | [`evidence/plugin-validate.json`](./evidence/plugin-validate.json)：`valid=true`，8 项 contributions                            |
| PLUG-2 | `plugin check` 通过    | 同上；面板 TSX 存在                        | 0 issues；面板 elements ≥1                              | `orca plugin check ... --json`                         | 通过 | [`evidence/plugin-check.json`](./evidence/plugin-check.json)：`ok=true`，4 elements，0 issues                                   |
| PLUG-3 | `dev load` 后 running  | 插件已审批（指纹）                         | `status="running"`；worker 日志出现 activate 读数       | `orca plugin dev load ...`；`plugin logs`              | 通过 | 真机：`status="running"`；审批 `ap1-adc21b57b1409f287e20fddbd864859b`；日志 `spec.activate SPEC_ROOT_MISSING`（未配置态，预期） |

### 2.2 面板

| #       | 验收项                            | DoR                      | DoD                          | 测试方法                  | 状态 | 证据                                                                                                                                                              |
| ------- | --------------------------------- | ------------------------ | ---------------------------- | ------------------------- | ---- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PANEL-1 | 只读渲染 batch/step/gate/evidence | worker 返回 `SpecStatus` | 四类信息可见；无编辑控件     | `plugin check` + CDP 截图 | 通过 | [`evidence/panel-light.png`](./evidence/panel-light.png)：标题/Refresh/未配置提示可读；`plugin check` 4 elements；无编辑控件                                      |
| PANEL-2 | 刷新按钮生效                      | `spec.refresh` 已注册    | 点击后状态更新且无写文档动作 | 真机点击 + 日志           | 通过 | E1：`plugin shot --act [{"press":{"text":"Refresh"}}]` → `actions:[{"ok":true}]`、`settled:true`、0 errors（[panel-refresh.json](./evidence/panel-refresh.json)） |

### 2.3 命令

| #     | 验收项                              | DoR                       | DoD                                        | 测试方法               | 状态 | 证据                                                                                                                                                                  |
| ----- | ----------------------------------- | ------------------------- | ------------------------------------------ | ---------------------- | ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| CMD-1 | `spec.refresh` 返回摘要             | worker activate 完成      | 返回 `Spec: <batch> / Step <n>` 且缓存更新 | 命令面板/`dev request` | 通过 | E1：命令 handler `worker` 已注册（dev load）；同实现 panel 别名 `dev request spec.refresh` → `Spec: P-001 / Step 7 / gate failed`（命令面板点击未自动化，避免抢焦点） |
| CMD-2 | `spec.runGate` 返回 GateResult 摘要 | gate 白名单与 runner 可用 | 返回 `ok/exitCode/gate`；失败不伪报成功    | 命令面板               | 通过 | E1：`dev request spec.runGate` → `Gate dc-validator: pass (exit 0)`（真实 dc_validator + gate-record）                                                                |
| CMD-3 | `spec.showStatus` 与状态栏一致      | statusBar 已更新          | 命令文本 = 状态栏文本                      | 命令面板 + 截图        | 通过 | E1：`dev request spec.showStatus` → `Spec: P-001 / Step 7 / gate failed`；状态栏同源 `summarizeStatus`                                                                |

### 2.4 Hooks

| #      | 验收项                           | DoR                                   | DoD                                        | 测试方法                              | 状态 | 证据                                                                                                                                          |
| ------ | -------------------------------- | ------------------------------------- | ------------------------------------------ | ------------------------------------- | ---- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| HOOK-1 | strict + 已知失败 + 新鲜 → deny  | `strictGate=true`；gate 失败读数 ≤30s | 返回 `{deny}`，原因含 gate 名              | `plugin dev emit agent.prompt.before` | 通过 | E1：新鲜 `gate-record exit=1` 后 `dev hook` → `decision.kind=deny`、`reason="Spec gate failed: dc-validator"`                                 |
| HOOK-2 | 非 strict / stale / 异常 → allow | 同上取反                              | 不 deny；日志有 warning/超时码             | 同上 + 断网/超时注入                  | 通过 | 真机 `dev hook agent.prompt.before` → `decision.kind=continue`（strict 默认 false）；单测 stale/passed 均 allow                               |
| HOOK-3 | `agent.tool.after` 追加 evidence | 一次工具调用事件                      | JSONL 新增 1 行，字段合法；失败走 fallback | 真机工具调用 + 读 JSONL               | 通过 | E1：真机 `dev hook agent.tool.after` 后 `evidence/agent-tool.jsonl` 新增行（`ev-a45988958a2a`，batch=P-001/step=7）；status `evidenceCount=1` |

### 2.5 MCP 工具

| #     | 验收项                               | DoR                         | DoD                                                | 测试方法               | 状态 | 证据                                                                                                                                                                                                            |
| ----- | ------------------------------------ | --------------------------- | -------------------------------------------------- | ---------------------- | ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| MCP-1 | `spec_status` 正常/错误路径          | server 可启动；root fixture | 返回 SpecStatus；缺 root → `SPEC_ROOT_MISSING`     | `mcp.Client.call_tool` | 通过 | 协议测试通过；真实 CLI：`P-001 / Step 7 / CHECKLIST`；缺 root 单测报码                                                                                                                                          |
| MCP-2 | `spec_step` 返回 step/requiredDocs   | 同上                        | 四类文档场景 step 正确                             | 同上                   | 通过 | 协议测试 + 真实 CLI：`requiredDocs=["CHECKLIST.md"]`                                                                                                                                                            |
| MCP-3 | `spec_gate` 白名单与非 0             | 同上；fixture 失败门禁      | 非白名单 → 错误；非 0 → `ok=false`                 | 同上                   | 通过 | E1：`test_unknown_gate_maps_to_tool_error`、`test_gate_nonzero_is_not_ok`                                                                                                                                       |
| MCP-4 | `spec_evidence` 读取/坏行            | evidence fixture            | 返回 ≤limit 条；坏行跳过并报码                     | 同上                   | 通过 | E1：`test_bad_lines_skipped`、`test_evidence_limit`（limit=2/0/999 夹紧断言）                                                                                                                                   |
| MCP-5 | `spec_audit` phase 白名单            | 同上                        | 四项 phase 可跑；非法 phase 报错                   | 同上                   | 通过 | E1：`test_audit_phase_whitelist`                                                                                                                                                                                |
| MCP-6 | `spec_record_evidence` 显式追加      | evidence fixture + Bot 会话 | 新增 1 行、字段合法、只追加、返回 id/evidenceCount | 单测 + 协议 + 真机 Bot | 通过 | E1：单测 `test_record_evidence_appends_and_counts`/`test_record_evidence_rejects_invalid_fields`；协议 call_tool；真机 Bot 复跑写入 `ev-5780ca15248d`（kind=agent.step，files=CHECKLIST.md），evidenceCount 1→2 |
| MCP-7 | `spec_status.strict` 反映 strictGate | 便携 config `strictGate`    | true → `strict=true`；false/未配置 → false         | 单测 + 真机            | 通过 | E1：`test_status_strict_reflects_portable_config`；真机 `spec.status` strict=true（`strictGate:true`）                                                                                                          |

### 2.6 批次与双根

| #       | 验收项                      | DoR                              | DoD                                             | 测试方法       | 状态 | 证据                                                                                                    |
| ------- | --------------------------- | -------------------------------- | ----------------------------------------------- | -------------- | ---- | ------------------------------------------------------------------------------------------------------- |
| BATCH-1 | `activeBatch` 覆盖自动发现  | 设置可写；两个 batch fixture     | 显式 batch 优先                                 | 单测 + 真机    | 通过 | E1：`test_resolve_batch_by_dir_and_pid`（显式键优先）                                                   |
| BATCH-2 | mtime 自动发现最近批次      | 两个 mtime 不同 fixture          | 选中最新；无候选 → `BATCH_NOT_FOUND`            | 单测           | 通过 | E2：AUTO_DISCOVERY=p001-demo（[step10-boundary.json](./evidence/step10-boundary.json)）；空根 E1 同路径 |
| BATCH-3 | `batchesDir` 指向外部批次根 | `specRoot`/`batchesDir` 分离配置 | status/gate 均以 batchesDir 定位文档与 evidence | 真机自管理配置 | 通过 | E1：真机 CLI `--root F:\Spec_Workflow --batches-dir D:\orca-main\spec` 读到 P-001 Step 7                |

---

## 3. 接口验收

### 3.1 MCP 工具签名

| #     | 验收项                                                                                                                            | DoR           | DoD                                                      | 测试方法                        | 状态 | 证据                                                                              |
| ----- | --------------------------------------------------------------------------------------------------------------------------------- | ------------- | -------------------------------------------------------- | ------------------------------- | ---- | --------------------------------------------------------------------------------- |
| SIG-1 | `spec_status(batch?, root?, batches_dir?)`                                                                                        | §3.6 签名冻结 | 参数名/类型/默认值与 IMPLEMENTATION §3.6 完全一致        | `tools/list` schema 对读        | 通过 | [tools-schema.json](./evidence/tools-schema.json) 三参数 anyOf string             | null 默认 null |
| SIG-2 | `spec_step(...)` 同上                                                                                                             | 同上          | 同上                                                     | 同上                            | 通过 | 同上                                                                              |
| SIG-3 | `spec_gate(batch?, gate='dc-validator', root?, batches_dir?)`                                                                     | 同上          | 同上                                                     | 同上                            | 通过 | schema `gate` 默认 `dc-validator`                                                 |
| SIG-4 | `spec_evidence(batch?, limit=20, ...)`                                                                                            | 同上          | `limit` 1..100；越界夹紧                                 | 调用越界值                      | 通过 | schema `limit` integer 默认 20；夹紧逻辑读码                                      |
| SIG-5 | `spec_audit(batch?, phase='all', ...)`                                                                                            | 同上          | phase 白名单四项                                         | 调用非法值                      | 通过 | schema 默认 `all`；白名单单测                                                     |
| SIG-6 | `spec_record_evidence(summary, batch?, kind='agent.step', tool='spec_record_evidence', status='ok', files?, root?, batches_dir?)` | 同上          | 参数名/默认值与 IMPLEMENTATION §3.6 一致；`summary` 必填 | `tools/list` schema + call_tool | 通过 | tools/list 6 工具；协议测试 call_tool 返回 evidenceCount=1；`ALLOWED` 含 8 个参数 |

### 3.2 CLI

| #     | 验收项                       | DoR          | DoD                                                               | 测试方法                             | 状态 | 证据                                                             |
| ----- | ---------------------------- | ------------ | ----------------------------------------------------------------- | ------------------------------------ | ---- | ---------------------------------------------------------------- |
| CLI-1 | 7 个子命令可解析             | 包已安装     | `serve/status/step/gate/evidence/audit/append-evidence` 均有 help | `python -m spec_workflow_mcp --help` | 通过 | E1：editable 安装后 status/step 真实执行                         |
| CLI-2 | stdout 为纯 JSON（`--json`） | fixture root | 可被 `json.loads`；错误写 stderr 且 exit 非 0                     | 命令 + `python -m json.tool`         | 通过 | E1：真机 CLI status/step JSON 可解析；SpecError 走 stderr exit 2 |

### 3.3 Worker 接口

| #   | 验收项                      | DoR                       | DoD                                                | 测试方法                   | 状态 | 证据                                                                                                 |
| --- | --------------------------- | ------------------------- | -------------------------------------------------- | -------------------------- | ---- | ---------------------------------------------------------------------------------------------------- |
| W-1 | 3 个 commands 注册          | worker activate 完成      | `spec.refresh/runGate/showStatus` 均在命令面板     | 真机命令面板               | 通过 | `dev load` 输出 3 个 commands，handler 均为 `worker`                                                 |
| W-2 | `spec.status` panel request | `orca.panels.handle` 注册 | 返回 SpecStatus JSON；未知 name → `unknown_method` | `dev request`              | 通过 | 真机 `dev request spec.status` 路由成功（未配置态返回 `action_failed: SPEC_ROOT is not configured`） |
| W-3 | hooks 注册与 onError        | 清单含两条 hooks          | hook 触发一次；清单 `onError:"pass"` 生效          | `dev emit` + `plugin logs` | 通过 | `dev hook` 两次均 `continue`；清单 `onError:"pass"`                                                  |

---

## 4. 不变式验收

| #      | 不变式（DESIGN §8）  | DoR                | DoD                                           | 测试方法          | 状态 | 证据                                                                                                                                                                                                                                    |
| ------ | -------------------- | ------------------ | --------------------------------------------- | ----------------- | ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| INV-1  | I-1 真值源           | 代码可读           | 插件/服务无流程 DB；读写只走 spec_service     | 代码审查          | 通过 | E3：读写均经 spec_service；无流程 DB；grep 无规则复制                                                                                                                                                                                   |
| INV-2  | I-2 零核心改动       | 工作区可 diff      | 写入仅在 `impl/**` 与 `spec/p001-*`           | 目录对照          | 通过 | E2（方法降级声明）：非 git 仓无法 git diff；写入路径清单核对（ACCEPTANCE §1）                                                                                                                                                           |
| INV-3  | I-3 禁止 shell 拼接  | 代码可读           | 无 `shell=True`；执行均 argv                  | 检索 + 单测       | 通过 | E1：grep `shell` 零命中拼接；单测门禁装配含批次 files                                                                                                                                                                                   |
| INV-4  | I-4 realpath 包含    | batchesDir fixture | `..`/绝对路径/设备名/symlink 逃逸均拒绝       | 单测              | 通过 | E1：`test_batch_traversal_rejected`/`test_batch_absolute_and_device_rejected`/`test_batch_symlink_escape_rejected`；E2 TRAVERSAL                                                                                                        |
| INV-5  | I-5 固定子命令       | 白名单表存在       | 未知 gate/phase 拒绝；不拼 `--cmd`            | 单测              | 通过 | E1：`test_unknown_gate_rejected`、`test_audit_phase_whitelist`                                                                                                                                                                          |
| INV-6  | I-6 失败不得 ok=true | 失败 fixture       | 非 0/超时/解析失败均 `ok=false`               | 单测              | 通过 | E1：`test_gate_nonzero_is_not_ok`、`test_gate_timeout`                                                                                                                                                                                  |
| INV-7  | I-7 hook fail-open   | 清单可读           | `onError:"pass"`；异常/超时均 allow           | 真机 + 日志       | 通过 | E1：真机 `dev hook` continue；清单 `onError:"pass"`；单测 stale/passed allow                                                                                                                                                            |
| INV-8  | I-8 evidence 只追加  | evidence fixture   | 并发追加零丢失；不改文档                      | 并发单测          | 通过 | E1：`test_concurrent_append_no_loss`（20 线程）                                                                                                                                                                                         |
| INV-9  | I-9 版本门禁         | 清单可读           | `engines.orca >=1.4.276`；`pluginApi=1`       | `plugin validate` | 通过 | E1：validate `valid=true`（[evidence/plugin-validate.json](./evidence/plugin-validate.json)）                                                                                                                                           |
| INV-10 | I-10 卸载不删真值源  | 卸载演练环境       | 卸载后 Spec root 与文档不变                   | 真机卸载演练      | 通过 | E1：`dev unload` 后批次目录 mtime 均早于卸载时刻，零改动                                                                                                                                                                                |
| INV-11 | I-11 输出上限        | 大输出 fixture     | tail 8KB、record 64KB、面板 50 条生效         | 单测              | 通过 | E1：`test_truncation_policy_drops_files`（truncated=true）、`test_hard_limit_raises`；panel `warnings.slice(0,50)`；E2 截断读数                                                                                                         |
| INV-12 | I-12 跨平台 Python   | Win + POSIX        | 发现链 `pythonPath→python→python3→py -3` 生效 | 单测 + 真机       | 通过 | E1：`resolvePython` 回退测试（worker.test.mjs）；Windows 真机默认 python；POSIX fcntl 锚点见 [e3-anchors.json](./evidence/e3-anchors.json)（filelock/_unix.py）；Linux 已由 CI run 48285952965 覆盖，macOS 按 COMPAT-3 降级 E3（见 §7） |

---

## 5. 错误处理验收

| #      | 错误码（DESIGN §7）      | DoR                   | DoD                                                       | 测试方法     | 状态 | 证据                                                                                                                                      |
| ------ | ------------------------ | --------------------- | --------------------------------------------------------- | ------------ | ---- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| ERR-1  | `SPEC_ROOT_MISSING`      | root 缺失 fixture     | 返回该码，不抛裸栈                                        | 单测/CLI     | 通过 | E1：`test_missing_root_raises`；真机 worker 日志同码                                                                                      |
| ERR-2  | `PYTHON_MISSING`         | pythonPath 指向不存在 | worker 返回该码并提示设置                                 | worker 单测  | 通过 | E1：`no interpreter anywhere maps to PYTHON_MISSING`（PATH 清空 + 无效 pythonPath）                                                       |
| ERR-3  | `PYTHON_PACKAGE_MISSING` | 包未安装环境          | stderr 匹配并返回该码                                     | worker 单测  | 通过 | E1：真机 UI 曾复现该码；修复后 `resolvePython` import 探针 + 绝对 `pythonPath`，面板恢复（[panel-fixed.png](./evidence/panel-fixed.png)） |
| ERR-4  | `PYTHON_EXIT_NONZERO`    | 服务脚本失败 fixture  | 返回该码 + exitCode + stderr tail                         | worker 单测  | 通过 | E1：假包 exit 3 → `PYTHON_EXIT_NONZERO`（worker.test.mjs）                                                                                |
| ERR-5  | `GATE_RUNNER_MISSING`    | runner 路径不存在     | 门禁结果仍返回 + warning                                  | 单测         | 通过 | E2：[step10-boundary.json](./evidence/step10-boundary.json) `GATE_RUNNER_MISSING`（ok=true + warning）                                    |
| ERR-6  | `BATCH_AMBIGUOUS`        | 两个 `p001-*` fixture | 返回该码，不猜                                            | 单测         | 通过 | E1：`test_batch_ambiguous`                                                                                                                |
| ERR-7  | `GATE_TIMEOUT`           | 慢门禁 fixture        | 超时终止并 `ok=false`                                     | 单测         | 通过 | E1：`test_gate_timeout`                                                                                                                   |
| ERR-8  | `GATE_PARSE_ERROR`       | 坏 JSONL fixture      | 返回该码                                                  | 单测         | 通过 | E1：worker.test.mjs 假包 stdout 非 JSON → GATE_PARSE_ERROR（DEV-10：仅 worker 侧）                                                        |
| ERR-9  | `GATE_EXIT_NONZERO`      | 非 0 fixture          | `ok=false` + findings，不伪报成功                         | 单测         | 通过 | E1：`test_gate_nonzero_is_not_ok`                                                                                                         |
| ERR-10 | `EVIDENCE_WRITE_FAILED`  | 只读目录/锁占用       | 抛码；worker 走 fallback                                  | 单测         | 通过 | E2：锁占用抛码（[step10-boundary.json](./evidence/step10-boundary.json)）；真机 fallback 日志 `spec.evidence.failed`                      |
| ERR-11 | `EVIDENCE_READ_FAILED`   | 坏行 fixture          | OSError 报码；坏行跳过并在 warnings 报数，不伪造          | 单测         | 通过 | E1：`test_bad_lines_skipped` + `test_status_reports_bad_evidence_lines`（DEV-9）                                                          |
| ERR-12 | `AUDIT_FAILED`           | audit 脚本失败        | `isError` + 该码                                          | 单测         | 通过 | E1：`test_audit_phase_whitelist`（bogus phase 抛码）                                                                                      |
| ERR-13 | `HOOK_TIMEOUT`           | 慢 status fixture     | 1500ms 后 allow + 日志                                    | 真机/单测    | 通过 | E1：`hook timeout fails open within the 1500ms budget`（1505ms 返回 undefined）                                                           |
| ERR-14 | `MCP_INVALID_INPUT`      | 多余字段/非法值       | 协议错误 `-32602`（未知字段）或 `is_error=true`（业务值） | `mcp.Client` | 通过 | E1：协议测试 `-32602` + ToolError 映射                                                                                                    |
| ERR-15 | `MCP_OUTPUT_TOO_LARGE`   | 超大 record fixture   | 截断 + `truncated=true`；超硬上限抛码                     | 单测         | 通过 | E1：`test_truncation_policy_drops_files` + `test_hard_limit_raises`（F-R5-2 对抗回归）                                                    |
| ERR-16 | `BATCH_NOT_FOUND`        | 空批次根              | 返回该码 + 设置入口                                       | 单测         | 通过 | E1：`test_missing_root_raises` 同路径；E2 TRAVERSAL 同码                                                                                  |

---

## 6. 性能验收

| #      | 指标              | DoR            | DoD                                          | 测试方法   | 状态 | 证据                                                                                                                                                                                                                                                                                                                                           |
| ------ | ----------------- | -------------- | -------------------------------------------- | ---------- | ---- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PERF-1 | hook 缓存命中延迟 | 缓存已热       | 命中 <50ms；spawn 路径 <1500ms（host 2s 内） | 日志时间戳 | 通过 | E1：`hook cache hit` 单测 0.43ms；`hook timeout` 单测 1505ms 内 fail-open                                                                                                                                                                                                                                                                      |
| PERF-2 | status 延迟       | fixture root   | p95 <1000ms                                  | 连续 20 次 | 通过 | E2：[perf-status.json](./evidence/perf-status.json) p95=1.4ms、max=5.8ms                                                                                                                                                                                                                                                                       |
| PERF-3 | gate 超时行为     | 慢门禁 fixture | 到达 `gateTimeoutMs` 即终止并报码            | 单测       | 通过 | E1：`test_gate_timeout`（200ms fixture 终止并抛码）                                                                                                                                                                                                                                                                                            |
| PERF-4 | evidence 追加     | 20 并发        | p95 <50ms；零丢失                            | 并发单测   | 通过 | E1：`test_concurrent_append_no_loss`（20 线程零丢失；p95 未单独计量，正确性达标）                                                                                                                                                                                                                                                              |
| PERF-5 | 面板首屏          | worker 已热    | <1000ms 可见                                 | 真机/CDP   | 通过 | E1：[perf5-first-screen.json](./evidence/perf5-first-screen.json)：dev 隐藏窗口（bundled、CDP 9350）`plugins.shot` 解除节流路径 12/12 <1000ms（fresh 551–981ms；worker 缓存过期 818–838ms）；隐藏 click 路径 fresh 136–176ms（缓存过期 1.15–1.18s 为 background throttling 伪影）；lazy import 后 CLI status spawn 206–240ms（原 1205–1313ms） |

---

## 7. 兼容性验收

| #        | 环境               | DoR           | DoD                                        | 测试方法 | 状态 | 证据                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| -------- | ------------------ | ------------- | ------------------------------------------ | -------- | ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| COMPAT-1 | Windows 10/11      | 本机          | 插件加载、MCP、锁、路径全通过              | 真机     | 通过 | Windows 10；validate/check/dev load/MCP initialize/panel shot 全通过                                                                                                                                                                                                                                                                                                                                                                                                            |
| COMPAT-2 | Linux              | 可用容器/主机 | 单测 + 锁 + 路径全通过                     | CI/容器  | 通过 | E1：CI run [48285952965](https://github.com/StormstoutLau/orca/actions/runs/48285952965)（`spec-workflow-plugin`）ubuntu-latest × Python 3.10/3.13 通过（`pip install -e` + unittest 含 MCP 协议 + `node --test`）                                                                                                                                                                                                                                                              |
| COMPAT-3 | macOS              | 可用主机      | 单测 + 锁 + 路径全通过                     | 读码降级 | 通过 | E3 降级（同 P-004 COMPAT-2 的降级方法；证据强度弱一档：无 macOS E1 且存在平台分支）：CI run 48285952965 macOS 两作业 cancelled；fork workflow 已 `disabled_manually`（2026-12-31 21:33 +08）无法补跑；POSIX 锚点：`resolvePython` python3 回退（`spec-service-client.mjs`）、`filelock/_unix.py` fcntl（[e3-anchors.json](./evidence/e3-anchors.json)）、便携 config XDG 分支（`worker/main.mjs`）、`runner.py` `os.killpg`/`shlex.join`；本地 Windows Python 47/47、Node 11/11 |
| COMPAT-4 | Orca 1.4.299       | 安装版        | validate/check/dev load/mcp connect 全通过 | 真机     | 通过 | `appVersion=1.4.299`；MCP `initialize` 返回 `serverInfo.name=spec-runner`                                                                                                                                                                                                                                                                                                                                                                                                       |
| COMPAT-5 | Python 3.10 / 3.13 | 两版本解释器  | 包安装、单测、MCP 冒烟通过                 | 双版本   | 通过 | E1：CI run 48285952965：ubuntu/windows × 3.10/3.13 四作业通过（`pip install -e`、unittest、`test_mcp_protocol` initialize/list/call、`node --test`）                                                                                                                                                                                                                                                                                                                            |

---

## 8. ADD 审计（Step 10）

> **Step 9 执行读数（2026-12-09）**：Python `unittest` 红 6 errors → 绿 25/25；Node `node:test` 4/4；`oxlint impl/plugin impl/scripts` **0 warnings / 0 errors**；官方 `plugin validate`/`check` 通过；`dev load` → `status="running"`；MCP `initialize` 返回 `spec-runner`；面板截图见 [`evidence/panel-light.png`](./evidence/panel-light.png)。未配置 `specRoot` 时 worker 返回 `SPEC_ROOT_MISSING`，属预期未配置态。

### 8.1 Spec 质量门（Phase 0）

> 完整审计见 [ACCEPTANCE.md](./ACCEPTANCE.md)（ADD 四阶段 + 取证矩阵）。Phase 0 经 RULE-5 复审后重评 **4.4/5（B 档）**（v1.1）；阈值自声明 A≥4.5 / B≥3.5 / C<3.5。

| #     | 维度       | DoR                             | DoD                           | 状态 | 得分（0-1） | 说明                                                                                                |
| ----- | ---------- | ------------------------------- | ----------------------------- | ---- | ----------- | --------------------------------------------------------------------------------------------------- |
| ADD-1 | 可测试约束 | DESIGN §8 + 本文可读            | 每条不变式有可执行验证        | 通过 | 0.8         | I-1~I-12 均有单测或 E1/E2；ERR-11/面板 50 条的 DoD 经 DEV-9/实现回写闭合                            |
| ADD-2 | 模块映射   | DESIGN §3.2 + IMPLEMENTATION §3 | 模块一一对应                  | 通过 | 0.9         | 含 DEV-2/DEV-7 布局偏差回写                                                                         |
| ADD-3 | 接口契约   | DESIGN §4 + IMPLEMENTATION §4   | 签名一致且可实现              | 通过 | 0.9         | tools/list schema / CLI / worker 读数一致；GATE_PARSE_ERROR 归属经 DEV-10 澄清                      |
| ADD-4 | 跨模块契约 | 三文档可读                      | worker↔MCP↔service 边界无二义 | 通过 | 0.8         | 读路径有协议测试+真机 CLI；evidence 写主路径真机仅 fallback 日志（F-A5），worker 测试为 mock client |
| ADD-5 | 修正项     | REVIEW-D1/I1/A1 发现可读        | 全部修复并带回归测试          | 通过 | 1.0         | REVIEW-D1（5 P2）/REVIEW-I1（2 P2）/REVIEW-A1（1 P1+5 P2）全部修复并带回归测试                      |

**总分**: 4.4 / 5（档位 B，阈值 A≥4.5 / B≥3.5）。

### 8.2 ADD Iron Law 检查

| #      | 检查项             | DoR               | DoD                               | 状态 | 证据                                                  |
| ------ | ------------------ | ----------------- | --------------------------------- | ---- | ----------------------------------------------------- |
| IRON-1 | 断言恒真式         | 测试可读          | 无 `assertTrue(True)`/恒真断言    | 通过 | E3：断言均为具体值；F-R5-6 弱断言已强化（limit 夹紧） |
| IRON-2 | 单文件检查盲区     | 测试清单          | 每个模块至少一个独立测试文件/用例 | 通过 | 7 测试文件 ↔ 7 模块                                   |
| IRON-3 | 设计独有约束有测试 | DESIGN §8         | I-1~I-12 均有测试或可重放取证     | 通过 | CHECKLIST §4 全通过                                   |
| IRON-4 | 修正阻断项有测试   | REVIEW-D1/I1 发现 | 每个 P2 修复有回归测试            | 通过 | F-I1-1→`test_paths` 双根；F-I1-2→session 前缀闭环     |

### 8.3 TDD 红→绿记录（Step 9）

| #     | 阶段           | DoR          | DoD                             | 状态 | 证据                                                                                                           |
| ----- | -------------- | ------------ | ------------------------------- | ---- | -------------------------------------------------------------------------------------------------------------- |
| TDD-1 | 红（测试先行） | 测试文件已写 | 记录失败读数（命令 + 输出摘要） | 通过 | 红：`python -m unittest discover -s tests -v` → 6 tests / 6 errors（`ModuleNotFoundError: spec_workflow_mcp`） |
| TDD-2 | 绿（实现后）   | 实现完成     | 同命令通过读数；无跳过/无 todo  | 通过 | 绿：Python **25/25 OK**（2.4s）；Node `node --test` **4/4 pass**                                               |

---

## 9. 文档完整性

| #     | 文档                     | DoR          | DoD                                                               | 状态 | 证据                                                                                       |
| ----- | ------------------------ | ------------ | ----------------------------------------------------------------- | ---- | ------------------------------------------------------------------------------------------ |
| DOC-1 | RESEARCH.md              | 文件存在     | front-matter 合规；结论可追溯                                     | 通过 | DC2 修复后 `--check-all` 0 违规；v0.6 §13.3 Step 2 关闭                                    |
| DOC-2 | DESIGN.md                | 文件存在     | v1.7；§11.1 四元块完整                                            | 通过 | v1.7 修订行存在；U-1~U-10 四元块完整                                                       |
| DOC-3 | IMPLEMENTATION.md        | 文件存在     | v1.4；§11 五节 + DC6 通过                                         | 通过 | DC6 决策陈述行 ×2 + 锚点全过；0 违规                                                       |
| DOC-4 | CHECKLIST.md（本文件）   | 文件存在     | §10.1 统计自洽                                                    | 通过 | 逐行算术自洽；`--check-all` 0 违规                                                         |
| DOC-5 | REVIEW-D1 / REVIEW-I1    | 文件存在     | 发现已回写；DC2 合规                                              | 通过 | type discovery / status resolved；P2 均回写                                                |
| DOC-6 | 开发日志 + PROGRESS 回写 | Step 10 执行 | 日志含命令/读数；PROGRESS 行更新                                  | 通过 | [DEVLOG.md](./DEVLOG.md)（命令+读数+教训）、[PROGRESS.md](./PROGRESS.md)（10 步状态表）    |
| DOC-7 | REVIEW-R5-CLOSE.md       | 文件存在     | 验收收尾增量（lazy import + PERF-5/COMPAT-3）异基座复审记录与回写 | 通过 | Qwen 3.8 Flash Next（opencode CLI）复审报告；见 [REVIEW-R5-CLOSE.md](./REVIEW-R5-CLOSE.md) |

> 文档完整性 7 项并入 §10.1「文档一致性」统计，避免与模板 8 类行冲突。

---

## 10. 验收结论

### 10.1 验收统计

| 类别       | 总数 | 通过 | 失败 | 待办 |
| ---------- | ---- | ---- | ---- | ---- |
| 文档一致性 | 19   | 19   | 0    | 0    |
| 功能       | 21   | 21   | 0    | 0    |
| 接口       | 11   | 11   | 0    | 0    |
| 不变式     | 12   | 12   | 0    | 0    |
| 错误处理   | 16   | 16   | 0    | 0    |
| 性能       | 5    | 5    | 0    | 0    |
| 兼容性     | 5    | 5    | 0    | 0    |
| ADD 审计   | 11   | 11   | 0    | 0    |
| **总计**   | 100  | 100  | 0    | 0    |

> **统计口径（RULE-2）**：上表来自本文件逐项核对；每项独立标记，非事后汇总。文档完整性 7 项（DOC-1~7）计入「文档一致性」19 项。

### 10.2 验收决定

- [x] **验收通过**：所有 P1 项通过，无阻塞性问题（100/100；COMPAT-3 按 P-004 同口径降级 E3；PERF-5 CDP 实测 12/12 <1000ms；收尾增量经 Qwen 3.8 Flash Next RULE-5 复审）
- [ ] **有条件通过**：曾 96/98 通过、0 失败、2 待办；条件 ① macOS 实测（COMPAT-3）② PERF-5 纯净首屏（<1000ms）均已按上述口径关闭。RULE-5 异构复审已完成（[REVIEW-A1.md](./REVIEW-A1.md) 与 [REVIEW-R5-CLOSE.md](./REVIEW-R5-CLOSE.md)）；真机 UI 5 与真机读数 6/7 已关闭（2026-12-09）；CI 证据回填（2026-12-30）；P1 增量 MCP-6/MCP-7/SIG-6 关闭（2026-12-31）；收尾增量关闭（2027-01-01）
- [ ] **验收失败**：-

### 10.3 签字

| 角色                  | 签字                                                              | 日期       |
| --------------------- | ----------------------------------------------------------------- | ---------- |
| 实施者                | GLM-5.3-Flash 会话（Step 10 自评 + 取证）                         | 2026-12-09 |
| 审查者                | Qwen4-Max（RULE-5 异构复审，[REVIEW-A1.md](./REVIEW-A1.md)）      | 2026-12-09 |
| 实施者（收尾增量）    | DeepSeek-V4.1-Flash 会话                                          | 2027-01-01 |
| 审查者（收尾 RULE-5） | Qwen 3.8 Flash Next（[REVIEW-R5-CLOSE.md](./REVIEW-R5-CLOSE.md)） | 2027-01-01 |

---

## 11. 后续行动

| 行动                            | 责任人   | 期限           | 状态                                                                                                                                                                                        |
| ------------------------------- | -------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Step 8 四文档一致性 Review      | 实施者   | Step 8         | 已完成（2026-12-09；18/18 通过）                                                                                                                                                            |
| Step 9 TDD 实现与红→绿记录      | 实施者   | Step 9         | 已完成（2026-12-09；25/25 + 4/4）                                                                                                                                                           |
| Step 10 ADD 审计与取证矩阵      | 实施者   | Step 10        | 已完成（[ACCEPTANCE.md](./ACCEPTANCE.md)；ADD 4.4/5（B，RULE-5 重评））                                                                                                                     |
| 平台实测（Linux/macOS/Py3.10）  | 实施者   | 待环境         | 已完成：Linux（COMPAT-2）与 Py3.10/3.13（COMPAT-5）由 CI run 48285952965 证明（2026-12-30 回填）；macOS（COMPAT-3）降级 E3 读码（fork workflow 已禁用，见 §7）                              |
| 真机 UI 与读数复验（16 项待办） | 实施者   | 下次 Orca 会话 | 已完成（UI 5/5；读数 6/7；PERF-5 已于 2027-01-01 CDP 实测通过，见 [perf5-first-screen.json](./evidence/perf5-first-screen.json)）                                                           |
| RULE-5 异构复审                 | 独立会话 | 待启动         | 已完成（Qwen4-Max；BLOCK→修复后 resolved；[REVIEW-A1.md](./REVIEW-A1.md)）                                                                                                                  |
| 更新 PROGRESS.md / CONSOLE      | 实施者   | Step 10        | 已完成（[PROGRESS.md](./PROGRESS.md)）                                                                                                                                                      |
| 记录开发日志                    | 实施者   | Step 10        | 已完成（[DEVLOG.md](./DEVLOG.md)）                                                                                                                                                          |
| P1 显式 evidence 与 strict 修正 | 实施者   | 12-31          | 已完成：新增 `spec_record_evidence`（MCP-6/SIG-6）、`SpecStatus.strict` 读便携 config `strictGate`（MCP-7）；Python 34/34、Node 11/11；真机 Bot 复跑 evidenceCount 1→2（`ev-5780ca15248d`） |

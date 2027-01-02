---
id: p009-station-attribution-RESEARCH
type: design
version: 1.0
status: verified
date: 2027-01-02
depends: 'SPEC-PROCESS v1.8.2, p006-unresolved-research-RESEARCH v1.0, p005-evidence-mapper-RESEARCH v1.0'
upstream: null
---

# P-009 调研：RPC station 归属增强（`stationSource`/`host`/`instance`/`traceId`）

> **Feature**: P-005 `cluster.task` 映射补 `stationSource`/`host`/`instance`/`traceId` 与 `--station` 语义
> **创建日期**: 2027-01-02
> **状态**: verified（Step 1-2 调研与 Review；RULE-5 复审见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)）
> **Spec 步骤**: Step 1-2
> **批次判档**: T1 完整管线（改 `rpc_evidence.py` 映射字段、schema、service 导入汇总与 CLI `--station` 语义；触及证据记录契约）
> **规范权威**: `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2 + `D:\orca-main\AGENTS.md` + [`ENGINEERING_STANDARDS.md`](../../ENGINEERING_STANDARDS.md)

---

## 0. 批前定义

| 项       | 内容                                                                                                                                                                                                                                                                                                            |
| -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 批次对象 | 插件项目 `examples/plugins/spec-workflow/impl/mcp`（Spec Workflow MCP 服务）与 P-006 §6.2 建议第 3 项 `p009-station-attribution`（P-005 U-2 更新）                                                                                                                                                              |
| 核心目标 | 在 `kind: cluster.task` 记录补 `stationSource`（四档来源）与 `host`/`instance`/`traceId`（缺失诚实 `unknown`）；修正 `egress_pick` 取实际派发站 `chosen`（回退 `route_station`）；明确 `--station` 仅显式兜底且重复导入不改写既有归属                                                                           |
| 非目标   | 不改 `D:\RPC`（含 `agent-cli.ps1`）；不改 Orca 核心 `src/`；不实现 B/C 站真实派发或三站切换（P-006 U-2 真站覆盖仍 E5）；不做分波调度（P-008）；不改 OCR 映射（P-007）                                                                                                                                           |
| 真值源   | 仓内 `impl/mcp/spec_workflow_mcp/{rpc_evidence,spec_service,tools,__main__}.py`、`impl/schemas/evidence-record.schema.json`、`tests/test_rpc_evidence.py`；`D:\RPC\ops\station-bin\agent-cli.ps1`（工作树 HEAD `e77ae7d6`，读取 2027-01-02，未修改）；`D:\orca-main\agent-out\*` 7 个真实样本；P-005/P-006 文档 |

---

## 1. 调研目标

**核心问题**：

1. RPC `.agent-run.json` 中与 station 归属相关的真实字段与写出点是什么（`loaded_snapshot`、`egress_pick`、`exec_host`/`arbiter_host`、`session_id`、有无 `trace_id`/`instance_id`），P-006 §4.2.2 的四元归属如何逐项落地？
2. P-005 现有 `rpc_evidence.py` 的四档 station 优先级与记录字段有哪些语义缺口（尤其 `egress_pick.route_station` 与 `chosen` 的区别、`--station` 兜底与去重交互）？
3. 无真实 B/C 站派发样本（E5）时如何诚实取证、用哪些合成 fixture 覆盖分支，哪些限制必须登记而不能伪装？

---

## 2. 调研方法

### 2.1 使用的工具与来源

| 工具/通道                  | 用途                                                        | 查询/路径                                                                                                                                                                                                                                                           |
| -------------------------- | ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Read / Grep（T1 仓内文件） | 读取 P-005 映射实现、证据链路、schema 与测试基线            | `impl/mcp/spec_workflow_mcp/{rpc_evidence,spec_service,tools,__main__,evidence}.py`、`impl/schemas/evidence-record.schema.json`、`impl/mcp/tests/test_rpc_evidence.py`、`spec/p005-evidence-mapper/*`、`spec/p006-unresolved-research/RESEARCH.md` §4.2.2/§6.1/§6.2 |
| Read（T1 本机 RPC 源码）   | 核对 `.agent-run.json` 两处写出点与字段语义                 | `D:\RPC\ops\station-bin\agent-cli.ps1` L166-L212、L190、L2710-L2714、L3483、L3692-L3695、L3758-L3875、L4630-L4639、L5087-L5153、L5472-L5496                                                                                                                         |
| RunCommand（E1，读样本）   | 统计 7 个真实样本的归属字段                                 | PowerShell 读取 `D:\orca-main\agent-out\*/.agent-run.json`（字段：`loaded_snapshot.station`、`egress_pick`、`exec_host`、`arbiter_host`、`session_id`）                                                                                                             |
| RunCommand（E1）           | 测试基线与 TDD 红/绿读数                                    | `python -m unittest discover -s tests`（基线 74/74）；`node --test ...worker.test.mjs`（11/11）                                                                                                                                                                     |
| 合成 fixture（E1，非真实） | 覆盖 `egress_pick`/`explicit`/`instance_id`/`trace_id` 分支 | `.build/p009-station-fixtures/{agent-out-synth,agent-out-explicit}/`（按 `New-EgressPick` 与运行记录结构构造，经本地 `.git/info/exclude` 排除；**合成，非真实 B/C 站样本**）                                                                                        |

> 降级链：本机无 B/C 站真实派发的 `.agent-run.json`（7/7 样本为 A 站本地引擎 run）→ 不伪造真实样本，改以 `agent-cli.ps1` 源码形状构造**合成 fixture** 并显式标注「合成，非真实 B/C 站派发」；外部标准锚点沿用 P-006 §4.2.2（OTel semconv 1.46.0 / W3C Trace Context / SLSA / K8s Downward API + RouteLLM/FrugalGPT/Orca/HEFT，P-006 已 T1 核验并经 RULE-5 PASS），本批不重复抓取外部页。

### 2.2 调研范围

- **时间范围**：工作树 `a6dbdb16`（U-4 工具化提交后）；RPC 源码读取日 2027-01-02（`D:\RPC` HEAD `e77ae7d6`，含他人未提交改动，只读）。
- **领域**：RPC 运行记录字段语义、Spec evidence `cluster.task` 记录契约、MCP 工具/CLI 导入与幂等。
- **排除**：修改 RPC 侧写出点、真实 B/C 站派发、三站切换、OCR/调度/成本治理。

---

## 3. 调研发现

### 3.1 P-005 现状与证据链路（T1 源码）

| 事实                                                                                                                                                                    | 来源（T1）                                                                      |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| `_station` 四档优先级：`loaded_snapshot.station → egress_pick.route_station → 显式 station → unknown`，值截 32；`--station` 仅兜底                                      | [`rpc_evidence.py`](../../impl/mcp/spec_workflow_mcp/rpc_evidence.py)           |
| `map_run` 产出字段：`batch/step/kind/tool/status/summary/files/runId/station/model/digest`；**无 `stationSource`/`host`/`instance`/`traceId`**                          | 同上                                                                            |
| `import_rpc_evidence` 按 `runId` 复用 `evidence.append_unique`；汇总 `records[]` 为 `{runId,id,status,station,duplicate}`（取本次映射 `record`，非落盘记录）            | [`spec_service.py`](../../impl/mcp/spec_workflow_mcp/spec_service.py)           |
| schema `additionalProperties: false`；P-005 已列 `runId/station/model/digest`，P-007 已列 `traceId/sessionId/provider` 等；**无 `stationSource`/`host`/`instance`**     | [`evidence-record.schema.json`](../../impl/schemas/evidence-record.schema.json) |
| 既有测试：`test_rpc_evidence.py` 7 测试（映射/station 优先级/状态/坏输入/发现/服务层去重）；全量基线 Python 74/74、Node 11/11                                           | 本批开工实跑（E1）                                                              |
| P-006 §4.2.2 已给出四元归属建议与外部锚点；U-2 判据：B/C 站样本带可提取 station ≥1 例，**或**记录 `stationSource` + `host`/`instance` + `traceId`，缺失仍诚实 `unknown` | [P-006 RESEARCH](../p006-unresolved-research/RESEARCH.md) §4.2.2/§6.1/§6.2      |

### 3.2 RPC 写出点与字段语义锚点（`D:\RPC\ops\station-bin\agent-cli.ps1`）

| 事实                                                                                                                                                                                                                                                                                                                                                                         | 锚点（行）                                                                                        |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| `.agent-run.json` **两处**写出点：主路（opencode）与 claude 备路；`exec_host`/`arbiter_host` 两处都写                                                                                                                                                                                                                                                                        | L190；主路 L3758-L3875；备路 L5087-L5153                                                          |
| 主路 `$run` 有序表含 `proj/task_id/cli/model/session_id/status/content_digest/accept/collect/...`；`loaded_snapshot` 非空才落（`Get-LoadedSnapshot -Station $station`）                                                                                                                                                                                                      | L2710-L2714、L3758-L3797                                                                          |
| `Resolve-D7Hosts`：`Get-TargetHost` A=`scott-lau-NEX.local`、C=`192.168.10.37`；站给了但取不到 ⇒ `exec_host=''`（不回落裁决机）；无站 ⇒ `exec_host=arbiter_host` 且 `station=''`                                                                                                                                                                                             | L166-L212（L167-L168、L194-L209、L205）                                                           |
| 主路写盘前注入 `exec_host`/`arbiter_host`、`egress_pick`、`d7_guard`；随后 `ConvertTo-Json ... Set-Content .agent-run.json`（BOM UTF-8）                                                                                                                                                                                                                                     | L3842-L3843、L3862、L3875                                                                         |
| 备路 `session_id` 恒 `''`（不采集 opencode 会话库）；`exec_host`/`arbiter_host`、`egress_pick` 同样注入并写盘                                                                                                                                                                                                                                                                | L5089、L5128-L5129、L4637-L4639、L5145、L5153                                                     |
| `session_id` 来自站上 opencode 会话库（`SESSION_ID`），取不到记 `''`（不猜数）                                                                                                                                                                                                                                                                                               | L3483、L3692-L3695、L3767                                                                         |
| `egress_pick` 形状（`New-EgressPick`）：`alias/basis/candidates/chosen/route_station`；调用点 `-RouteStation $reqSt -Chosen $station`：**`route_station` 是请求站（`$reqSt`），`chosen` 是实际派发站**（候选轮转 `$cand[0]` 或降级到 B 后）；P-005 曾记该函数在 L5468-L5492，当前 `D:\RPC` 工作树（含他人未提交改动）实为 L5472-L5496，行号随 RPC 工作树漂移，以本批读取为准 | L5472-L5496；L2545-L2604（L2554-L2555、L2574-L2598、L2601-L2602、L2599 注释「计数记实际派发站」） |
| `agent-cli.ps1` 无 `trace_id`/`traceId`/`instance_id`/`instanceId` 写入（grep 0 命中）→ RPC 当前不产出 trace 与显式 instance 标识                                                                                                                                                                                                                                            | 本批 grep（E1）                                                                                   |

### 3.3 7 个真实样本字段统计（`D:\orca-main\agent-out\*`）

| 字段                       | 统计（7 样本）                                                                      |
| -------------------------- | ----------------------------------------------------------------------------------- |
| `loaded_snapshot.station`  | `A` × 3（`202701011339241152`/`202701011410287554`/`202701011412340298`）；缺失 × 4 |
| `egress_pick`              | 0/7 出现（本批样本未触发默认出网档选站）                                            |
| `exec_host`                | `scott-lau-NEX.local` × 7（全部在 A 站执行）                                        |
| `arbiter_host`             | `DESKTOP-BR5R8EV` × 7                                                               |
| `session_id`               | `""` × 7（站上会话库未取到）                                                        |
| `trace_id` / `instance_id` | 0/7 出现                                                                            |

### 3.4 缺口对照（P-006 §4.2.2/U-2 → P-005 现状 → P-009 决策）

| P-006 建议/判据                                                                                              | 现状（P-005 后）                                              | 本批决策/缺口                                                                                                                                    |
| ------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| 区分逻辑 station 与具体实例/host；同时记录 station 与 host/instance，缺失记 `unknown`                        | 只有 `station`（缺失 `unknown`）；无 host/instance            | 增 `host` ← `exec_host`、`instance` ← `instance_id`→`session_id`→`unknown`；`stationSource` 记四档来源                                           |
| 记录路由决策与来源（RouteLLM/FrugalGPT 锚点：选了哪站/为什么）                                               | 只存最终 `station` 字符串，无法区分来自快照/出网选站/显式兜底 | 增 `stationSource ∈ {loaded_snapshot, egress_pick, explicit, unknown}`                                                                           |
| 不从 `exec_host` 猜站（`exec_host` 是执行机，station 是路由站）                                              | 未猜站                                                        | 保持：`exec_host` 只作 `host`，不参与 station 推导；也不从 `arbiter_host` 回退 `host`（裁决机≠执行机）                                           |
| `egress_pick` 记录实际派发站                                                                                 | 取 `egress_pick.route_station`（请求站，非实际站）            | 改为 `chosen` 优先、`route_station` 回退（向后兼容旧形状）；修掉「候选轮转/降级到 B 时误记请求站」的风险                                         |
| 记录 trace 以便跨跳归因（W3C Trace Context）                                                                 | 无 `traceId`                                                  | 读顶层 `trace_id`，缺失 `unknown`（RPC 当前不写；注入属 RPC 侧后续，P-009 不越界改 `D:\RPC`）                                                    |
| `--station` 仅作显式兜底                                                                                     | 有兜底但记录不体现来源；重复导入汇总用本次映射值              | 兜底命中记 `stationSource=explicit`；重复导入返回落盘记录（不因本次 `--station` 改写既有归属），汇总 `records[]` 增 `stationSource` 且取落盘记录 |
| U-2 判据：B/C 站真实样本 ≥1 例 **或** 记录 `stationSource` + `host`/`instance` + `traceId`；缺失仍 `unknown` | 未满足（无四字段）                                            | 满足第二分支（四字段落记录，缺失诚实 `unknown`）；真实 B/C 站覆盖仍 E5（本批无 B/C 派发）                                                        |

---

## 4. 综合分析

### 4.1 关键发现总结

1. **P-005 的 `egress_pick` 取错了键**：`route_station` 是请求站（`$reqSt`），`chosen` 才是实际派发站（候选轮转或降级到 B 后）；继续读 `route_station` 会在多站轮转/降级时把任务记到没跑的站 [置信度 ★★★★★，E1 `agent-cli.ps1` L2554-L2602/L5472-L5496]。
2. **`host` 有真实来源**：7/7 真实样本 `exec_host=scott-lau-NEX.local`；`Resolve-D7Hosts` 在站给了但主机不可达时写 `exec_host=''`（不回落裁决机），故 `host` 缺失必须记 `unknown` 而不能拿 `arbiter_host` 顶替 [置信度 ★★★★★，E1 源码 + 样本]。
3. **`instance`/`traceId` 当前只能诚实 `unknown`**：`agent-cli.ps1` 无 `trace_id`/`instance_id` 写入，7/7 样本 `session_id=''`；`instance` 以 `instance_id`（未来 RPC 注入位）→ `session_id`（站上 opencode 会话实例）→ `unknown` 取值，`traceId` 以 `trace_id` → `unknown` 取值 [置信度 ★★★★★，E1 源码 grep + 样本统计]。
4. **`stationSource` 使四档优先级可审计**：`loaded_snapshot`/`egress_pick`/`explicit`/`unknown` 与 P-005 四档一一对应；`--station` 命中时记 `explicit`，缺失记 `unknown`，不猜站 [置信度 ★★★★★，E1 源码]。
5. **重复导入不得改写既有归属**：`append_unique` 按 `runId` 判重返回既有记录；P-005 的导入汇总却用本次映射值（若本次传不同 `--station` 会显示不同 station）。P-009 让汇总取落盘记录，保证「首次落盘即真值」 [置信度 ★★★★★，E1 源码 + 测试]。
6. **无真实 B/C 站样本（E5）**：7/7 样本是 A 站本地引擎 run；`egress_pick`/`explicit`/`instance_id`/`trace_id` 分支只能用按源码形状构造的合成 fixture 覆盖，并在验收中显式标注「合成，非真实 B/C 站派发」 [置信度 ★★★★★，E1 样本统计]。
7. **向后兼容**：新字段全部可选（schema `additionalProperties: false` 下新增属性），旧 P-005 记录无新字段仍可读；`summary` 文本格式不变；既有 7 条 P-005 证据不迁移 [置信度 ★★★★★，E1 读码]。
8. **外部标准锚点沿用 P-006**：OTel `service.instance.id`/`host.name`、W3C Trace Context、SLSA `builder.id`、K8s Downward API + RouteLLM/FrugalGPT/Orca/HEFT 已由 P-006 §4.2.2 T1 核验并经 RULE-5 PASS；本批只借字段语义，不引入 OTel/K8s/SLSA 栈 [置信度 ★★★★☆，E1 P-006]。

### 4.2 技术方案空间

| 方案                                                    | 说明                                                                                                                                                                                     | 评价                                                                                        |
| ------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| A. 扩展现有 `rpc_evidence.py` + schema/service/CLI 语义 | `_station` 返回 `(station, source)` 并修正 `chosen` 优先；`_attribution` 取 host/instance/trace；service 汇总取落盘记录并增 `stationSource`；schema 增 3 字段；`--station` help 明确兜底 | 复用既有四档优先级、去重与错误码；改动集中在既有模块与测试；向后兼容                        |
| B. 新建 `station_attribution.py` 独立模块               | 把归属逻辑拆新模块                                                                                                                                                                       | 与 `rpc_evidence.py` 强耦合（读同一 run 记录、同一 `map_run`）；多一层无收益的间接          |
| C. 仅改 `spec_record_evidence` 手工补字段               | 不改进映射器                                                                                                                                                                             | 导入路径仍丢归属；手工易错、无 `stationSource` 自动判定；不满足 P-006 §6.2 第 3 项          |
| D. 从 `exec_host`/`arbiter_host` 反推 station           | 用主机名猜站                                                                                                                                                                             | 违反 P-006 §4.2.2「不从 `exec_host` 猜站」；站与执行机语义不同，且 B/C 主机名会变，必误归属 |

### 4.3 研究空白与限制

- 无真实 B/C 站派发样本（E5）：7/7 真实样本 `exec_host=scott-lau-NEX.local`、无 `egress_pick`；`egress_pick.chosen`、`explicit`、`instance_id`、`trace_id` 分支以合成 fixture 验证（基于 `agent-cli.ps1` L2545-L2604/L5472-L5496 形状），不冒充真实三站样本。
- RPC 侧当前不写 `trace_id`/`instance_id`：真实样本 `traceId`/`instance` 恒 `unknown`；跨跳 trace 传播（W3C Trace Context）与实例标识注入（K8s Downward API 模式）属 RPC 侧后续工作，本批不改 `D:\RPC`。
- `loaded_snapshot` 仅 A 站本地引擎样本出现（3/7）；B/C 站派发是否写该段未实测（E5）。
- `session_id` 在 claude 备路恒 `''`（`agent-cli.ps1` L5089）；opencode 主路取不到会话库时也为 `''`，故 `instance` 回退 `session_id` 的真实样本覆盖为 0/7。

---

## 5. 幻觉抑制审查（Step 2 Review）

### 5.1 来源验证

| 引用/声明                                                                     | 验证方式                                                                            | 状态 |
| ----------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- | ---- |
| `_station` 四档优先级与 `MAX_STATION=32`、记录字段清单                        | 读 `rpc_evidence.py` 全文                                                           | ✅   |
| 7 样本 `loaded_snapshot.station`/`exec_host`/`arbiter_host`/`session_id` 统计 | PowerShell 遍历 `D:\orca-main\agent-out\*/.agent-run.json` 实读（E1）               | ✅   |
| `egress_pick.route_station` 是请求站、`chosen` 是实际站                       | 读 `agent-cli.ps1` L2545-L2604、L5472-L5496（L2554-L2555、L2601-L2602）             | ✅   |
| `exec_host` 在站不可达时为空串、不回落裁决机                                  | 读 `agent-cli.ps1` L166-L212（L194-L209）                                           | ✅   |
| `session_id` 来源与 claude 备路恒空                                           | 读 `agent-cli.ps1` L3483、L3692-L3695、L3767、L5089                                 | ✅   |
| RPC 无 `trace_id`/`instance_id` 写入                                          | grep `agent-cli.ps1` 0 命中（E1）                                                   | ✅   |
| 基线 Python 74/74、Node 11/11                                                 | 本批开工实跑（E1）                                                                  | ✅   |
| 外部标准与学术锚点                                                            | 引用 P-006 §4.2.2（已 T1 核验 + RULE-5 PASS）；本批未重复抓取，不新增未核验外部声明 | ✅   |

### 5.2 技术声明验证

| 声明                                                  | 验证状态                                                      |
| ----------------------------------------------------- | ------------------------------------------------------------- |
| `evidence._prepare` 透传任意附加字段（schema 需列名） | ✅ 读码 + P-005/P-007 证据行                                  |
| `append_unique` 重复返回既有 `record`                 | ✅ 读码 `evidence.py` L98-L124 + 既有测试 + 本批 service 测试 |
| 7 样本 `exec_host` 均为 `scott-lau-NEX.local`         | ✅ 实读（E1）                                                 |
| 记录 64KB 上限可容纳新增 4 字段                       | ✅ 新行 617–1191 bytes（远小于 64KB，证据读数见 ACCEPTANCE）  |

### 5.3 待修正项

- [x] 无阻塞项；E5（真实 B/C 站覆盖）与 RPC 未写 `trace_id`/`instance_id` 已在 §3.4/§4.3 显式登记。

---

## 6. 对设计的输入

### 6.1 可用技术方案

采用方案 A（§4.2）：扩展 `rpc_evidence.py`（`_station` 返回 `(station, source)` + `egress_pick.chosen` 优先；`_attribution` 取 host/instance/trace；`map_run` 增四字段），`spec_service.import_rpc_evidence` 汇总取落盘记录并增 `stationSource`，`__main__.py` 的 `--station` help 明确兜底语义，schema 增 `stationSource`/`host`/`instance`（`traceId` 已存在）。

### 6.2 关键约束

1. 仅 stdlib + 既有依赖；Python ≥3.10；`pathlib` + `utf-8-sig`；无平台分支。
2. 不修改 `D:\RPC` 与 Orca 核心 `src/`；变更限定 `examples/plugins/spec-workflow/**`。
3. 保持四档优先级不变：`loaded_snapshot → egress_pick(chosen→route_station) → explicit → unknown`；`stationSource` 与命中档位一一对应。
4. 诚实降级：`host`/`instance`/`traceId` 缺失、空白或非字符串一律 `unknown`；不从 `exec_host`/`arbiter_host` 推 station，不用 `arbiter_host` 顶替 `host`，不从 station 推 host。
5. `--station` 仅兜底：不覆盖 run 记录里的 station；重复导入不改写既有归属；空白/非字符串仍 `MCP_INVALID_INPUT`。
6. 兼容：新字段全部可选；`summary` 文本格式与既有 `append`/`append_unique` 行为不变；旧 P-005 证据无需迁移。
7. 测试节制：只改既有 `test_rpc_evidence.py`/`test_tools.py`（加断言 + 1 个映射方法），不新建测试文件。

### 6.3 风险

| 风险                                                | 缓解                                                                                                                                      |
| --------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| 把 `egress_pick.chosen` 与 `route_station` 语义弄反 | 以 `agent-cli.ps1` L2554-L2602/L5472-L5496 为锚点；单测覆盖 `chosen≠route_station` 取 `chosen`、仅 `route_station` 时回退；文档登记       |
| 旧形状 `egress_pick` 只有 `route_station` 时回归    | 保留 `chosen` → `route_station` 顺序回退；既有 `test_station_precedence` 的 `route_station=B` 用例保持通过                                |
| 用 `arbiter_host` 或 station 反推 host 造成误归属   | 明确 `host` 只取 `exec_host`；空/非字符串 → `unknown`；单测断言 `arbiter_host` 不被采用、`exec_host` 不参与 station                       |
| 重复导入传不同 `--station` 导致汇总与落盘不一致     | 汇总 `records[]` 取 `stored.record`；单测断言重复导入不因新 `--station` 改写既有归属                                                      |
| 合成 fixture 被误当真实 B/C 样本                    | fixture 放 `.build/p009-station-fixtures/`（本地 exclude）；RESEARCH/ACCEPTANCE/PROGRESS 三处显式标注「合成，非真实 B/C 站派发」；E5 保留 |
| 新字段导致旧记录/schema 不兼容                      | schema 新属性全部可选且 `additionalProperties: false` 保持；`read_report` 不校验字段；旧记录不迁移                                        |

### 6.4 未决项登记（四元块）

- **U-2 三站真实 station 覆盖（P-006 U-2 更新）**
  - **判据**：B/C 站派发的 `.agent-run.json` 带可提取 station（`loaded_snapshot` 或 `egress_pick`）≥1 例；或记录 `stationSource` + `host`/`instance` + `traceId`；缺失仍诚实 `unknown`
  - **触发条件**：三站异构切换完成或下一次 B/C 站派发
  - **当前倾向**：P-009 已实现第二分支（`stationSource` 四档 + `host` ← `exec_host` + `instance` ← `instance_id`→`session_id` + `traceId` ← `trace_id`，缺失诚实 `unknown`；`egress_pick.chosen` 优先）；7 个真实 A 站样本落 10 行证据（host 7/7 有值，instance/traceId 7/7 为 `unknown`）；`egress_pick`/`explicit`/`instance_id`/`trace_id` 分支由合成 fixture 验证；真实 B/C 站样本仍待派发（E5）；RPC 侧注入 `trace_id`/`instance_id` 属后续 RPC 批次
  - **证据等级**：E1（本地源码锚点 + 7 真实样本 + 合成 fixture + 单测）；真实 B/C 站覆盖 E5

---

## 7. 来源清单

- [`impl/mcp/spec_workflow_mcp/rpc_evidence.py`](../../impl/mcp/spec_workflow_mcp/rpc_evidence.py)
- [`impl/mcp/spec_workflow_mcp/spec_service.py`](../../impl/mcp/spec_workflow_mcp/spec_service.py)
- [`impl/mcp/spec_workflow_mcp/__main__.py`](../../impl/mcp/spec_workflow_mcp/__main__.py)
- [`impl/schemas/evidence-record.schema.json`](../../impl/schemas/evidence-record.schema.json)
- [`impl/mcp/tests/test_rpc_evidence.py`](../../impl/mcp/tests/test_rpc_evidence.py)
- [`spec/p006-unresolved-research/RESEARCH.md`](../p006-unresolved-research/RESEARCH.md) §4.2.2/§6.1/§6.2
- [`spec/p005-evidence-mapper/RESEARCH.md`](../p005-evidence-mapper/RESEARCH.md) §3.2/§6.4
- `D:\RPC\ops\station-bin\agent-cli.ps1` L166-L212、L190、L2710-L2714、L3483、L3692-L3695、L3758-L3875、L4630-L4639、L5087-L5153、L5472-L5496
- `D:\orca-main\agent-out\{202701011315420161,202701011328448975,202701011339241152,202701011410287554,202701011411413013,202701011412324675,202701011412340298}\.agent-run.json`

---

**Review 签字**: _________ 日期: _________

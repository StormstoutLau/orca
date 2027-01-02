---
id: p009-station-attribution-REVIEWS
type: discovery
version: 1.0
status: resolved
date: 2027-01-02
depends: 'p009-station-attribution-RESEARCH v1.0, p009-station-attribution-DESIGN v1.0, p009-station-attribution-IMPLEMENTATION v1.0'
upstream: null
---

# P-009 评审记录（Step 2 / 4 / 6 / 8 / 10）

> **审查者**: DeepSeek-V4.1-Flash 同一会话（单 Agent 自查，RULE-4 声明）
> **RULE-5 异质性**: 由 Qwen 3.8 Flash Next（opencode CLI · `local/qwen3.8-flash-next`，Qwen 家族）三轮独立复审并最终 **PASS（P1=P2=P3=0，无新发现）**：第一轮 PASS-WITH-FIXES（P1=0 / P2=0 / P3=2 + 1 条相邻观察，P3-1~P3-3 已回写）→ 第二轮 PASS-WITH-FIXES（P1=0 / P2=0 / P3=1，N-1 已澄清，支持翻转 DOC-7/ADD-2）→ 第三轮 PASS；见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)。
> **权限**: 只记录发现与处置；正文回写由实现者执行。
> **复盘说明**：本批按 TDD 先写测试与实现、再落四文档（同日完成），故 Step 2/4/6/8 的评审记录为文档完稿后按**当时可及对照物**补记，涉及实现的核对标注「实现后 Step 9 复核补记」；不改变发现与处置。

---

## Step 2 Review（RESEARCH.md v1.0，2027-01-02）

**方法**：完稿后独立复读全文 + 对照 P-006 RESEARCH §4.2.2/U-2、`agent-cli.ps1` 源码行号与 7 个真实样本回读 + 子集校验器初跑；实现后于 Step 9 复核映射规则与测试一致（补记）。

**机械读数**：子集校验器与 F 盘 `dc_validator` 读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1。

| 编号   | 级别 | 发现                                                                         | 处置                                                                                                                     |
| ------ | ---- | ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| F-R2-1 | P3   | P-005 读 `egress_pick.route_station`（请求站），与「实际派发站」归属目标不符 | RESEARCH §3.2/§3.4/§4.1 记录 `chosen` vs `route_station` 语义并给出 `agent-cli.ps1` 行号；DESIGN §6.2 固化 `chosen` 优先 |
| F-R2-2 | P3   | 无真实 B/C 站样本（E5），合成 fixture 易被误当真实样本                       | RESEARCH §2.1/§3.3/§4.3 三处显式标注「合成，非真实 B/C 站派发」；fixture 放 `.build/` 本地 exclude；E5 保留              |

**结论**：P1=0 / P2=0 / P3=2（均已在设计/实施处置）；**Step 2 通过（自查，RULE-4 已声明）**。

---

## Step 4 Review（DESIGN.md v1.0，2027-01-02）

**方法**：DESIGN 完稿后独立复读 + 对照 RESEARCH 发现、P-006 §4.2.2、ADR-0010 三问、既有链路接口与模块/不变式逐项核对；实现后于 Step 9 复核接口签名一致（补记）。

**机械读数**：子集校验器对 DESIGN.md 0 违规（E1）。

| 编号   | 级别 | 发现                                                               | 处置                                                                                                        |
| ------ | ---- | ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------- |
| F-D1-1 | P3   | 方案 D（从 `exec_host`/`arbiter_host` 反推 station）需显式否决理由 | DESIGN §5.4 已列否决理由（违反 P-006 §4.2.2 不猜站；主机名会变；裁决机≠执行站）                             |
| F-D1-2 | P3   | 重复导入传不同 `--station` 时汇总可能误报归属                      | DESIGN §6.3 固化「汇总取落盘记录」；IMPLEMENTATION §3.2 落地；`test_import_dedupes_and_reports_errors` 断言 |

**结论**：P1=0 / P2=0 / P3=2（均在实施期落实）；**Step 4 通过（自查，RULE-4 已声明；RULE-5 见文首）**。

---

## Step 6 Review（IMPLEMENTATION.md v1.0，2027-01-02）

**方法**：IMPLEMENTATION 完稿后独立复读 + 对照 DESIGN §4 签名与代码逐项核对 + 测试读数复核。

**机械读数**：子集校验器对 IMPLEMENTATION.md 0 违规（E1）。

| 编号   | 级别 | 发现                                                        | 处置                                                                                                                                                   |
| ------ | ---- | ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| F-I1-1 | P3   | `_text` 若用 `str(...)` 宽松转换会把 int/list/dict 变成脏值 | 实现改为严格 `isinstance(value, str)`；`test_attribution_fallbacks_and_caps` 覆盖 `exec_host=123`/`session_id=["s"]`/`trace_id={"id":"t"}` → `unknown` |
| F-I1-2 | P3   | `records[]` 若继续用本次映射值，重复导入会与落盘记录不一致  | 实现改为取 `stored.record`（缺失回退本次映射）；测试断言重复传 `--station A` 仍报落盘 `C/explicit`                                                     |

**结论**：P1=0 / P2=0 / P3=2（均已落实）；**Step 6 通过（自查，RULE-4 已声明；RULE-5 见文首）**。

---

## Step 8 Review（文档一致性，2027-01-02）

**方法**：四文档完稿后对读三对一致性 + 机械校验。

**机械读数**：四文档 + 评审/验收/进度文件经子集校验器与 F 盘 `dc_validator --check-all` 全量复核 0 违规（读数见 [ACCEPTANCE.md](./ACCEPTANCE.md) §1）。

**对齐结论**：§1.1~§1.4 对读通过（DOC-1~DOC-4），无文档间矛盾；Step 8 通过（自查，RULE-4 已声明）。

---

## Step 10 Review（验收自查，2027-01-02）

**方法**：按 CHECKLIST 逐项核对 + 取证矩阵复核（E1/E3）+ ADD 四阶段。

**读数**：

- Python unittest：`Ran 75 tests in 2.785s OK`（基线 74 → 75，+1；RULE-5 R1 补断言后复测；`test_rpc_evidence.py` 8、`test_tools.py` 10、`test_mcp_protocol.py` 1）。
- Node `node --test`：`tests 11 / pass 11 / fail 0`（2157.3ms）。
- 子集文档契约：`DC subset check passed: 53 files` 0 违规；F 盘 `dc_validator --check-all`：53 文件 2 skip 0 违规（见 ACCEPTANCE §1）。
- 真机导入：真实 7 样本 `imported=7`（277ms）；合成 2 run `imported=2`（202ms）；显式 1 run `imported=1`（213ms）；重跑 `skipped=7/2/1`；`evidence/agent-tool.jsonl` 10 行 `cluster.task`（ok=8/failed=2；station A=3/C=2/unknown=5；stationSource loaded_snapshot=3/egress_pick=1/explicit=1/unknown=5）。
- 统计：40 项 = 40 通过 + 0 失败 + 0 待办（RULE-5 三轮复审最终 PASS，P1=P2=P3=0，无新发现）。

| 编号 | 级别 | 发现                                                                                              | 处置                                                                                                                 |
| ---- | ---- | ------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| F-A1 | P3   | 跨平台 Linux/macOS 无当前提交 E1（fork workflow 已禁用）                                          | 按 P-004 同口径降级 E3 读码（pathlib/utf-8-sig/无平台分支），Windows 实测 E1；ACCEPTANCE §1 如实标注                 |
| F-A2 | P3   | 写失败/判重读失败（`EVIDENCE_WRITE_FAILED`/`EVIDENCE_READ_FAILED`）未单独单测                     | 已在 IMPLEMENTATION §6 如实标注「未单独单测（权限注入跨平台不稳定），读码 E3」                                       |
| F-A3 | P3   | 无真实 B/C 站派发样本（E5），仅合成 fixture 验证                                                  | 已在 RESEARCH §3.3/§4.3、ACCEPTANCE §1 显式标注「合成，非真实 B/C 站派发」；E5 保留                                  |
| F-A4 | P3   | RPC 当前不写 `trace_id`/`instance_id`，真实样本恒 `unknown`                                       | 诚实记 `unknown`（不猜）；映射器预留读取位；RPC 侧注入属后续批次（IMPLEMENTATION §3.1/§5.2）                         |
| P3-1 | P3   | 文档称重复导入传 `--station A` 仍报 `C/explicit`，但测试未对 explicit 记录换站重导（Qwen 第一轮） | 已在 `test_import_dedupes_and_reports_errors` 增第四次调用并断言 `C/explicit`+`duplicate=true`；全量 75/75（2.785s） |
| P3-2 | P3   | ACCEPTANCE 括注 gate/audit 记录落 sessions 仅对 gate 成立（Qwen 第一轮）                          | ACCEPTANCE §1 已限定为 gate 记录，audit 注明可复现即时读数（附命令）                                                 |
| P3-3 | P3   | P-005 记 `New-EgressPick` L5468-L5492 与当前 RPC 工作树 L5472-L5496 漂移（相邻观察）              | P-009 RESEARCH §3.2 加注行号漂移；不改 P-005 历史文档                                                                |
| N-1  | P3   | 复审报告第一轮 P3-1 条目误写「IMPLEMENTATION §10.2 风险表」（实际在 DESIGN §10.2）（Qwen 第二轮） | 已在 REVIEW-R5-QWEN 第一轮 P3-1 条目加注 N-1 澄清（风险表位于 DESIGN §10.2）                                         |

**结论**：自查无 P1/P2；RULE-5 第一轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=2 + 1 条相邻观察）→ 第二轮 **PASS-WITH-FIXES**（P1=0 / P2=0 / P3=1，N-1 澄清后 Qwen 明确支持翻转 DOC-7/ADD-2）→ 第三轮 **PASS（P1=P2=P3=0，无新发现）**；发现 P3-1/P3-2/P3-3、N-1 已全部回写（见 [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md)）。

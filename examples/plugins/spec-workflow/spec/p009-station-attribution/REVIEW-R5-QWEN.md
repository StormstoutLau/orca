---
id: p009-station-attribution-REVIEW-R5
type: discovery
version: 1.0
status: resolved
date: 2027-01-02
depends: 'p009-station-attribution-RESEARCH v1.0, p009-station-attribution-DESIGN v1.0, p009-station-attribution-IMPLEMENTATION v1.0'
upstream: null
---

# P-009 RULE-5 异基座复审报告（Qwen 3.8 Flash Next）

> **复审结论**: 三轮复审最终 **PASS（P1=P2=P3=0，无新发现）**：第一轮 PASS-WITH-FIXES（P3=2 + 1 条相邻观察，P3-1~P3-3 已回写）→ 第二轮 PASS-WITH-FIXES（P3=1，N-1 已澄清，支持翻转 DOC-7/ADD-2）→ 第三轮最终状态增量确认 **PASS（P1=P2=P3=0）**。
> **审查者**: Qwen 3.8 Flash Next（opencode CLI · `-m local/qwen3.8-flash-next`，Qwen 家族；非实施者 DeepSeek-V4.1-Flash）
> **审查输入**: 第一轮 bundle `.build/p009-review-bundle-round1.md`（sha256 `b1aca75843aa1b5190f337dfd1c1f8a58510d35642a36af29bb04b65f7b6dd2f`，309724 bytes）；第二轮 bundle `.build/p009-review-bundle-round2.md`（sha256 `7c0638d4feb07858411662235d23f1315778b95f8a9e3b37555f7a15323b8b96`，323032 bytes）；第三轮 bundle `.build/p009-review-bundle-round3.md`（sha256 `5fd53223952e3bfceb371b85b24d2177ce4f71839d737251ed15fc5cc12b484f`，332557 bytes）：八份 P-009 文档、`rpc_evidence.py`、`spec_service.py`、`tools.py`、`__main__.py`、`evidence.py`、`mcp_server.py`、`errors.py`、`evidence-record.schema.json`、4 个测试文件、`pyproject.toml`、`evidence/agent-tool.jsonl`（10 行）、3 个合成 fixture、真实样本 1 份 + 7 样本字段汇总、`agent-cli.ps1` 六段源码摘录、P-003/P-006/P-005 摘录、DEVLOG/USAGE/规范/README 回写摘录、验证读数。
> **权限**: 只读审查，不修改文件；发现由实施者回写。
> **原始输出**: `.build/p009-review-qwen-raw.txt`、`.build/p009-review-qwen-round2-raw.txt`、`.build/p009-review-qwen-round3-raw.txt`（本地临时文件，经本地 `.git/info/exclude` 排除）
> **bundle 哈希口径**：sha256/字节数为 `.build/` 磁盘文件实值（按写入字节计算）。

---

## 第一轮（2027-01-02）

**结论**: **PASS-WITH-FIXES**（P1 = 0，P2 = 0，P3 = 2，另有 1 条相邻观察 P3-3）

**通过项摘要**（Qwen 独立复算）：

- 代码 ↔ DESIGN/IMPLEMENTATION 一致：常量 `MAX_STATION=32`、`MAX_HOST/MAX_INSTANCE/MAX_TRACE=128`；`stationSource` 四值枚举与 schema `enum` 一致；`additionalProperties:false` 保持；四档优先级与 `rpc_evidence.py` L55-L71 逐行一致；`_text` 严格 `isinstance(value,str)`；`instance_id→session_id` 顺序；`host` 只取 `exec_host`、无 `arbiter_host` 回退；`summary` 零改动；`spec_service` 汇总取落盘记录 + `stationSource` 缺失回退 `"unknown"`；`__main__.py` `--station` help 逐字一致；改动面与文档声明吻合（`evidence.py`/`tools.py` 未改）。
- `egress_pick.chosen` 语义与 `exec_host` 空串语义经 `agent-cli.ps1` 逐行核实成立（L2554-L2555、L2574-L2598、L2599、L2601-L2602、L5489-L5494；L204-L212）；`chosen` 优先 + `route_station` 回退正确；`exec_host=''` 不回落裁决机、`host` 记 `unknown` 合理。
- 真实 7 样本统计与证据 10 行逐字节复算命中：`exec_host=scott-lau-NEX.local`×7、`arbiter_host=DESKTOP-BR5R8EV`×7、`session_id=''`×7、`loaded_snapshot.station=A`×3、`egress_pick` 0/7、`trace_id/instance_id` 0/7；`agent-cli.ps1` grep `trace_id|traceId|instance_id|instanceId` 0 命中；10 行 id 序列、字节 `[1127,1177,1189,1191,1177,1177,1191,623,651,617]`、合计 10,120 bytes、status ok=8/failed=2、station A=3/C=2/unknown=5、source loaded_snapshot=3/egress_pick=1/explicit=1/unknown=5、host 7/2/1、traceId unknown=9 与文档一致；第 8–10 行多处显式标注「合成，非真实 B/C 站派发（E5）」；fixture 经 `.git/info/exclude` 排除。
- 文档一致性/算术：CHECKLIST 40 = 7+7+4+7+4+2+4+5；38 通过 + 0 失败 + 2 待办（DOC-7/ADD-2）；术语一致；来源锚点行号逐行命中当前工作树；orca HEAD `a6dbdb16`、RPC HEAD `e77ae7d6` 一致；无时间倒挂；Qwen 独立复跑 Python 75/75、Node 11/11、子集 53 files、F 盘 53 文件 2 skip 0 违规、gate verdict=pass、audit ok=true/exit=0（224ms）。
- 测试质量与 TDD 自洽：测试方法计数 75 = 各文件之和；设计独有约束均有具体断言（非恒真）；红 1（8 测试 errors=4）→ 绿 1（75）→ 红 2（failures=1，`('B','egress_pick')!=('C','egress_pick')`）→ 绿 2（75）内部自洽。
- 边界与诚实性：改动仅 `examples/plugins/spec-workflow/**`（11 修改 + 新增 P-009 目录）；无 `src/`、无 `D:\RPC` 写入；无伪造真实样本/未核验外部锚点；U-2 第二分支满足口径诚实，E5 保留未伪装。

| 编号 | 级别                          | 发现与证据                                                                                                                                                                                                                                                                                                                                                                                                                | 处置                                                                                                                                                                             |
| ---- | ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| P3-1 | P3                            | CHECKLIST FUNC-6/INV-2、IMPLEMENTATION §7 I-2 与 §10.2 风险表（N-1 澄清：风险表实际位于 DESIGN §10.2，原文误写 IMPLEMENTATION §10.2）称「重复导入传 `--station A` 仍报落盘 `C/explicit` + duplicate=true」，但 `test_import_dedupes_and_reports_errors` 实际只对 base 重导断言 `records[1]` 为 `("unknown","unknown")`+duplicate（`test_rpc_evidence.py:340-343`）；`C/explicit` 记录从未换站重导，文档引用与测试内容不符 | 已在 `test_import_dedupes_and_reports_errors` 增第四次调用（对 explicit run 传 `--station A` 重导）并断言 `C/explicit` + `duplicate=true` + `skipped=1`；全量 75/75 OK（2.785s） |
| P3-2 | P3                            | ACCEPTANCE §1 `spec_gate / spec_audit` 行括注「记录落 `sessions/p009-station-attribution-*`」仅对 gate 成立：`runner.run_gate` 经 `_record_gate` 落盘，`run_audit` 不写会话记录；audit 读数无持久化凭据                                                                                                                                                                                                                   | ACCEPTANCE §1 已限定括注为 gate 记录，并注明 audit 为可复现即时读数（附复现命令）                                                                                                |
| P3-3 | P3（相邻观察，非 P-009 缺陷） | P-005 RESEARCH §3.2 记 `New-EgressPick` 为 L5468-L5492，当前 `D:\RPC` 工作树实为 L5472-L5496（P-009 锚点正确）；疑因 RPC 工作树他人未提交改动导致行漂移                                                                                                                                                                                                                                                                   | 已在 P-009 RESEARCH §3.2 加注「P-005 曾记 L5468-L5492，当前工作树实为 L5472-L5496，行号随 RPC 工作树漂移，以本批读取为准」；不修改 P-005 历史文档                                |

**修复后复测**: Python `Ran 75 tests in 2.785s OK`；子集校验器 53 files 0 违规；F 盘 `dc_validator` 53 文件 2 skip 0 违规；gate/audit ok=true。

---

## 第二轮（2027-01-02）

**审查输入**: 增量确认 bundle `.build/p009-review-bundle-round2.md`（sha256 `7c0638d4feb07858411662235d23f1315778b95f8a9e3b37555f7a15323b8b96`，323032 bytes）：P3-1/P3-2/P3-3 修复后的八份文档、全部实现/测试/schema/pyproject、evidence jsonl、3 个合成 fixture、真实样本与源码摘录、回写摘录、更新读数。

**结论**: **PASS-WITH-FIXES**（P1 = 0，P2 = 0，P3 = 1）

**逐项确认**（Qwen 独立复算）：

- P3-1 已核实：`test_rpc_evidence.py:317-319` 第四次调用 `import_rpc_evidence(..., str(explicit_run), "A", ...)`；L347-355 断言 `ok=true`、`imported=0`、`skipped=1`、`evidenceCount=4`、`records[0]=(C, explicit)`、`duplicate=true`；CHECKLIST FUNC-6/INV-2、IMPLEMENTATION §7 I-2、DESIGN §10.2 风险表四处措辞与测试一致；Qwen 独立复跑单文件 8/8、全量 75/75（2.859s/2.968s，与 2.785s 仅计时波动），逐文件计数 8+10+1+9+9+4+11+13+5+5=75=74+1。
- P3-2 已核实：ACCEPTANCE L32 括注已限定为 gate 记录，audit 注明 `run_audit` 不写会话记录 + 可复现命令。
- P3-3 已核实：RESEARCH L88 已加注行号漂移；独立复算 L5472=`function New-EgressPick {`、L5496=`}`、L5468=`return $all`（非函数起点），漂移属实、P-009 锚点正确。
- 独立复算读数全部命中：Python 75/75、子集 53 files、F 盘 53 文件 2 skip 0 违规、证据 jsonl 10 行字节合计 10,120（文件 10,130B 含 10 换行）、真实 7 样本统计、CHECKLIST 40=7+7+4+7+4+2+4+5 与 38+0+2、代码↔文档常量/顺序/严格类型/schema enum/help 逐项一致；无新矛盾。

| 编号 | 级别 | 发现与证据                                                                                                                                                                                              | 处置                                                                                                                           |
| ---- | ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| N-1  | P3   | `REVIEW-R5-QWEN.md` 第一轮 P3-1 条目称「IMPLEMENTATION §7 I-2 与 §10.2 风险表」，但 IMPLEMENTATION.md 无 §10.2（其 §10 为实施步骤）；风险表实际在 DESIGN.md §10.2（L376，措辞与测试一致，实质不受影响） | 已在本报告第一轮 P3-1 条目加注「N-1 澄清：风险表实际位于 DESIGN §10.2，原文误写 IMPLEMENTATION §10.2」；不改写其余历史条目正文 |

**修复后复测**: N-1 仅为复审报告自身的引用归属澄清（不影响实现/四文档/测试/证据）；子集校验器 53 files 0 违规；F 盘 `dc_validator` 53 文件 2 skip 0 违规；Python 75/75 OK；gate/audit ok=true。

---

## 第三轮（2027-01-02，最终状态增量确认）

**审查输入**: 最终状态翻转后的增量确认 bundle `.build/p009-review-bundle-round3.md`（sha256 `5fd53223952e3bfceb371b85b24d2177ce4f71839d737251ed15fc5cc12b484f`，332557 bytes）：N-1 澄清后的八份文档（CHECKLIST `accepted` 40/40/0/0，ACCEPTANCE/REVIEWS/REVIEW-R5/PROGRESS `resolved`）、全部实现/测试/schema/pyproject、evidence jsonl、3 个合成 fixture、真实样本与源码摘录、回写摘录、更新读数。

**结论**: **PASS**（P1 = 0，P2 = 0，P3 = 0；无新发现）

**逐项确认**（Qwen 独立复算）：

- N-1 澄清落地：REVIEW-R5-QWEN 第一轮 P3-1 条目已加注「N-1 澄清：风险表实际位于 DESIGN §10.2，原文误写 IMPLEMENTATION §10.2」；P3-2/P3-3 及第二轮条目正文未被改动；复核 DESIGN §10.2 风险表存在（L370，风险表 L372-L378，L376 即重复导入行）且 IMPLEMENTATION §10 为「实施步骤」无 §10.2。
- 最终状态一致：front-matter 实读 RESEARCH/DESIGN/IMPLEMENTATION `verified`、CHECKLIST `accepted`、REVIEWS/ACCEPTANCE/PROGRESS/REVIEW-R5 `resolved`；CHECKLIST §10.1 40 = 7+7+4+7+4+2+4+5（40 通过/0 失败/0 待办）；DOC-7/ADD-2 均通过；全目录 grep「待复审/待进行/审查中」0 命中（仅 REVIEW-R5 第三轮占位属本轮回填位）。
- 独立复算读数命中：Python `Ran 75 tests in 2.999s OK`（逐文件 8+10+1+9+9+4+11+13+5+5=75=74+1）；子集校验器 53 files 0 违规；F 盘 `dc_validator` 53 文件 2 skip 0 违规；证据 jsonl 10 行 id 序列/字节 `[1127,1177,1189,1191,1177,1177,1191,623,651,617]`/合计 10,120（文件 10,130B 含 10 换行）/status ok=8 failed=2/station A=3 C=2 unknown=5/source loaded_snapshot=3 egress_pick=1 explicit=1 unknown=5/host 7/2/1/traceId unknown=9 全对；ts 时序自洽；真实 7 样本统计与 `agent-cli.ps1` 锚点逐行命中；合成 3 fixture 在盘且 `.git/info/exclude` 排除、fixture↔证据映射一致（第 9 行 `instance_id=worker-7` 优先、第 10 行 `host=station-b-host.local` 与 `station=C` 不互推）；「合成，非真实 B/C 站派发」多处逐字命中；bundle 哈希 round1/round2/round3 与声明一致；边界 orca HEAD `a6dbdb16`、RPC HEAD `e77ae7d6`、11 修改 + 新增 P-009 目录；gate 会话记录 `p009-station-attribution-dc-validator-20270102.jsonl` 在盘；代码↔文档常量/顺序/严格类型/`--station` help/schema enum/`additionalProperties:false` 全部一致；P3-1 第四次调用在 `test_rpc_evidence.py:317-319`、断言 L347-355 吻合。
- 跨批回写：P-003 §6.3.4（L320）/§20（L941）、P-006 U-2（L359-L362）、DEVLOG（L187）、USAGE（L40）、ENGINEERING_STANDARDS（L92）均在盘、与实现一致、无夸大/矛盾（未声称真实 B/C 覆盖，E5 保留）。
- 未复跑项（Qwen 如实声明）：Node 11/11 与 `pnpm check:changed` 不在本轮复跑范围，采信 bundle 读数（实施者已实跑，见 ACCEPTANCE §1）。

**发现清单**: 无新发现。

**最终结论**: 三轮复审（首轮 P3-1~P3-3 → 第二轮 N-1 澄清 → 第三轮 **PASS，P1=P2=P3=0，无新发现**）至此收敛关闭；累计 4 项 P3（P3-1/P3-2/P3-3/N-1）全部回写，无 P1/P2 发现。最终状态：CHECKLIST `accepted`（40/40/0/0）、ACCEPTANCE/REVIEWS/REVIEW-R5/PROGRESS `resolved`。

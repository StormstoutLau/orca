---
id: p009-station-attribution-PROGRESS
type: discovery
version: 1.0
status: resolved
date: 2027-01-02
depends: 'p009-station-attribution-CHECKLIST v1.0, p009-station-attribution-ACCEPTANCE v1.0'
upstream: null
---

# P-009 批次 PROGRESS（RPC station 归属增强）

> 批次级进度登记于本文件；规范权威 `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2。
> **状态口径**：RESEARCH/DESIGN/IMPLEMENTATION = `verified`；CHECKLIST 验收通过后置 `accepted`；ACCEPTANCE/PROGRESS/REVIEWS/REVIEW-R5 = `resolved`。

## 步骤状态

| Step            | 产物                                                                    | 状态 | 证据                                                                                                                        |
| --------------- | ----------------------------------------------------------------------- | ---- | --------------------------------------------------------------------------------------------------------------------------- |
| 1 调研          | [RESEARCH.md](./RESEARCH.md) v1.0                                       | done | `agent-cli.ps1` 写出点/`egress_pick.chosen` 语义 + 7 真实样本统计 + P-006 §4.2.2 锚点 + U-2（E5）                           |
| 2 调研 Review   | [REVIEWS.md](./REVIEWS.md) Step 2                                       | done | 自查 P3×2 登记（RULE-4）                                                                                                    |
| 3 设计          | [DESIGN.md](./DESIGN.md) v1.0                                           | done | ADR-0010 三问 + 4 方案对比 + I-1~I-7 + 已知限制                                                                             |
| 4 设计 Review   | [REVIEWS.md](./REVIEWS.md) Step 4                                       | done | 自查 P3×2 登记（RULE-4）                                                                                                    |
| 5 实施文档      | [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.0                           | done | 接口/错误/不变式/测试/TDD 红→绿；§11 N/A                                                                                    |
| 6 实施 Review   | [REVIEWS.md](./REVIEWS.md) Step 6                                       | done | 自查 P3×2 登记（RULE-4）                                                                                                    |
| 7 验收清单      | [CHECKLIST.md](./CHECKLIST.md) v1.0                                     | done | 40 项；40/40 通过、0 失败、0 待办（验收通过置 `accepted`）                                                                  |
| 8 一致性 Review | [REVIEWS.md](./REVIEWS.md) Step 8                                       | done | 三对对读通过；子集 53 files 0 违规 / F 盘 53 文件 2 skip 0 违规（见 ACCEPTANCE §1）                                         |
| 9 TDD 实现      | `rpc_evidence.py`、`spec_service.py`、`__main__.py`、schema、2 测试文件 | done | 红 1（errors=4+1）→ 绿 1（75/75）→ 红 2（chosen）→ 绿 2（75/75）；Node 11/11；真实 7 + 合成 3 导入 10 行                    |
| 10 审查验收     | [ACCEPTANCE.md](./ACCEPTANCE.md) v1.0                                   | done | ADD 4.4/5 B；取证矩阵 E1/E3；通过（40/40，0 待办）                                                                          |
| RULE-5 异基座   | [REVIEW-R5-QWEN.md](./REVIEW-R5-QWEN.md) v1.0                           | done | 第一轮 PASS-WITH-FIXES（P3-1~P3-3 回写）→ 第二轮 PASS-WITH-FIXES（N-1 澄清，支持翻转）→ 第三轮 PASS（P1=P2=P3=0，无新发现） |

## 真值与待办

- 真值源：`D:\orca-main\examples\plugins\spec-workflow\spec\p009-station-attribution\evidence\agent-tool.jsonl`（10 行 `cluster.task`：第 1–7 行来自 `D:\orca-main\agent-out` 真实 7 样本；第 8–10 行来自 `.build/p009-station-fixtures/` **合成 fixture**（按 `agent-cli.ps1` L2545-L2604/L5472-L5496 形状构造，**非真实 B/C 站派发**）；fixture 经本地 `.git/info/exclude` 排除）。
- 待办（0）：无。
- 已知限制：Linux/macOS 无当前提交 E1（fork workflow 已 `disabled_manually`），按 E3 读码降级；真实 B/C 站样本缺失（E5，7/7 真实样本为 A 站本地引擎 run）；RPC 当前不写 `trace_id`/`instance_id`（真实样本 `traceId`/`instance` 恒 `unknown`）；`loaded_snapshot` 仅 A 站样本出现。

## 回退

- 删除 `spec/p009-station-attribution/`；回退 `rpc_evidence.py`、`spec_service.py`、`__main__.py`、`schemas/evidence-record.schema.json`、`test_rpc_evidence.py`、`test_tools.py` 改动；还原 P-003/P-006/DEVLOG/USAGE/ENGINEERING_STANDARDS 改动即可回退（无 `src/`、无 `D:\RPC` 改动）。

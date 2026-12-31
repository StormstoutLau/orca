---
id: p004-engineering-standards-PROGRESS
type: discovery
version: 1.0
status: resolved
date: 2027-01-01
depends: [p004-engineering-standards-CHECKLIST v1.1, p004-engineering-standards-ACCEPTANCE v1.0]
upstream: null
---

# P-004 批次 PROGRESS（当前项目工程规范）

> 批次级进度登记于本文件；不写框架仓 `docs/PROGRESS.md`（外部批次）。规范权威 `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2。

## 步骤状态

| Step            | 产物                                                                                                   | 状态 | 证据                                                                |
| --------------- | ------------------------------------------------------------------------------------------------------ | ---- | ------------------------------------------------------------------- |
| 1 调研          | [RESEARCH.md](./RESEARCH.md) v1.0                                                                      | done | 现状审计 + 缺口表 + 未决项 U-1/U-2                                  |
| 2 调研 Review   | [REVIEWS.md](./REVIEWS.md) Step 2                                                                      | done | `dc_validator` 0 违规；P3×2 登记                                    |
| 3 设计          | [DESIGN.md](./DESIGN.md) v1.0                                                                          | done | ADR-0010 三问 + 4 方案对比 + I-1~I-8                                |
| 4 设计 Review   | [REVIEWS.md](./REVIEWS.md) Step 4                                                                      | done | P3×2 登记；`dc_validator` 0 违规                                    |
| 5 实施文档      | [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.0                                                          | done | 接口/错误/不变式/测试/§11 N/A                                       |
| 6 实施 Review   | [REVIEWS.md](./REVIEWS.md) Step 6                                                                      | done | P3×2 登记；`dc_validator` 0 违规                                    |
| 7 验收清单      | [CHECKLIST.md](./CHECKLIST.md) v1.1                                                                    | done | 62 项 DoR/DoD；统计 60/0/2                                          |
| 8 一致性 Review | [REVIEWS.md](./REVIEWS.md) Step 8                                                                      | done | 四文档 0 违规；三对对读通过                                         |
| 9 TDD 实现      | `impl/scripts/check_spec_docs.py`、`test_spec_docs.py`、`ENGINEERING_STANDARDS.md`、CI/README/基线修复 | done | 红 10 errors → 绿 10/10；全量 44/44；Node 11/11；子集 22 files pass |
| 10 审查验收     | [ACCEPTANCE.md](./ACCEPTANCE.md) v1.0                                                                  | done | ADD 3.6/5 B；取证矩阵 E1/E3/E5；60=60+0+2                           |

## 真值与待办

- 文档契约：可移植子集 `check_spec_docs.py` 接入 `spec-workflow-plugin.yml`；F 盘 `dc_validator` 本机全量复核 0 违规。
- 基线修复：`p001-orca-spec-workflow/H1-H2-REAL.md` `type: discovery` / `status: resolved`。
- 待办（2）：COMPAT-2 Linux/macOS CI、COMPAT-3 Python 3.10 CI（推送后观察）。
- 未覆盖（E5）：RULE-5 异基座复审未执行（RULE-4 单 Agent 自查已声明）。

## 回退

- 删除 `impl/scripts/check_spec_docs.py`、`impl/mcp/tests/test_spec_docs.py`、`ENGINEERING_STANDARDS.md`，还原 `.github/workflows/spec-workflow-plugin.yml` 与 `H1-H2-REAL.md` 两行 front-matter 即可回退。

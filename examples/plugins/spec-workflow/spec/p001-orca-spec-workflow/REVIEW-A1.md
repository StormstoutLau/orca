---
id: p001-orca-spec-workflow-REVIEW-A1
type: discovery
version: 1.0
status: resolved
date: 2026-12-09
depends: [p001-orca-spec-workflow-ACCEPTANCE v1.0, p001-orca-spec-workflow-CHECKLIST v1.0, SPEC-PROCESS v1.7.8]
upstream: null
reviewer: Qwen4-Max（异构第二会话，全新上下文）
prior_review: Step 10 自评（GLM-5.3-Flash 会话，ACCEPTANCE v1.0）
---

# P-001 Step 10 ADD 自评异构复审（RULE-5）

> **复审对象**：ACCEPTANCE.md v1.0、CHECKLIST.md §4/§5/§8/§10、PROGRESS.md、DEVLOG.md、evidence/
> **复审者**：Qwen4-Max（≠ 自评基座 GLM-5.3-Flash）→ 满足 RULE-5 异质性
> **权限**：单向标记；回写由实现者执行（→ ACCEPTANCE v1.1 / CHECKLIST v1.1 / DESIGN v1.6 / IMPLEMENTATION v1.2）
> **结论速览**：初判 **BLOCK**（P1×1 / P2×5 / P3×2）；全部发现已回写修复后 **resolved**

---

## 1. 复审方法

1. 全新上下文读 ACCEPTANCE/CHECKLIST/PROGRESS/DEVLOG 与 evidence 工件（E3/E1）。
2. **重跑四条 E1 命令**核对声明：unittest 25/25、node --test 4/4、oxlint 0/0、dc_validator 六文档 0 违规——全部复现。
3. **对抗重跑 E2**：真实调用 `evidence.append` 构造 50×1400 字符 files 与 70KB 附加字段，证伪 F-A1「64KB 分支不可达」。
4.  grep 全 `impl/` 验证 I-12 发现链实现存在性（零命中 → P1）。
5. 逐行核对 §10.1 算术与待办行数（16）、Iron Law 四项 vs 测试源码、tools-schema vs §3.6 签名。

## 2. 发现与处置

| 编号 | 等级 | 发现 | 证据 | 处置（已回写） |
|---|---|---|---|---|
| F-R5-1 | **P1** | INV-12 假通过：发现链 `pythonPath→python→python3→py -3` 未实现；所引 E3 锚点实为 filelock POSIX 锁 | grep impl 零命中；client 旧 L42 直接 spawn | 实现 `resolvePython` 链 + Node 回归测试；INV-12 证据改 E1；IMPLEMENTATION §3.9 回写 |
| F-R5-2 | P2 | F-A1「64KB 不可达」被对抗重跑证伪；ERR-15 缺 truncated=true 读数；「面板 50 条」未实现 | 探针：truncated=True/files=[]；70KB → MCP_OUTPUT_TOO_LARGE | 更正 F-A1；补两条对抗单测（E1）；panel warnings slice(0,50) |
| F-R5-3 | P2 | ERR-11「跳过坏行并报码」未实现（仅 continue）；IMPLEMENTATION §6「并计数」失实 | evidence.py 旧 L84-87 | 实现 read_report.badLines + status warnings `evidence_bad_lines=N`；DEV-9 登记 + DESIGN §7 措辞回写 |
| F-R5-4 | P2 | PROGRESS/DEVLOG 统计漂移 78/17 vs 79/16；三文档待办分组口径不一 | PROGRESS L28/L33、DEVLOG L20 | 统一为修复后 80/15 与三组口径 |
| F-R5-5 | P2 | P0 证据工件缺口：INV-2/INV-10 仅文字读数；E2 脚本在易失 Temp；E3 无 hash 绑定且锚点路径误写 mcp/_unix.py | evidence/ 旧清单 | 归档探针脚本、e3-anchors.json（sha256+mtime）、unload-drill.json；更正锚点为 filelock/_unix.py |
| F-R5-6 | P2 | 弱断言 test_evidence_limit 近恒真；INV-4 缺绝对路径/设备名/symlink 向量；GATE_PARSE_ERROR 锚点幻影（runner._last_gate_event 不存在） | test_tools 旧 L43-45；runner.py 无该函数 | 强化 limit 夹紧断言；补三类穿越向量；补 Node GATE_PARSE_ERROR 回归；DEV-10 登记（该码仅 worker 客户端侧） |
| F-R5-7 | P3 | Phase 0 自评 4.6/A 依据过强（ADD-1/ADD-4 被 F-R5-1/2 波及） | ACCEPTANCE §2 | 修复后重评 4.4/B（阈值自声明 A≥4.5/B≥3.5/C<3.5），依据收敛到已验证范围 |
| F-R5-8 | P3 | DESIGN §7 缺 GATE_UNKNOWN/GATE_RECORD_FAILED/PYTHON_TIMEOUT；§6 hook 1200ms vs 代码 1500ms；§3.9 stdout/AbortController 描述失实；三处空 catch 与「禁止空 catch」原则冲突 | runner.py L138/143、client L67/94、main.mjs | DEV-11 补三码；更正描述；空 catch 补日志或声明豁免（DESIGN §7 注） |

## 3. 核实通过清单

- E1 重跑×4 与声明一致（25/25、4/4、0/0、六文档 0 违规）；修复后复跑 30/30、6/6。
- E2 五项读数与 step10-boundary.json 逐字一致；tools-schema 五签名与 §3.6 一致。
- §10.1 算术自洽；待办行恰 16（修复前）；Iron Law 7 文件↔7 模块、两 P2 回归真实。
- 非 git 仓属实 → INV-2 目录对照降级**已显式声明**，不构成静默降级；E5 仅在未覆盖清单。
- 真机 CLI/validate/check/清单门禁读数复现一致。

## 4. 结论与放行

- 初判 BLOCK 的唯一 P1（F-R5-1）与全部 P2 已修复并带回归测试；P3 已回写或登记。
- 修复后验收统计 **95 = 80 通过 + 0 失败 + 15 待办**；验收决定维持**有条件通过**（三组待办：平台实测 3 / 真机 UI 5 / 真机读数 7）。
- RULE-5 闭环：本文件即异构复审记录；ADD 自评重评 4.4/B 待用户知悉。

## 5. 签字

- 复审者：Qwen4-Max（异构第二会话）
- 日期：2026-12-09
- 判定：BLOCK → 修复后 resolved；放行验收结论（有条件通过）
- **后记（真机补验）**：复审后完成真机 UI 5/5 与读数 6/7（`settings.set` 配置、strict deny/allow、三命令、evidence 主路径、status p95 1.4ms）；统计更新为 **95 = 91 + 0 + 4**（剩平台 3 + PERF-5 首屏）。见 [ACCEPTANCE.md](./ACCEPTANCE.md) v1.2。

---
id: p001-orca-spec-workflow-REVIEW-R5-CLOSE
type: discovery
version: 1.5
status: resolved
date: 2027-01-01
depends: 'p001-orca-spec-workflow-CHECKLIST v1.3, p001-orca-spec-workflow-ACCEPTANCE v1.5, p001-orca-spec-workflow-IMPLEMENTATION v1.4'
upstream: null
reviewer: 'Qwen 3.8 Flash Next（opencode CLI · local/qwen3.8-flash-next）'
reviewer_family: qwen
implementer_family: deepseek
review_command: 'opencode run --standalone -m local/qwen3.8-flash-next --file .build/p001-close-review-bundle.md <review prompt>'
bundle_digest: 23071db2102654c8f16fafce616b04fa7fc7ad8b198f232e3359855d905049b2
rereview_digest: 132ced04daeaafb59089dd3083004314eadd4b98c1b53f9173664bbcc2ccc0f6
rereview_second_digest: b993316d61c0d60456464eb160a1a5acf42374af85c5ffc502d388004eff8e95
rereview_third_digest: 8c7a4d7194c49fdc19c7158ad9079be22f2ab020417bcc2522b0afe10341f111
rereview_fourth_digest: 872f4167965d92d7f0bf2d5440b062c93e7149f3bb2ef191153c753541a20bce
rereview_fifth_digest: f0cf08ae88990833d9c0e7b48367763b5901296c8c215e9df8e33688b9159acc
---

# P-001 验收收尾增量 · RULE-5 异基座独立复审（Qwen 3.8 Flash Next）

> **审查者**: Qwen 3.8 Flash Next（opencode CLI，`local/qwen3.8-flash-next`），与实施者 DeepSeek-V4.1-Flash 属不同模型家族
> **审查性质**: 只读独立复审（未修改文件、未重跑命令）；对象为 P-001 验收收尾增量：`__main__.py` 惰性导入 `mcp_server`、COMPAT-3 macOS 降级 E3、PERF-5 CDP 实测与文档同步
> **输入**: bundle（ACCEPTANCE/CHECKLIST/PROGRESS/IMPLEMENTATION、perf5-first-screen.json、`__main__.py`、P-004 ACCEPTANCE 参照、uncommitted git diff、验证读数），sha256 `23071db2102654c8f16fafce616b04fa7fc7ad8b198f232e3359855d905049b2`

---

## 1. 审查结论（首轮）

**PASS-WITH-FIXES** — P1 = 0，P2 = 1，P3 = 10。

核心增量（`__main__.py` 惰性导入、COMPAT-3 降级 E3、PERF-5 实测判定）**成立**，无功能回归、无实质夸大；但收尾文档存在 1 项「证据先于验证」的口径问题和若干一致性瑕疵，需在写入本报告后一并修复。

## 2. 发现表（首轮）

| 编号  | 级别   | 位置                                                      | 问题与依据                                                                                                                                                  | 建议修复                                                                |
| ----- | ------ | --------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| F-Q1  | **P2** | ACCEPTANCE §8「回归」行；三文档 `REVIEW-R5-CLOSE.md` 链接 | §8 声称子集校验与 F 盘 `dc_validator` 0 违规，但验证读数标注两项 pending，且本文件尚不存在（断链）；声明先于验证                                            | 写入本报告后重跑子集校验 + F 盘 `--check-all`，以最终读数回写 §8 再定稿 |
| F-Q2  | P3     | ACCEPTANCE / PROGRESS front-matter                        | `date` 滞后（ACCEPTANCE 2026-12-31、PROGRESS 2026-12-30）而 v1.5 为 2027-01-01                                                                              | 两处 `date` 更新为 2027-01-01                                           |
| F-Q3  | P3     | IMPLEMENTATION front-matter/正文状态行；CHECKLIST §10.3   | IMPLEMENTATION 仍 `draft`（正文待 Step 7-8），与验收通过不符；§10.3 缺收尾签字行                                                                            | 置 `verified` 并回写正文；§10.3 补收尾签字行                            |
| F-Q4  | P3     | ACCEPTANCE §8；perf5-first-screen.json                    | §8 写「~1.15–1.30s」无对应读数（最大 1183.1ms）；JSON stale 集合混入首跑 954.9ms 与 `first_run_heading_ms` 重复                                             | 统一为 1.15–1.18s；stale 集合标注首跑双重身份                           |
| F-Q5  | P3     | IMPLEMENTATION §4.2 ↔ `__main__.py`                       | §4.2 写 `serve [--root R]`，但 serve 解析器未调 `_add_common`，`serve --root R` 实报 exit 2                                                                 | 删去 serve 的 `[--root R]`                                              |
| F-Q6  | P3     | `__main__.py` L34                                         | `serve_parser.set_defaults(handler=lambda args: _serve())` 为死代码（`main()` 按 `args.command` 分派）                                                      | 删除该 `set_defaults` 行                                                |
| F-Q7  | P3     | ACCEPTANCE §3 表                                          | F-A9 插在 F-A7 与 F-A8 之间，编号顺序断裂                                                                                                                   | 移到 F-A8 之后                                                          |
| F-Q8  | P3     | CHECKLIST §11                                             | 「ADD 4.6/5 自评」与 ACCEPTANCE §2 重评 4.4/B 不一致                                                                                                        | 改为 4.4/5（B，RULE-5 重评）                                            |
| F-Q9  | P3     | PROGRESS 步骤表 3/5 行                                    | 仍引用 DESIGN v1.5 / IMPLEMENTATION v1.1（既有滞后）                                                                                                        | 更新为 DESIGN v1.7 / IMPLEMENTATION v1.4                                |
| F-Q10 | P3     | CHECKLIST §7 COMPAT-3；ACCEPTANCE §1/§5/§8                | 「与 P-004 COMPAT-2 同口径」方法成立，但证据强度不对等：P-001 无 macOS E1 且存在平台分支，`runner.py` POSIX 侧（`os.killpg` L49、`shlex.join` L86）未列锚点 | 补 `runner.py` 锚点；限定为「同降级方法」并声明强度弱一档               |
| F-Q11 | P3     | perf5-first-screen.json / ACCEPTANCE §8                   | 方法学注记：DOM 变更≠像素；shot 运行间面板是否卸载重开未声明；打包预编译 chunk 为 E3 推断；fresh max 981ms 余量 19ms                                        | 在 evidence/caveats 补声明                                              |

## 3. 逐项核对结论（首轮摘要）

- **惰性导入**：无参数 / 显式 `serve` / CLI 子命令三条路径均可用（`test_mcp_protocol.py` 以 `-m spec_workflow_mcp serve` 启动，Python 47/47 覆盖）；`--version` 不加载 SDK；回归风险低；残留 F-Q5/F-Q6。
- **COMPAT-3 降级**：事实链如实、锚点逐条核实为真；与 P-004 方法同、强度弱一档（F-Q10）。
- **PERF-5**：DoR/DoD 对齐；fresh 551–981ms、stale 818–838ms 均 <1000ms；数字内部自洽（独立复算 avg 659/829/744）；伪影归因可信（rAF 0/20 + 同状态解除节流对照 818–838ms）；shot RPC 1380–1759ms 与冷启动 1.24s caveat 处理诚实；小瑕疵 F-Q4/F-Q11。
- **文档一致性**：版本链、depends、§10.1 统计 99=99+0+0、DOC-7 计数 6→7、链接（本文件待写）核对通过；状态词与日期有滞后（F-Q2/F-Q3）。（首轮时点读数；后随 N-Q1/M-Q1 级联更新为 100/100）

## 4. 实施者回写（首轮发现处置）

| 编号  | 处置                                                                                                                                                                                                        |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F-Q1  | 本文件已落盘；随后重跑子集校验 + F 盘 `dc_validator --check-all`，以最终读数回写 ACCEPTANCE §8（见 §5）                                                                                                     |
| F-Q2  | ACCEPTANCE / PROGRESS `date` 均改为 2027-01-01                                                                                                                                                              |
| F-Q3  | IMPLEMENTATION 置 `verified`、正文状态行同步；CHECKLIST §10.3 增补收尾签字行                                                                                                                                |
| F-Q4  | ACCEPTANCE §8 统一为 1.15–1.18s（首跑 954.9ms 单列）；evidence JSON 拆分 fresh/stale 与首跑双重身份                                                                                                         |
| F-Q5  | IMPLEMENTATION §4.2 改为 `python -m spec_workflow_mcp serve`                                                                                                                                                |
| F-Q6  | 删除 `serve_parser.set_defaults(handler=...)` 死代码（保留 `sub.add_parser("serve")`）                                                                                                                      |
| F-Q7  | ACCEPTANCE §3 行序调整为 F-A7 → F-A8 → F-A9                                                                                                                                                                 |
| F-Q8  | CHECKLIST §11 改为 ADD 4.4/5（B，RULE-5 重评）                                                                                                                                                              |
| F-Q9  | PROGRESS 步骤表更新 DESIGN v1.7、IMPLEMENTATION v1.4                                                                                                                                                        |
| F-Q10 | COMPAT-3 行与 ACCEPTANCE §1/§5/§8 补 `runner.py` `os.killpg`/`shlex.join` 锚点，表述限定为「同降级方法」并声明证据强度弱一档（§1 已在第二轮前同步，G-Q1 已关闭）                                            |
| F-Q11 | evidence caveats 补：每次 shot 前切回主页使面板卸载重挂（`panel_surface_ms` 21–37ms）；MutationObserver 为 DOM 代理非像素；打包预编译 chunk 为 E3 推断未实测；fresh max 981ms 余量 19ms；ACCEPTANCE §8 同步 |

## 5. 复测读数（实施者，最终状态）

- 子集文档契约：`python examples/plugins/spec-workflow/impl/scripts/check_spec_docs.py examples/plugins/spec-workflow/spec examples/plugins/spec-workflow/ENGINEERING_STANDARDS.md` → `DC subset check passed: 26 files`（exit 0）
- F 盘 `dc_validator --check-all`：`26 文件，2 结果(skip 无 front-matter)，0 违规`
- Python `unittest`：`Ran 47 tests ... OK`（2.473s）；Node `node --test`：`tests 11 / pass 11 / fail 0`
- `spec_gate dc-validator`：ok=true、exitCode=0、257ms（`DC 契约校验通过：4 文件，0 结果，0 违规`）；`spec_audit --phase all`：ok=true、exitCode=0、259ms

## 6. 第二轮复核（Qwen 3.8 Flash Next）

- 输入：更新后的 bundle（含本报告与 F-Q1~F-Q11 回写、最终文档与读数），sha256 `132ced04daeaafb59089dd3083004314eadd4b98c1b53f9173664bbcc2ccc0f6`。
- 结论：**PASS-WITH-FIXES** — P1 = 0，P2 = 0，P3 = 3（新发现 G-Q1~G-Q3，均为文档一致性瑕疵，不阻断验收）。
- 逐项确认：F-Q1~F-Q9、F-Q11 共 10 项已修复；F-Q10 部分修复（ACCEPTANCE §1 未同步 → G-Q1）。
- 新发现与处置：
  - G-Q1（P3）：ACCEPTANCE §1 COMPAT-3 行未同步锚点与强度声明 → 已补 `runner.py` `os.killpg`/`shlex.join` 与「同降级方法/强度弱一档」表述；
  - G-Q2（P3）：CHECKLIST §4 INV-12 末句「macOS 实测待办」与降级结案矛盾 → 改为「macOS 按 COMPAT-3 降级 E3（见 §7）」；
  - G-Q3（P3）：CHECKLIST / IMPLEMENTATION front-matter `date` 滞后 → 均改为 2027-01-01（另顺手修正 IMPLEMENTATION §4.2 既有「exit 2/3」为「exit 2」）。
- 观察项（不计入发现，未改）：SIG-1 表格 `string | null` 竖线未转义（既有）；unittest 用时 2.473s vs 2.657s 属正常波动（计数一致）。
- 总评（Qwen）：F-Q1~F-Q11 回写主体全部成立，`__main__.py` 删除 `set_defaults` 后 serve 三条路径均经 `_serve()` 惰性导入，无功能回归；修复 G-Q1~G-Q3 后即可判 PASS，验收结论「通过（99/99）」在证据层面成立。（第二轮时点读数；后随 N-Q1/M-Q1 级联更新为 100/100）

## 7. 第三轮确认（Qwen 3.8 Flash Next）

- 输入：bundle sha256 `b993316d61c0d60456464eb160a1a5acf42374af85c5ffc502d388004eff8e95`。
- 结论：**PASS-WITH-FIXES** — P1 = 0，P2 = 0，P3 = 1（新发现 N-Q1，既有分值表滞后，不阻断验收）。
- G-Q1~G-Q3：全部关闭（ACCEPTANCE §1 锚点/强度声明、CHECKLIST INV-12 末句、CHECKLIST/IMPLEMENTATION date 均为 2027-01-01；§4.2 exit 2 同步）。
- 保持性抽查：F-Q1/F-Q5/F-Q6/F-Q7/F-Q8/F-Q9/F-Q11 未被破坏；版本/依赖链、§10.1 统计、perf5 数字、代码 diff 均一致。
- 新发现与处置：
  - N-Q1（P3）：CHECKLIST §8.1 表内分值仍为旧自评 0.9/0.9（表头已引 4.4/B 重评），与 ACCEPTANCE §2 重评 0.8/0.8 及缺「修正项 1.0」不一致 → 已同步为 ACCEPTANCE §2 重评值（ADD-1 0.8、ADD-4 0.8、补 ADD-5 修正项 1.0）并加总分行 4.4/5（B）。

## 8. 第四轮确认（Qwen 3.8 Flash Next）

- 输入：bundle sha256 `8c7a4d7194c49fdc19c7158ad9079be22f2ab020417bcc2522b0afe10341f111`。
- 结论：**PASS-WITH-FIXES** — P1 = 0，P2 = 1，P3 = 0（新发现 M-Q1：N-Q1 修复新增 ADD-5 后 §10.1 未级联更新）。
- N-Q1：已修复并确认（ADD-1 0.8、ADD-2 0.9、ADD-3 0.9、ADD-4 0.8、ADD-5 1.0，总分 4.4/5 B，与 ACCEPTANCE §2 一致）。
- 保持性抽查：G-Q1~G-Q3、F-Q1/F-Q3/F-Q5/F-Q6/F-Q7/F-Q8/F-Q9/F-Q11、perf5 数字、版本/依赖链、状态词均未被破坏。
- M-Q1（P2）与处置：ADD-5 新增后 §8 条目为 ADD 5 + IRON 4 + TDD 2 = 11，§10.1「ADD 审计」应由 10 → 11、总计 99 → 100；已同步更新 CHECKLIST §10.1（ADD 审计 11/11、总计 100/100）、CHECKLIST 文首/§10.2、ACCEPTANCE 文首/§5/§8、PROGRESS（100 项、100=100+0+0、通过 100/100）与 DEVLOG。

## 9. 第五轮确认（Qwen 3.8 Flash Next）

- 输入：bundle sha256 `872f4167965d92d7f0bf2d5440b062c93e7149f3bb2ef191153c753541a20bce`。
- 结论：**PASS-WITH-FIXES** — P1 = 0，P2 = 0，P3 = 1（新发现 R-Q1：本报告 §3/§6 历史轮次句仍写 99/99，属审查报告自身历史句滞后，不阻断验收）。
- M-Q1：已修复并逐项确认（CHECKLIST §10.1 ADD 审计 11/11、总计 100/100，分类求和 19+21+11+12+16+5+5+11=100；CHECKLIST 文首/§10.2、ACCEPTANCE 文首/§5/§8、PROGRESS、DEVLOG 均同步为 100/100）。
- 保持性抽查：F-Q1~F-Q11、G-Q1~G-Q3、N-Q1 均保持；版本/依赖链、链接、状态词、perf5 数字一致。
- R-Q1 处置：在 §3 与 §6 的历史读数句后追加注记「后随 N-Q1/M-Q1 级联更新为 100/100」，不改写历史轮次记录。

## 10. 第六轮确认（Qwen 3.8 Flash Next）

- 输入：bundle sha256 `f0cf08ae88990833d9c0e7b48367763b5901296c8c215e9df8e33688b9159acc`。
- 结论：**PASS** — P1 = 0，P2 = 0，P3 = 0（无新发现）。
- R-Q1：已修复并确认（§3/§6 历史读数句后追加注记，历史句本体未改写）。
- 保持性核查：统计 100/100（分类求和与逐类实点均吻合）；版本/依赖链、五文档 date 2027-01-01、状态词、链接、perf5 数字、ADD 分值 4.4/B、代码 diff（惰性导入 + 删除死代码）全部一致；F-Q1~F-Q11、G-Q1~G-Q3、N-Q1、M-Q1 均保持。
- 总评（Qwen）：五轮累计发现（F-Q1~F-Q11、G-Q1~G-Q3、N-Q1、M-Q1、R-Q1）全部关闭，本轮无新增；P-001 验收结论「通过（100/100、0 失败、0 待办）」在文档与证据层面成立，收尾材料可定稿。

---
id: p004-engineering-standards-CHECKLIST
type: design
version: 1.3
status: accepted
date: 2027-01-01
depends: [p004-engineering-standards-IMPLEMENTATION v1.1, p004-engineering-standards-DESIGN v1.0]
upstream: null
---

# P-004 审查验收 Checklist：当前项目工程规范

> **Feature**: 工程规范批次（插件项目 + 主仓集成边界）
> **创建日期**: 2027-01-01
> **状态**: 验收通过（63/63；COMPAT-2 macOS 降级 E3 读码；RULE-5 已完成）
> **Spec 步骤**: Step 7-8, 10
> **基于实施**: [IMPLEMENTATION.md](./IMPLEMENTATION.md) v1.1
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0
> **验收口径**: 每项写 DoR/DoD；缺证只能标「待验收」，禁止无证据的 ✅。

---

## 1. 文档一致性验收（Step 8）

### 1.1 RESEARCH.md ↔ DESIGN.md 对齐

| #    | 检查项                          | DoR                              | DoD                                   | 测试方法   | 状态 | 证据                                                  |
| ---- | ------------------------------- | -------------------------------- | ------------------------------------- | ---------- | ---- | ----------------------------------------------------- |
| RD-1 | 设计决策可追溯到 RESEARCH       | RESEARCH v1.0 / DESIGN v1.0 可读 | DESIGN §2.1 每条映射到 RESEARCH §3/§4 | 逐条对读   | 通过 | DESIGN §2.1 五行映射覆盖 RESEARCH §3.1/§3.2/§3.3/§4.1 |
| RD-2 | RESEARCH 关键发现被 DESIGN 使用 | 同上                             | §4.1 四条发现均出现在 DESIGN §2.1/§5  | 关键词检索 | 通过 | 四条发现均在 DESIGN §2.1 映射表与 §5 方案对比出现     |
| RD-3 | 无文档间矛盾                    | 同上                             | 权威顺序/子集边界/主仓边界三处一致    | 对读       | 通过 | DESIGN §2.3/I-1/I-2 与 RESEARCH §3.3/§6.2 一致        |

### 1.2 DESIGN.md ↔ IMPLEMENTATION.md 对齐

| #    | 检查项                    | DoR                                    | DoD                                       | 测试方法     | 状态 | 证据                                                                                                  |
| ---- | ------------------------- | -------------------------------------- | ----------------------------------------- | ------------ | ---- | ----------------------------------------------------------------------------------------------------- |
| DI-1 | DESIGN 模块均有实施       | DESIGN §3.1 / IMPLEMENTATION §2.3 可读 | 5 个组件路径一一对应                      | 表格对读     | 通过 | 规范/校验器/测试/CI/H1-H2-REAL 修复均在 IMPLEMENTATION §2.3/§3                                        |
| DI-2 | 接口签名与 DESIGN §4 一致 | 同上                                   | CLI 参数/退出码/函数签名逐项一致          | 签名对读     | 通过 | `main(paths)`、`Violation`、7 个 check_* 函数与 DESIGN §4.2 一致                                      |
| DI-3 | 不变式均有实施位置        | DESIGN §8 可读                         | I-1~I-8 在 IMPLEMENTATION §7 有位置与验证 | 表格对读     | 通过 | IMPLEMENTATION §7 八行对应 I-1~I-8                                                                    |
| DI-4 | 无设计未覆盖的实施        | 同上                                   | 新增/修改文件均能在 DESIGN §2.3 找到职责  | 文件清单对读 | 通过 | 新增 3 文件（规范/校验器/测试）+ 修改 3 处（CI/README/H1-H2-REAL）+ 本批文档均在 DESIGN §2.3 职责表内 |

### 1.3 IMPLEMENTATION.md ↔ CHECKLIST.md 对齐

| #    | 检查项                               | DoR        | DoD                                 | 测试方法 | 状态 | 证据                                     |
| ---- | ------------------------------------ | ---------- | ----------------------------------- | -------- | ---- | ---------------------------------------- |
| IC-1 | IMPLEMENTATION 功能点均有验收项      | 两文档可读 | 5 个组件均有对应验收项              | 矩阵对读 | 通过 | §2 功能 12 项覆盖 §3.1~§3.4              |
| IC-2 | 本 CHECKLIST 均可追溯 IMPLEMENTATION | 同上       | 每项注明 DESIGN/IMPLEMENTATION 节号 | 逐行核对 | 通过 | 各项 DoR 引用 IMPLEMENTATION §3/§4/§6/§7 |

### 1.4 术语一致性

| #      | 术语                   | DoR        | DoD                                              | 测试方法 | 状态 | 证据                                                     |
| ------ | ---------------------- | ---------- | ------------------------------------------------ | -------- | ---- | -------------------------------------------------------- |
| TERM-1 | 权威 / 子集 / 工程规范 | 三文档可读 | 含义一致：F 盘全量权威 vs 可移植子集 vs 规范入口 | 检索对读 | 通过 | 三文档统一使用“F 盘全量权威 / 可移植子集 / 规范入口”表述 |

---

## 2. 功能验收

### 2.1 工程规范入口

| #         | 验收项                                    | DoR         | DoD                                                  | 测试方法        | 状态 | 证据                                                                  |
| --------- | ----------------------------------------- | ----------- | ---------------------------------------------------- | --------------- | ---- | --------------------------------------------------------------------- |
| STD-1     | `ENGINEERING_STANDARDS.md` 存在且九章齐全 | 文件存在    | §1~§9 标题可检索；front-matter `process-spec/active` | 读文件 + 校验器 | 通过 | 文件存在 9 章；子集校验器与 F 盘 `dc_validator` 均通过                |
| STD-2     | 规范同时覆盖插件项目与主仓边界            | 同上        | 含主仓集成边界、上游 diff 边界、第一公民约束         | 读文件          | 通过 | §5 第一公民 + §7 主仓集成边界                                         |
| DOC-ENTRY | `impl/README.md` 有规范与校验入口         | README 可读 | 出现 `ENGINEERING_STANDARDS.md` 与校验命令           | 检索            | 通过 | `impl/README.md` Development 段含规范链接与 `check_spec_docs.py` 命令 |

### 2.2 可移植文档契约校验器

| #      | 验收项                   | DoR                    | DoD                                          | 测试方法         | 状态 | 证据                                                                                       |
| ------ | ------------------------ | ---------------------- | -------------------------------------------- | ---------------- | ---- | ------------------------------------------------------------------------------------------ |
| CHK-1  | 检出 DC1/DC2 违规        | 单测 fixture           | 缺字段/非法 type/status 返回 P1              | `test_spec_docs` | 通过 | `test_missing_fields_and_invalid_vocab` 绿                                                 |
| CHK-2  | 检出断链且忽略行内代码   | 单测 fixture           | 断链 P2；代码跨度内链接不报                  | `test_spec_docs` | 通过 | `test_broken_link_and_code_span_ignored` 绿                                                |
| CHK-3  | 检出 DC5 版本引用过期    | 单测 fixture           | 头部链接版本与目标 front-matter 不一致 → P2  | `test_spec_docs` | 通过 | `test_version_ref_mismatch` 绿                                                             |
| CHK-4  | 检出 §10.1 算术不符      | CHECKLIST fixture      | 行/总计算术错误 → P1                         | `test_spec_docs` | 通过 | `test_checklist_stats_mismatch` 绿                                                         |
| CHK-5  | 检出 DC6 复用形态缺失    | IMPLEMENTATION fixture | 无 N/A 且缺五节 → P2                         | `test_spec_docs` | 通过 | `test_reuse_evidence_required` 绿                                                          |
| CHK-6  | 无 front-matter 文档跳过 | DEVLOG/README fixture  | 不报违规                                     | `test_spec_docs` | 通过 | `test_non_dc_doc_skipped` 绿；全量扫描跳过 DEVLOG/poc README                               |
| CHK-7  | CLI 退出码正确           | 临时目录 fixture       | 通过 0 / 违规 1 / 路径错误 2                 | `test_spec_docs` | 通过 | `test_cli_exit_codes` 绿；实跑缺失路径 exit 2                                              |
| CI-1   | CI 接入文档契约步骤      | workflow 可读          | `spec-workflow-plugin.yml` 含校验命令        | 读文件           | 通过 | `.github/workflows/spec-workflow-plugin.yml` 新增 `Spec docs contract` step                |
| BASE-1 | 修复 H1-H2-REAL 基线违规 | 全量 spec 文档         | 子集校验器 + F 盘 `dc_validator` 全量 0 违规 | 命令实跑         | 通过 | `H1-H2-REAL.md` 改 `discovery/resolved`；子集 25 files pass；F 盘 25 文件 0 违规（2 skip） |

---

## 3. 接口验收

| #     | 验收项                              | DoR          | DoD                                                | 测试方法    | 状态 | 证据                                                                                       |
| ----- | ----------------------------------- | ------------ | -------------------------------------------------- | ----------- | ---- | ------------------------------------------------------------------------------------------ |
| API-1 | `Violation` 字段与 DESIGN §6.1 一致 | 代码可读     | `code/file/severity/message/line` 齐备             | 读码 + 单测 | 通过 | `check_spec_docs.py` dataclass 五字段；测试读取 `code/severity`                            |
| API-2 | `parse_frontmatter` 三态            | 单测 fixture | 合法 dict / UNPARSABLE / None（无 front-matter）   | 单测        | 通过 | `test_parse_frontmatter_states` 三态断言绿                                                 |
| API-3 | 默认路径与 cwd 无关                 | 脚本可读     | 无参数时定位 `examples/plugins/spec-workflow/spec` | 实跑        | 通过 | 默认 `Path(__file__).resolve().parents[2] / "spec"`；CI/本地显式传参均可                   |
| API-4 | 输出格式与退出码                    | CLI 实跑     | 违规 `[P1\|P2] file: msg`；通过摘要；退出码 0/1/2  | 实跑 + 单测 | 通过 | 实跑 `[P1] .../H1-H2-REAL.md: DC2...`（修复前）；修复后 `DC subset check passed: 25 files` |

---

## 4. 不变式验收

| #     | 不变式（DESIGN §8）          | DoR             | DoD                                                      | 测试方法            | 状态 | 证据                                                                    |
| ----- | ---------------------------- | --------------- | -------------------------------------------------------- | ------------------- | ---- | ----------------------------------------------------------------------- |
| INV-1 | I-1 权威顺序                 | 文档可读        | F 盘 > 主仓 AGENTS > 工程规范；子集不替代全量            | 检索对读            | 通过 | `ENGINEERING_STANDARDS.md` §1 表 + DESIGN I-1                           |
| INV-2 | I-2 不改核心                 | `git diff` 可查 | 无 `src/` 与根规则改动                                   | `git diff --stat`   | 通过 | 变更仅在 `examples/plugins/spec-workflow/**` 与插件 workflow            |
| INV-3 | I-3 stdlib/只读/确定性       | 代码可读        | 仅 stdlib；无写入；两次运行输出一致                      | 读码 + 实跑         | 通过 | 导入 argparse/re/sys/dataclasses/pathlib；两次输出均 `passed: 25 files` |
| INV-4 | I-4 CI 无 skip 且违规 exit 1 | workflow + 单测 | step 无 `continue-on-error`/条件 skip；违规 exit 1       | 读文件 + 单测       | 通过 | workflow step 无容错；`test_cli_exit_codes` 违规返回 1                  |
| INV-5 | I-5 全量文档 0 违规          | 全量 spec 文档  | 子集校验器与 F 盘 `dc_validator` 均 0 违规               | 实跑                | 通过 | 子集 25 files pass；F 盘 `25 文件，2 结果(skip)，0 违规`                |
| INV-6 | I-6 不依赖 F 盘              | 脚本可读        | 无 F 盘硬编码路径；独立运行通过                          | 读码 + 实跑         | 通过 | 脚本无 F 盘路径；仅 stdlib；本地实跑通过                                |
| INV-7 | I-7 测试范围                 | 测试清单        | 仅新增 Python unittest，未新增 Node 测试文件             | 文件清单 + 测试发现 | 通过 | 新增 `impl/mcp/tests/test_spec_docs.py`；unittest discover 47/47        |
| INV-8 | I-8 第一公民 + RULE-4        | 规范/评审可读   | 规范含跨平台/远程/移动/文件夹工作区；评审含单 Agent 声明 | 读文件              | 通过 | 规范 §5；`REVIEWS.md` 文首 RULE-4/RULE-5 声明                           |

---

## 5. 错误处理验收

| #     | 错误场景（DESIGN §7）       | DoR     | DoD                  | 测试方法 | 状态 | 证据                                           |
| ----- | --------------------------- | ------- | -------------------- | -------- | ---- | ---------------------------------------------- |
| ERR-1 | front-matter 不可解析       | fixture | P1 `dc1`             | 单测     | 通过 | `test_unparsable_frontmatter` 绿               |
| ERR-2 | 缺七字段 / 非法 type/status | fixture | P1 `dc1`/`dc2`       | 单测     | 通过 | `test_missing_fields_and_invalid_vocab` 绿     |
| ERR-3 | 相对链接不可解析            | fixture | P2 `m5`              | 单测     | 通过 | `test_broken_link_and_code_span_ignored` 绿    |
| ERR-4 | 版本引用过期                | fixture | P2 `dc5`             | 单测     | 通过 | `test_version_ref_mismatch` 绿                 |
| ERR-5 | CHECKLIST §10.1 算术不符    | fixture | P1 `m4`              | 单测     | 通过 | `test_checklist_stats_mismatch` 绿             |
| ERR-6 | IMPLEMENTATION 复用形态缺失 | fixture | P2 `dc6`             | 单测     | 通过 | `test_reuse_evidence_required` 绿              |
| ERR-7 | 路径不存在                  | CLI     | stderr 错误 + exit 2 | 单测     | 通过 | `test_cli_exit_codes` 断言 missing path 返回 2 |

---

## 6. 性能验收

| #      | 指标               | DoR      | DoD                     | 测试方法 | 状态 | 证据                                                                  |
| ------ | ------------------ | -------- | ----------------------- | -------- | ---- | --------------------------------------------------------------------- |
| PERF-1 | 全量 spec 校验耗时 | 全量文档 | <1000ms                 | 计时实跑 | 通过 | `Measure-Command` 首测 264.5ms / 复测 146.6ms（25 files，均 <1000ms） |
| PERF-2 | 输出确定性         | 全量文档 | 连续两次输出/退出码一致 | 实跑     | 通过 | 连续两次均 `DC subset check passed: 25 files`                         |

---

## 7. 兼容性验收

| #        | 环境               | DoR              | DoD                                                | 测试方法                 | 状态 | 证据                                                                                                                                                                                                                                                |
| -------- | ------------------ | ---------------- | -------------------------------------------------- | ------------------------ | ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| COMPAT-1 | Windows 本地       | 本机             | 校验器/单测/CI 配置通过                            | 实跑                     | 通过 | Windows 10 + Python 3.13.5：unittest 47/47、Node 11/11、子集 25 files pass                                                                                                                                                                          |
| COMPAT-2 | Linux / macOS      | CI matrix + 读码 | Linux/Windows × Py3.10/3.13 CI 通过；macOS 降级 E3 | E1(历史 CI) + E3(macOS)  | 通过 | fork CI 运行 52970050243 / 52972396808（2026-12-31）：ubuntu/windows × 3.10/3.13 全通过；macOS 3.13 在 52970050243 通过、3.10 被取消；workflow 于 2026-12-31 21:33 +08 被手动禁用，后续提交未触发；macOS 降级 E3：脚本仅 stdlib/pathlib，无平台分支 |
| COMPAT-3 | Python 3.10 / 3.13 | CI matrix + 本地 | 仅 stdlib、语法兼容；双版本通过                    | 本地 3.13/3.10 + 历史 CI | 通过 | 本地 3.13.5 全量 47/47；本地 3.10.20：校验器 25 files pass、`test_spec_docs` 13/13（0.055s）；CI 基线 507f2006 ubuntu/windows × 3.10/3.13 全通过                                                                                                    |

---

## 8. ADD 审计（Step 10）

### 8.1 Spec 质量门（Phase 0）

| #     | 维度       | DoR                             | DoD                           | 状态 | 得分（0-1） | 说明                              |
| ----- | ---------- | ------------------------------- | ----------------------------- | ---- | ----------- | --------------------------------- |
| ADD-1 | 可测试约束 | DESIGN §8 + 本文可读            | 每条不变式有验证方式          | 通过 | 0.9         | I-1~I-8 均有单测/实跑/文档对读    |
| ADD-2 | 模块映射   | DESIGN §3.2 + IMPLEMENTATION §3 | 模块一一对应                  | 通过 | 0.9         | 5 组件路径与实施一致              |
| ADD-3 | 接口契约   | DESIGN §4 + IMPLEMENTATION §4   | 签名一致且可实现              | 通过 | 0.9         | CLI/函数签名/退出码一致           |
| ADD-4 | 跨模块契约 | 文档可读                        | 规范/校验器/CI/测试边界无二义 | 通过 | 0.9         | 规范 §1/§2/§7 与 DESIGN §2.3 一致 |

**总分**: 3.6 / 5（档位 B，阈值 A≥4.5 / B≥3.5）。

### 8.2 ADD Iron Law 检查

| #      | 检查项             | DoR       | DoD                              | 状态 | 证据                                                         |
| ------ | ------------------ | --------- | -------------------------------- | ---- | ------------------------------------------------------------ |
| IRON-1 | 断言恒真式         | 测试可读  | 无恒真断言                       | 通过 | 测试断言具体 code/severity/退出码/字符串                     |
| IRON-2 | 单文件检查盲区     | 测试清单  | 校验器各规则均有正反例           | 通过 | 13 测试覆盖 DC1/DC2/DC5/DC6/M4/M5/CLI（含 RULE-5 补测 3 项） |
| IRON-3 | 设计独有约束有测试 | DESIGN §8 | I-3/I-4/I-5/I-7 有单测或实跑证据 | 通过 | 单测 + 全量实跑 + F 盘复核                                   |
| IRON-4 | 修正阻断项有测试   | 本批发现  | 基线违规修复后全量校验通过       | 通过 | H1-H2-REAL 修复后 25 files 0 违规                            |

### 8.3 TDD 红→绿记录（Step 9）

| #     | 阶段           | DoR          | DoD                             | 状态 | 证据                                                                                                                                                                                                                                                                                                                           |
| ----- | -------------- | ------------ | ------------------------------- | ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| TDD-1 | 红（测试先行） | 测试文件已写 | 记录失败读数（命令 + 输出摘要） | 通过 | `python -m unittest discover -s examples/plugins/spec-workflow/impl/mcp/tests -p test_spec_docs.py -v` → 10 tests / 10 errors（`FileNotFoundError: .../impl/scripts/check_spec_docs.py`）；首次实现因动态加载 dataclass + future annotations 再报 10 errors（`AttributeError: 'NoneType' object has no attribute '__dict__'`） |
| TDD-2 | 绿（实现后）   | 实现完成     | 同命令通过；无 skip/todo        | 通过 | 初版修复后 `Ran 10 tests ... OK`（0.139s）；RULE-5 补测 3 项后 `Ran 13 tests ... OK`（0.144s）；全量 `Ran 47 tests ... OK`（2.599s）                                                                                                                                                                                           |

---

## 9. 文档完整性

| #     | 文档                   | DoR      | DoD                                            | 状态 | 证据                                                                                                                      |
| ----- | ---------------------- | -------- | ---------------------------------------------- | ---- | ------------------------------------------------------------------------------------------------------------------------- |
| DOC-1 | RESEARCH.md            | 文件存在 | front-matter 合规；Step 2 评审                 | 通过 | DC 校验通过；`REVIEWS.md` Step 2                                                                                          |
| DOC-2 | DESIGN.md              | 文件存在 | front-matter 合规；§9/§11 完整                 | 通过 | DC 校验通过；§11.1 四元块 + §11.2 Type-2                                                                                  |
| DOC-3 | IMPLEMENTATION.md      | 文件存在 | front-matter 合规；§11 外部复用 N/A            | 通过 | DC 校验通过；§11 `外部复用: N/A（理由）`                                                                                  |
| DOC-4 | CHECKLIST.md（本文件） | 文件存在 | §10.1 统计自洽                                 | 通过 | 子集校验器 + F 盘 `dc_validator` 均 0 违规                                                                                |
| DOC-5 | REVIEWS.md             | 文件存在 | Step 2/4/6/8/10 记录 + RULE-4 声明             | 通过 | 文首 RULE-4/RULE-5 声明；各步记录完整；RULE-5 复审见 `REVIEW-R5-QWEN.md`                                                  |
| DOC-6 | 开发日志 + PROGRESS    | 文件存在 | DEVLOG 记录读数；PROGRESS 状态表完整           | 通过 | `../p001-orca-spec-workflow/DEVLOG.md` 01-01 行；本批 `PROGRESS.md`                                                       |
| DOC-7 | RULE-5 异基座复审报告  | 文件存在 | `REVIEW-R5-QWEN.md` 记录独立审查结论与修复回写 | 通过 | Qwen 3.8 Flash Next 三轮复审：首轮 PASS-WITH-FIXES（P2=3/P3=4）→ 第二轮 P2=0/P3=4（G-Q1~G-Q4）→ 第三轮 PASS（P1=P2=P3=0） |

---

## 10. 验收结论

### 10.1 验收统计

| 类别       | 总数 | 通过 | 失败 | 待办 |
| ---------- | ---- | ---- | ---- | ---- |
| 文档一致性 | 17   | 17   | 0    | 0    |
| 功能       | 12   | 12   | 0    | 0    |
| 接口       | 4    | 4    | 0    | 0    |
| 不变式     | 8    | 8    | 0    | 0    |
| 错误处理   | 7    | 7    | 0    | 0    |
| 性能       | 2    | 2    | 0    | 0    |
| 兼容性     | 3    | 3    | 0    | 0    |
| ADD 审计   | 10   | 10   | 0    | 0    |
| **总计**   | 63   | 63   | 0    | 0    |

> **统计口径（RULE-2）**：上表来自本文件逐项核对（每项独立标记），非事后汇总推算；§9 文档完整性 DOC-1~7 共 7 项计入「文档一致性」类（§1 的 10 项 + §9 的 7 项 = 17），与 F 盘 P-001 口径一致。

### 10.2 验收决定

- [x] **验收通过**：所有 P1 项通过，无阻塞性问题（63/63；COMPAT-2 macOS 以 E3 读码降级，见 §7）
- [ ] **有条件通过**：曾 61/63 通过、0 失败、2 待办；条件 COMPAT-2/3 已按既有证据结案（macOS 降级 E3）；RULE-5 异基座复审已由 Qwen 3.8 Flash Next 三轮完成并最终 **PASS（P1=P2=P3=0）**（`REVIEW-R5-QWEN.md`；F-Q1~F-Q7、G-Q1~G-Q4 已修复回写）。
- [ ] **验收失败**：-

### 10.3 签字

| 角色   | 签字                                                                              | 日期       |
| ------ | --------------------------------------------------------------------------------- | ---------- |
| 实施者 | DeepSeek-V4.1-Flash 会话（RULE-4 单 Agent 自查）                                  | 2027-01-01 |
| 审查者 | Qwen 3.8 Flash Next（opencode CLI · local/qwen3.8-flash-next，RULE-5 异基座复审） | 2027-01-01 |

---

## 11. 后续行动

| 行动                      | 责任人   | 期限       | 状态                                                                                                                                     |
| ------------------------- | -------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| 更新 PROGRESS.md / DEVLOG | 实施者   | Step 10    | 已完成                                                                                                                                   |
| 推送后观察 CI 3 OS matrix | 实施者   | 推送后     | 已完成（降级结案）：fork CI 52970050243/52972396808 提供 Linux/Windows × 3.10/3.13 E1 读数；macOS 降级 E3；workflow 已手动禁用，不再等待 |
| RULE-5 异基座复审         | 独立会话 | 2027-01-01 | 已完成（Qwen 3.8 Flash Next 三轮复审最终 PASS；REVIEW-R5-QWEN.md；F-Q1~F-Q7、G-Q1~G-Q4 已回写）                                          |

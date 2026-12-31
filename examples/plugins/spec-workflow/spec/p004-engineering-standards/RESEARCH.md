---
id: p004-engineering-standards-RESEARCH
type: design
version: 1.0
status: verified
date: 2027-01-01
depends: 'SPEC-PROCESS v1.8.2, p001-orca-spec-workflow-RESEARCH v0.6, p003-task-collaboration-RESEARCH v1.6'
upstream: null
---

# P-004 调研：当前项目工程规范（Spec Workflow 合规 + 主仓集成）

> **Feature**: 工程规范批次（覆盖 `examples/plugins/spec-workflow` 插件项目与 `D:\orca-main` 主仓集成）
> **创建日期**: 2027-01-01
> **状态**: verified（Step 1-2 调研与 Review；RULE-5 复审已回写）
> **Spec 步骤**: Step 1-2
> **批次判档**: T1 完整管线（新增工程规范契约、机械校验脚本与 CI 接入；触及契约/门禁面）
> **规范权威**: `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2 + `D:\orca-main\AGENTS.md` + `docs/STYLEGUIDE.md`

---

## 0. 批前定义

| 项       | 内容                                                                                                                              |
| -------- | --------------------------------------------------------------------------------------------------------------------------------- |
| 批次对象 | 插件项目 `examples/plugins/spec-workflow/` 与主仓 `D:\orca-main` 的集成边界                                                       |
| 核心目标 | 把 F 盘 Spec Workflow 的工程规范落成**单一规范文档 + 可移植机械校验 + CI 门禁**，并修复现存文档契约基线违规                       |
| 非目标   | 不改 Orca 核心 `src/`；不复制 F 盘整套 1028 行校验器；不重写 P-001~P-003 历史文档（只修基线违规）                                 |
| 真值源   | F 盘 `SPEC_PROCESS.md` / `dc_validator.py` / 模板；主仓 `AGENTS.md`、`package.json`、`.github/workflows/spec-workflow-plugin.yml` |

---

## 1. 调研目标

**核心问题**：

1. F 盘 Spec Workflow 对工程批次（T1/T3、四文档、DC1-DC6、RULE-1~6、证据 E1-E5、TDD、外部复用）的硬约束是什么，当前项目哪些已满足、哪些缺失？
2. 主仓 `D:\orca-main` 的既有工程规范（AGENTS.md、STYLEGUIDE、check:changed、lint/format、CI、TEST_RUNNERS）与 F 盘规范的衔接边界是什么，如何在不污染上游 diff 的前提下覆盖两者？
3. 如何用**零外部依赖、可在 CI 运行**的方式机械校验插件项目的 Spec 文档契约，并避免与 F 盘 `dc_validator.py` 双真值漂移？

---

## 2. 调研方法

### 2.1 使用的工具与来源

| 工具/通道                  | 用途                            | 查询/路径                                                                                                                                              |
| -------------------------- | ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Read / Grep（T1 仓内文件） | 读取 F 盘规范宪法、模板、校验器 | `F:\Spec_Workflow\SPEC_PROCESS.md`、`spec/templates/*.md`、`scripts/dc_validator.py`                                                                   |
| Read（T1 仓内文件）        | 读取主仓工程规则与 CI           | `D:\orca-main\AGENTS.md`、`package.json`、`.github/workflows/spec-workflow-plugin.yml`、`config/scripts/ci/unit-selection/check-test-file-runners.mjs` |
| RunCommand（E1）           | 现有校验基线读数                | `python -m unittest discover`、`node --test`、`dc_validator --check-all`、`corepack pnpm check:changed`                                                |
| Read（T1 仓内文件）        | 读取既有批次文档与本地规范      | `spec/p001-orca-spec-workflow/*.md`、`p002-rolldown-oom/RESEARCH.md`、`p003-task-collaboration/RESEARCH.md`                                            |

> 降级链：本批结论全部来自本机 T1 文件与可重放命令，无需外部网络检索（无外部文献断言）。

### 2.2 调研范围

- **时间范围**：当前工作树 `8170ddda`（P-003 v1.6 / g4 评估后）。
- **领域**：Spec Workflow 工程流程规范、文档契约、CI/测试/格式门禁、主仓集成边界。
- **排除**：不调研 Orca 上游新版本、不改核心代码、不做外部依赖替换评估。

---

## 3. 调研发现

### 3.1 F 盘规范硬约束（T1 源码/文档）

| 约束              | 事实                                                                                       | 来源（T1）                                          |
| ----------------- | ------------------------------------------------------------------------------------------ | --------------------------------------------------- |
| 10 步流程与四文档 | Step 1-2 RESEARCH、3-4 DESIGN、5-6 IMPLEMENTATION、7-8 CHECKLIST、9 TDD、10 验收           | `F:\Spec_Workflow\SPEC_PROCESS.md` §10 步 Spec 流程 |
| 批次档位          | T1 完整管线需四文档 + 8 道 Review + 三校验器 + 测试 + 门禁链；T3 轻批仅 session + PROGRESS | `SPEC_PROCESS.md` §批次档位与裁剪理由               |
| RULE-1~6          | 时序独立 / 统计溯源 / 环境确定性 / 单 Agent 自查声明 / 异质性 / 证据绑定                   | `SPEC_PROCESS.md` §Review 独立性规则                |
| 证据 E1-E5        | E1 可重放命令、E2 半自动、E3 读码、E4 推断、E5 未执行；E5 禁止出现在结论                   | `SPEC_PROCESS.md` §取证矩阵                         |
| 文档契约          | DC1 七字段、DC2 词表、DC5 版本引用、DC6 复用证据；M4 §10.1 算术、M5 链接                   | `F:\Spec_Workflow\scripts\dc_validator.py`          |
| TDD 双要素        | 先写失败测试（红）+ 定向测试上下文（正例/边界），记录红→绿读数                             | `SPEC_PROCESS.md` §实施阶段：TDD 双要素             |
| 外部复用 §11      | 有外部复用写五节；否则写 `外部复用: N/A（理由）`                                           | `SPEC_PROCESS.md` §实施阶段：外部复用与上游锚点     |
| 状态载体同步      | 状态/front-matter 与 PROGRESS/视图行同批同步                                               | `F:\Spec_Workflow\AGENTS.md` §禁止事项              |

### 3.2 当前项目现状与缺口（E1/E3）

| 项            | 现状                                                                                                                                                                                 | 缺口                                                                         |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------- |
| 插件文档契约  | 7 份核心文档经 `dc_validator --check-all` 0 违规；但扫描 `spec/**/*.md` 全量时 `p001-orca-spec-workflow/H1-H2-REAL.md` 报 P1（`type: evidence` 不在词表、`status: verified` 不匹配） | 基线违规未修；CI 未校验文档契约                                              |
| 四文档管线    | P-001 完整 T1；P-002/P-003 为诊断轻批（T3 口径）                                                                                                                                     | P-004 需按 T1 补齐四文档 + 评审 + 验收 + PROGRESS                            |
| 测试          | Python `unittest` 34/34、Node `node --test` 11/11 通过；CI matrix 3 OS × Py3.10/3.13 + Node 20                                                                                       | 文档契约无机械测试/CI 步骤                                                   |
| 格式/静态检查 | 主仓 `check:changed` 含 oxfmt/oxlint/typecheck/unit/test runners，提交前通过                                                                                                         | 插件独立 CI 不跑文档契约；新测试文件需登记 `TEST_RUNNERS`（`8ae9d7bc` 先例） |
| 规范文档      | 规则散落于 `AGENTS.md`、F 盘 `SPEC_PROCESS.md`、P-001 各文档                                                                                                                         | 缺少插件项目单一《工程规范》入口与主仓集成边界说明                           |
| 主仓边界      | 上游差异仅限 `examples/plugins/spec-workflow/**` + 插件 workflow（P-002 §7.1 记录 75 files 新增）                                                                                    | 工程规范落地不得新增核心 `src/` 改动，不扩大上游冲突面                       |

**A 类断言（T1 可核）**：

- A-1：`F:\Spec_Workflow\scripts\dc_validator.py` 当前 1028 行、仅 stdlib，含 DC1/DC2/DC5/DC6 + M4/M5 检查（E1 读码/行数）。
- A-2：主仓 `spec-workflow-plugin.yml` 仅执行 pip install + Python unittest + Node worker test，未包含文档契约步骤（E1 读文件）。
- A-3：对 `spec/**/*.md` 全量运行 F 盘 `dc_validator --check-all` 当前报 1 个 P1（`H1-H2-REAL.md` DC2 非法 type）并 skip 2 个无 front-matter 文件（E1 实跑）。
- A-4：`TEST_RUNNERS` 已登记 `examples/plugins/spec-workflow/impl/plugin/test/**/*.test.mjs` 的 `node --test` runner；新增 Python 测试由现有 unittest discover 自动收集（E1 读文件 + 现有 CI 命令）。

### 3.3 主仓与 F 盘规范的关系

- 主仓 `AGENTS.md` 是 Orca 上游工程规则的权威入口（测试节制、后台启动、禁止 raw tsc/vitest、check:changed、STYLEGUIDE）；本批不得改写或削弱。
- F 盘 `SPEC_PROCESS.md` 是**流程与文档契约**权威；插件项目通过批次四文档 + DC 契约 + 证据矩阵执行。
- 两者交集：质量门（lint/format/test/check:changed/CI）+ 证据可重放 + 不破坏跨平台/远程/移动/文件夹工作区第一公民约束。
- 结论：工程规范采用**双层映射**——F 盘流程契约 + 主仓工程门禁；插件项目内提供单一《ENGINEERING_STANDARDS.md》索引，避免复制两套规则正文。

---

## 4. 综合分析

### 4.1 关键发现总结

1. **规则齐全但落点分散**：F 盘规范、主仓 AGENTS、插件 P-001 文档各自成文，缺少面向当前项目的单一工程规范入口（置信度 ★★★★★，E1 读文件）。
2. **文档契约无 CI 兜底**：F 盘 `dc_validator` 仅本机 F 盘可用；插件 CI 不校验文档契约，导致 `H1-H2-REAL.md` 基线违规长期存在（置信度 ★★★★★，E1 实跑）。
3. **可移植子集可行**：只需 stdlib 实现 DC1/DC2 + M4 §10.1 算术 + M5 链接 + DC5 头部版本引用 + DC6 外部复用形态，即可在 CI 零依赖运行；F 盘校验器仍是全量权威（置信度 ★★★★☆，E3 读码）。
4. **主仓集成应最小化**：只改 `examples/plugins/spec-workflow/**` 与 `.github/workflows/spec-workflow-plugin.yml`，不触碰 `src/` 与根规则文档（置信度 ★★★★★，E1 对照上游差异边界）。

### 4.2 技术 landscape（既有方案）

| 方案                                  | 说明                           | 局限                                         |
| ------------------------------------- | ------------------------------ | -------------------------------------------- |
| 仅调用 F 盘 `dc_validator.py`         | 全量规则、单一实现             | CI/其他机器无 F 盘路径；不可移植             |
| 复制 F 盘 1028 行校验器进仓库         | 完全一致                       | 双副本维护、上游同步成本高、超出插件边界     |
| 本批方案：可移植子集校验器 + F 盘权威 | CI 跑子集；本机用 F 盘全量复核 | 子集不覆盖 DC3/DC4/R7 全量，需在文档声明边界 |
| 只写规范文档、不做机械校验            | 成本低                         | 无法阻止回归（H1-H2-REAL 即先例）            |

### 4.3 研究空白（本批填补）

- 当前项目缺少“工程规范单一入口 + 可移植文档契约门禁 + 基线违规修复”的组合；本批补齐。

---

## 5. 幻觉抑制审查（Step 2 Review）

### 5.1 来源验证

| 引用                | 位置/ID                                      | 验证方式                      | 状态                     |
| ------------------- | -------------------------------------------- | ----------------------------- | ------------------------ |
| SPEC_PROCESS v1.8.2 | `F:\Spec_Workflow\SPEC_PROCESS.md`           | 本地读取 front-matter 与章节  | ✅ 已验证（T1 本地文件） |
| 模板 6 份           | `F:\Spec_Workflow\spec\templates\*.md`       | 本地目录与内容读取            | ✅ 已验证（T1 本地文件） |
| dc_validator        | `F:\Spec_Workflow\scripts\dc_validator.py`   | 本地读取 + 实跑 `--check-all` | ✅ 已验证（T1 本地文件） |
| 插件 CI             | `.github/workflows/spec-workflow-plugin.yml` | 本地读取                      | ✅ 已验证（T1 本地文件） |
| 主仓规则            | `D:\orca-main\AGENTS.md`、`package.json`     | 本地读取                      | ✅ 已验证（T1 本地文件） |
| 现有测试读数        | Python 34/34、Node 11/11                     | 本机实跑（E1）                | ✅ 已验证                |

> 无外部文献/URL 引用，无需外部解析器；本批不使用 T2/T3/T4 来源。

### 5.2 技术声明验证

| 声明                                                         | 来源                              | 验证状态                                             |
| ------------------------------------------------------------ | --------------------------------- | ---------------------------------------------------- |
| F 盘校验器仅 stdlib、可在任意 Python 3.10+ 运行              | `dc_validator.py` 顶部导入        | ✅ 读码确认（import argparse/os/re/sys/dataclasses） |
| 插件 CI 未含文档契约步骤                                     | `spec-workflow-plugin.yml` L24-37 | ✅ 读码确认                                          |
| 全量 spec md 存在 1 个 DC2 P1                                | 本机实跑输出                      | ✅ E1 已复现                                         |
| `check:changed` 含 format/oxlint/typecheck/unit/test runners | `check-changed.mjs`               | ✅ 读码确认                                          |

### 5.3 待修正项

- [x] 无未验证外部引用。
- [ ] Step 2 自查发现：需在 DESIGN 明确“子集校验器不替代 F 盘全量权威”的边界（已登记待 DESIGN 回写）。

---

## 6. 对设计的输入

### 6.1 可用技术方案

1. 新增 `impl/scripts/check_spec_docs.py`（Python stdlib，可移植子集校验器）+ `impl/mcp/tests/test_spec_docs.py`（unittest 覆盖正反例）。
2. 新增 `examples/plugins/spec-workflow/ENGINEERING_STANDARDS.md`（单一工程规范入口，覆盖插件项目 + 主仓集成边界）。
3. 更新 `.github/workflows/spec-workflow-plugin.yml` 增加文档契约步骤；修复 `H1-H2-REAL.md` 基线违规。
4. 在 `impl/README.md` 增加工程规范入口链接。

### 6.2 关键约束

- 不改 Orca 核心 `src/`；不改主仓根规则；不引入第三方依赖。
- 校验器必须确定性、只读、跨平台（Windows/POSIX 路径），无网络。
- 遵循 Orca AGENTS 测试节制：新测试仅覆盖文档契约解析器（正例/反例），并在既有 Python unittest 发现路径内。
- 遵循 F 盘 RULE-4：单 Agent 自查需明确声明；RULE-5 异基座复审未执行需诚实标注。

### 6.3 风险

| 风险                  | 说明                                                               | 缓解                                                                          |
| --------------------- | ------------------------------------------------------------------ | ----------------------------------------------------------------------------- |
| 子集与 F 盘校验器漂移 | 两套规则可能不一致                                                 | 规则常量注明来源；本机用 F 盘 `dc_validator` 复核四文档；规范文档写明权威顺序 |
| 误报阻断旧文档        | 旧批次存在历史引用/无 frontmatter 文件                             | 校验器仅检查有 frontmatter 的 DC 文档；排除模板/占位符；基线违规单独修复      |
| 测试文件登记          | 新增 Node 测试需登记 TEST_RUNNERS；本批选 Python unittest 自动收集 | 仅新增 `impl/mcp/tests/test_spec_docs.py`，复用现有 CI discover               |
| 上游冲突              | 主仓新增文件可能扩大 upstream diff                                 | 新增仅限 `examples/plugins/spec-workflow/**` + 插件 workflow 步骤             |

### 6.4 未决项登记（四元块）

- **U-1 子集校验器覆盖范围**
  - **判据**：四文档 + 插件全部 DC 文档通过子集校验且 F 盘 `dc_validator` 0 违规；子集边界在规范文档列明
  - **触发条件**：F 盘 `dc_validator.py` 新增/修改 DC 规则时重审
  - **当前倾向**：覆盖 DC1/DC2 + DC5 头部版本引用 + DC6 形态 + M4 §10.1 算术 + M5 链接
  - **证据等级**：E1（本批实跑）

- **U-2 RULE-5 异基座复审**
  - **判据**：由不同模型家族的第二会话完成独立复审并签字
  - **触发条件**：有可用异基座会话或用户要求强制异基座复审时
  - **当前倾向**：本批仅做 RULE-4 单 Agent 自查并如实标注，不声称满足 RULE-5
  - **证据等级**：E5（未执行，列入未覆盖项）

---

## 7. 参考来源

1. `F:\Spec_Workflow\SPEC_PROCESS.md` v1.8.2
2. `F:\Spec_Workflow\scripts\dc_validator.py`
3. `F:\Spec_Workflow\spec\templates\{RESEARCH,DESIGN,IMPLEMENTATION,CHECKLIST}_TEMPLATE.md`
4. `D:\orca-main\AGENTS.md`、`docs\STYLEGUIDE.md`、`package.json`
5. `D:\orca-main\.github\workflows\spec-workflow-plugin.yml`
6. `D:\orca-main\examples\plugins\spec-workflow\spec\p001-orca-spec-workflow\*`
7. `D:\orca-main\examples\plugins\spec-workflow\spec\p002-rolldown-oom\RESEARCH.md`
8. `D:\orca-main\examples\plugins\spec-workflow\spec\p003-task-collaboration\RESEARCH.md`

---

**Review 签字**: _________ 日期: _________

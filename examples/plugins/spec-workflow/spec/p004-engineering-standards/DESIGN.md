---
id: p004-engineering-standards-DESIGN
type: design
version: 1.0
status: verified
date: 2027-01-01
depends: [p004-engineering-standards-RESEARCH v1.0, SPEC-PROCESS v1.8.2]
upstream: null
---

# P-004 设计：当前项目工程规范（规范入口 + 可移植文档契约门禁）

> **Feature**: 工程规范批次（覆盖 `examples/plugins/spec-workflow` 与 `D:\orca-main` 集成边界）
> **创建日期**: 2027-01-01
> **状态**: verified（Step 3-4 完成；RULE-5 复审已回写）
> **Spec 步骤**: Step 3-4
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.0

---

## 1. 设计目标

1. 为当前项目建立**单一工程规范入口**（`examples/plugins/spec-workflow/ENGINEERING_STANDARDS.md`），明确 F 盘 `SPEC_PROCESS.md`、主仓 `AGENTS.md` 与插件项目规则之间的权威顺序与落点。
2. 提供**零外部依赖、可移植**的 Spec 文档契约校验器（`impl/scripts/check_spec_docs.py`），覆盖 DC1/DC2、M4 §10.1、M5 链接、DC5 头部版本引用、DC6 复用形态，并接入插件 CI。
3. 修复现存基线违规（`p001-orca-spec-workflow/H1-H2-REAL.md` 的 DC2 type/status），使全量 `spec/**/*.md` 通过可移植校验器与 F 盘 `dc_validator --check-all`。
4. 保持主仓集成边界：不修改 `src/`、不修改根规则文档，仅新增/更新 `examples/plugins/spec-workflow/**` 与 `.github/workflows/spec-workflow-plugin.yml`。

---

## 2. 设计依据

### 2.1 调研结论

| 调研发现                                  | 设计决策                                                         | 引用                    |
| ----------------------------------------- | ---------------------------------------------------------------- | ----------------------- |
| F 盘规则齐全但落点分散                    | 新增单一 `ENGINEERING_STANDARDS.md` 做索引与映射，不复制规则全文 | RESEARCH §3.1/§3.3/§4.1 |
| 插件 CI 无文档契约校验，基线存在 1 个 P1  | 新增可移植校验脚本 + CI step + 修复 H1-H2-REAL                   | RESEARCH §3.2 A-2/A-3   |
| F 盘 `dc_validator.py` 1028 行且仅 stdlib | 不复制全量；实现可移植子集并声明 F 盘为全量权威                  | RESEARCH §3.2 A-1/§4.2  |
| 主仓上游差异边界需保持                    | 仅改插件目录 + 插件 workflow 步骤                                | RESEARCH §3.2/§3.3      |
| Orca AGENTS 测试节制                      | 仅新增文档契约解析器正反例测试，复用 Python unittest discover    | RESEARCH §3.2 A-4/§6.2  |

### 2.2 相关 ADR

| ADR                                                               | 关系                                                                     |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------ |
| `F:\Spec_Workflow\adr\ADR-0010-lazy-loading-architecture-gate.md` | 懒加载/架构门禁；本批新增校验器为按需 CLI/CI 工具，不被插件运行时 import |
| `F:\Spec_Workflow\adr\ADR-0007-unified-document-contract.md`      | DC1-DC6 文档契约权威；本批子集规则对齐其词表与判据                       |
| `F:\Spec_Workflow\adr\ADR-0012`                                   | E1 可复算变体（复算协议 + 固定环境 + 内容锚）；本批证据矩阵遵循          |

**ADR-0010 三问（新增面：`impl/scripts/check_spec_docs.py`、`ENGINEERING_STANDARDS.md`、CI step）**：

1. **放哪层**：Layer-1（仓内工程工具 + 文档）；不进入 Orca 核心，不被插件 worker/MCP 运行时加载。
2. **激活条件**：CI `spec-workflow-plugin.yml` 的文档契约步骤或开发者手动执行 CLI 时激活；未执行时零副作用。
3. **未激活副作用 = 0**：脚本不 import 插件包、不写文件、不联网；不改变 MCP/worker 行为与 Spec 真值源；文档不参与运行时。

判定：三问通过。

### 2.3 职责边界

| 组件                                         | 负责                                                         | 不负责                                         |
| -------------------------------------------- | ------------------------------------------------------------ | ---------------------------------------------- |
| `ENGINEERING_STANDARDS.md`                   | 规范单一入口：权威层级、批次/文档/代码/测试/CI/提交/主仓边界 | 不复制 F 盘规则全文；不定义运行时行为          |
| `check_spec_docs.py`                         | 可移植文档契约子集校验（只读、确定性、stdlib）               | 不替代 F 盘 `dc_validator.py` 全量；不改写文档 |
| `test_spec_docs.py`                          | 校验器正例/反例单测（TDD 红→绿）                             | 不测试插件运行时/MCP/worker                    |
| `.github/workflows/spec-workflow-plugin.yml` | CI 执行文档契约步骤                                          | 不改主仓其他 workflow                          |
| `p001/H1-H2-REAL.md`                         | 修复 DC2 type/status 基线违规                                | 不改其证据内容/结论                            |
| `impl/README.md`                             | 增加工程规范入口指针                                         | 不重写安装/用法                                |

---

## 3. 架构设计

### 3.1 整体架构

```text
examples/plugins/spec-workflow/
├── ENGINEERING_STANDARDS.md         # 单一工程规范入口（新）
├── impl/
│   ├── scripts/check_spec_docs.py   # 可移植文档契约校验器（新，stdlib CLI）
│   ├── mcp/tests/test_spec_docs.py  # 校验器正反例单测（新）
│   └── README.md                    # 增加规范/校验入口
└── spec/
    ├── p001-orca-spec-workflow/H1-H2-REAL.md  # 修复 DC2 type/status
    └── p004-engineering-standards/            # 本批四文档 + 评审/验收/进度
```

外部权威：`F:\Spec_Workflow\SPEC_PROCESS.md`、`F:\Spec_Workflow\scripts\dc_validator.py`（本机全量复核；CI 不依赖 F 盘）。

### 3.2 数据流

1. 开发者/CI 运行 `python examples/plugins/spec-workflow/impl/scripts/check_spec_docs.py [paths...]`。
2. 脚本遍历给定路径（默认 `examples/plugins/spec-workflow/spec`）：文件或目录下的 `*.md`；跳过 `spec/templates/` 与无 front-matter 文档（与 F 盘 `dc_validator` 语义一致）。
3. 对每份 DC 文档执行五类检查：front-matter（DC1/DC2）、链接（M5）、头部版本引用（DC5）、CHECKLIST §10.1 算术（M4）、IMPLEMENTATION 复用形态（DC6）。
4. 输出违规列表；有 P1/P2 违规时 exit 1，否则 exit 0；用法/IO 错误 exit 2。
5. CI 在 Python/Node 测试之前或之后执行该命令；任何违规阻断 workflow。

### 3.3 控制流

- 纯函数式检查：`check_document(path, root) -> list[Violation]`，无全局状态、无写入。
- 目录扫描按路径排序，保证输出确定性。
- 检查顺序固定：frontmatter → links → version_refs → checklist_stats → reuse_evidence。

---

## 4. 接口定义

### 4.1 CLI

```text
python examples/plugins/spec-workflow/impl/scripts/check_spec_docs.py [PATH ...]
```

- 无参数：默认检查脚本定位的 `../../spec`（`examples/plugins/spec-workflow/spec`）。
- 参数可为文件或目录；目录递归 `*.md`（跳过 `__pycache__`、`templates` 目录）。
- stdout 输出每条违规：`[P1|P2] <file>: <message>` 或通过摘要 `DC subset check passed: N files`；stderr 输出用法/IO 错误。
- 退出码：0 通过；1 存在违规；2 用法或读取错误。

### 4.2 模块接口签名

```python
@dataclass(frozen=True)
class Violation:
    code: str          # "dc1" | "dc2" | "dc5" | "dc6" | "m4" | "m5"
    file: str
    severity: str      # "P1" | "P2"
    message: str
    line: int | None = None

def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, int | None]: ...
def check_frontmatter(file: str, text: str) -> list[Violation]: ...
def check_links(file: str, text: str, base_dir: Path) -> list[Violation]: ...
def check_version_refs(file: str, text: str, base_dir: Path) -> list[Violation]: ...
def check_checklist_stats(file: str, text: str, fm: dict[str, str]) -> list[Violation]: ...
def check_reuse_evidence(file: str, text: str, fm: dict[str, str]) -> list[Violation]: ...
def check_document(path: Path, root: Path) -> list[Violation]: ...
def check_paths(paths: list[Path], root: Path | None = None) -> tuple[int, list[Violation]]: ...
def main(argv: list[str] | None = None) -> int: ...
```

### 4.3 规范文档接口

`ENGINEERING_STANDARDS.md` 固定章节：§1 权威层级、§2 批次与文档契约、§3 代码/测试/格式门禁、§4 证据与验收、§5 跨平台/远程/移动/文件夹工作区、§6 提交与发布、§7 主仓集成边界、§8 命令清单、§9 违规处置。

---

## 5. 替代方案

### 5.1 方案 A：只写规范文档，不做机械校验（否决）

- 描述：新增 `ENGINEERING_STANDARDS.md`，靠人工遵守。
- 缺点：无法阻止回归；`H1-H2-REAL.md` 违规长期存在即反例。
- 否决理由：违反 F 盘「机械可核优先」；代价：CI 无文档质量门。

### 5.2 方案 B：复制 F 盘 `dc_validator.py` 全量进仓库（否决）

- 描述：把 1028 行校验器复制到 `impl/scripts/`。
- 优点：规则完全一致。
- 缺点：双副本同步成本、上游改动需手工合并、超出插件目录职责。
- 否决理由：违反单一真值源与最小改动；代价：维护两份校验逻辑。

### 5.3 方案 C：CI 直接调用 F 盘路径（否决）

- 描述：CI step 执行 `python F:\Spec_Workflow\scripts\dc_validator.py`。
- 缺点：GitHub Actions/其他机器无 F 盘；只能本机使用。
- 否决理由：不可移植；代价：CI 门禁失效或条件 skip（违反 RULE-3）。

### 5.4 方案 D：可移植子集校验器 + F 盘全量权威（选择）

- 描述：stdlib 子集校验器进仓库并接入 CI；本机提交前仍用 F 盘 `dc_validator --check-all` 复核。
- 优点：CI 零依赖可移植；规则子集与 F 盘词表/判据对齐；改动面小。
- 缺点：子集不覆盖 DC3/DC4/R7 全量（已在规范文档与 U-1 声明边界）。
- 选择理由：满足 CI 门禁与最小改动，同时保留 F 盘全量权威。

---

## 6. 数据结构

### 6.1 Violation

```python
@dataclass(frozen=True)
class Violation:
    code: str
    file: str
    severity: str
    message: str
    line: int | None = None
```

### 6.2 子集规则常量（与 F 盘 `dc_validator.py` 对齐）

- `REQUIRED_FIELDS = ("id", "type", "version", "status", "date", "depends", "upstream")`
- `TYPE_VOCAB` / `CHECKLIST_STATUS_VOCAB` 逐字对齐 F 盘 `dc_validator.py` L30-42。
- `CL_CATEGORIES` 八类与 `§10.1` 标题精确匹配 `^###\s*10\.1\s*验收统计\s*$`。
- 链接/版本引用排除 fenced code、行内代码跨度、引文行、外部 scheme、模板占位符。

---

## 7. 错误处理

| 场景                                         | 行为               | 退出码 |
| -------------------------------------------- | ------------------ | ------ |
| front-matter 存在但结构不可解析              | P1 `dc1`           | 1      |
| 缺七字段 / type 或 status 非法               | P1 `dc1`/`dc2`     | 1      |
| 相对链接不可解析                             | P2 `m5`            | 1      |
| 头部声明行版本引用与目标 front-matter 不一致 | P2 `dc5`           | 1      |
| CHECKLIST §10.1 行算术或总计不一致           | P1 `m4`            | 1      |
| IMPLEMENTATION 无 `外部复用: N/A` 且缺五节   | P2 `dc6`           | 1      |
| 无 front-matter 文档（如 DEVLOG/README）     | 跳过（非 DC 文档） | 0      |
| 路径不存在/读取失败                          | stderr 错误        | 2      |

---

## 8. 不变式（Invariants）

| 编号 | 不变式                                                                                                                                      |
| ---- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| I-1  | 规则权威顺序：F 盘 `SPEC_PROCESS.md` / `dc_validator.py` > 主仓 `AGENTS.md` > 插件《工程规范》；子集校验器不声称替代 F 盘全量               |
| I-2  | 不修改 Orca 核心 `src/` 与主仓根规则文档；新增/修改仅限 `examples/plugins/spec-workflow/**` 与 `.github/workflows/spec-workflow-plugin.yml` |
| I-3  | 校验器仅使用 Python stdlib、只读、无网络、无全局状态、输出确定性                                                                            |
| I-4  | CI 中文档契约步骤不可被条件 skip；违规必须 exit 1                                                                                           |
| I-5  | 全量 `spec/**/*.md` 在有 front-matter 的文档上通过可移植校验器与 F 盘 `dc_validator --check-all`（0 违规）                                  |
| I-6  | 校验器不依赖 F 盘路径；F 盘仅作本机全量复核                                                                                                 |
| I-7  | 新增测试仅覆盖校验器解析正反例，纳入现有 Python unittest discover；不新增 Node 测试文件                                                     |
| I-8  | 规范文档明确主仓/远程/移动/文件夹工作区/跨平台约束与单 Agent 自查声明（RULE-4）                                                             |

---

## 9. 幻觉抑制审查（Step 4 Review）

### 9.1 设计基于已验证的调研结论

- [x] 所有设计决策可追溯到 RESEARCH.md（§2.1 映射表）
- [x] 无未经验证的假设（子集规则取自 F 盘读码，接口为 stdlib）
- [x] 无论证驱动的归因扭曲（明确声明子集不覆盖全量）

### 9.2 替代方案审查

- [x] 至少列 2 个替代方案（A/B/C/D 共 4 个）
- [x] 每个替代方案有明确否决理由与代价

### 9.3 职责边界审查

- [x] 职责边界清晰（§2.3）；不触碰 Orca 核心与主仓根规则

> 自查结论：P1=0 / P2=0；Step 4 独立复审见 [REVIEWS.md](./REVIEWS.md)（RULE-4 单 Agent 自查声明）。

---

## 10. 对实施的输入

### 10.1 关键工程约束

1. 仅 stdlib；Python ≥3.10；Windows/POSIX 路径用 `pathlib`。
2. 校验器默认路径由 `Path(__file__).resolve().parents[2] / "spec"` 推导，cwd 无关。
3. CI 步骤加在 `.github/workflows/spec-workflow-plugin.yml`，在 Python 测试步骤之前或之后均可，失败即阻断。
4. 修复 `H1-H2-REAL.md`：`type: evidence` → `discovery`，`status: verified` → `resolved`（不改正文证据）。
5. `ENGINEERING_STANDARDS.md` 使用 `process-spec` frontmatter，`status: active`，并被校验器显式纳入检查（CI 传入文件路径）。
6. 不新增 Node 测试文件；Python 测试放 `impl/mcp/tests/test_spec_docs.py`。

### 10.2 风险与缓解

| 风险                | 缓解                                                          |
| ------------------- | ------------------------------------------------------------- |
| 子集误报旧文档      | 排除无 front-matter/模板/占位符；先对全量 spec 实跑校准       |
| 与 F 盘规则漂移     | 规则常量注明来源；本机 F 盘 `dc_validator` 复核；U-1 触发重审 |
| CI 依赖插件安装顺序 | 文档契约步骤仅用 stdlib，可放在 pip install 之前              |
| 上游 diff 扩大      | 仅插件目录 + 插件 workflow 步骤                               |

---

## 11. 未决项登记与决策矩阵

### 11.1 未决项（四元块）

- **U-1 子集校验器覆盖范围**
  - **判据**：全量 DC 文档通过子集与 F 盘校验；边界在规范文档列明
  - **触发条件**：F 盘 `dc_validator.py` 新增/修改 DC 规则
  - **当前倾向**：覆盖 DC1/DC2/DC5（头部）/DC6（形态）/M4 §10.1/M5 链接
  - **证据等级**：E1（本批实跑）

- **U-2 RULE-5 异基座复审**
  - **判据**：不同模型家族第二会话完成复审并签字
  - **触发条件**：有可用异基座会话或用户要求强制时
  - **当前倾向**：本批仅 RULE-4 自查并如实标注，不声称满足 RULE-5
  - **证据等级**：E5（未执行，列入未覆盖项）

### 11.2 决策矩阵

本批改动均为 Type-2（可逆：新增脚本/文档/CI 步骤，删除即回退），不启动 Type-1 决策矩阵。

---

## 12. 修订记录

| 版本 | 日期       | 变更                                                                     |
| ---- | ---------- | ------------------------------------------------------------------------ |
| 1.0  | 2027-01-01 | 初稿：规范入口 + 可移植子集校验器 + CI 接入 + 基线修复；A/B/C/D 方案对比 |

---

**Review 签字**: _________ 日期: _________

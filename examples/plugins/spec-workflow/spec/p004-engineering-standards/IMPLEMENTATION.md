---
id: p004-engineering-standards-IMPLEMENTATION
type: design
version: 1.1
status: verified
date: 2027-01-01
depends: [p004-engineering-standards-DESIGN v1.0, p004-engineering-standards-RESEARCH v1.0]
upstream: null
---

# P-004 实施：当前项目工程规范（规范入口 + 可移植文档契约门禁）

> **Feature**: 工程规范批次（插件项目 + 主仓集成边界）
> **创建日期**: 2027-01-01
> **状态**: verified（Step 5-6 实施文档；RULE-5 后修正测试名/计数/命令）
> **Spec 步骤**: Step 5-6
> **基于设计**: [DESIGN.md](./DESIGN.md) v1.0
> **基于调研**: [RESEARCH.md](./RESEARCH.md) v1.0
> **判档**: **T1**——新增工程规范契约、可移植校验工具与 CI 门禁步骤。

---

## 1. 实施概述

本批实施四件事：① 新增 `ENGINEERING_STANDARDS.md` 作为当前项目工程规范单一入口（映射 F 盘 `SPEC_PROCESS.md` + 主仓 `AGENTS.md`）；② 新增 Python stdlib 校验器 `impl/scripts/check_spec_docs.py` 实现 DC 子集检查；③ 新增 `impl/mcp/tests/test_spec_docs.py` 以 TDD 覆盖正反例；④ 在 `.github/workflows/spec-workflow-plugin.yml` 增加文档契约步骤，并修复 `H1-H2-REAL.md` 基线违规。

不改 Orca 核心 `src/`；不复制 F 盘 1028 行校验器；不新增第三方依赖。

---

## 2. 工程细节

### 2.1 技术栈

| 组件   | 技术                                              | 版本                            | 验证状态                  |
| ------ | ------------------------------------------------- | ------------------------------- | ------------------------- |
| 校验器 | Python（stdlib：argparse/dataclasses/pathlib/re） | ≥3.10                           | ✅ 现有 CI 3.10/3.13      |
| 测试   | Python `unittest`                                 | stdlib                          | ✅ 既有 `tests/` discover |
| CI     | GitHub Actions                                    | 现有 `spec-workflow-plugin.yml` | ✅ 现有 matrix            |
| 文档   | Markdown + YAML front-matter                      | —                               | ✅ F 盘 DC 契约           |

### 2.2 依赖版本验证

无新增第三方依赖（`外部复用: N/A`，见 §11）；Python 版本沿用既有 CI matrix（3.10/3.13）。

### 2.3 文件结构

```text
examples/plugins/spec-workflow/
├── ENGINEERING_STANDARDS.md                 # 新增：工程规范单一入口
├── impl/
│   ├── scripts/check_spec_docs.py           # 新增：可移植 DC 子集校验器
│   ├── mcp/tests/test_spec_docs.py          # 新增：校验器正反例单测
│   └── README.md                            # 更新：规范/校验入口
└── spec/
    ├── p001-orca-spec-workflow/H1-H2-REAL.md  # 修复：type/status DC2
    └── p004-engineering-standards/            # 本批四文档 + 评审/验收/进度
```

---

## 3. 模块实施

### 3.1 `check_spec_docs.py`

#### 职责

对给定路径下的 Markdown DC 文档执行只读、确定性、零依赖的子集契约检查，输出违规并以退出码供 CI 判定。

#### 接口签名

```python
REQUIRED_FIELDS = ("id", "type", "version", "status", "date", "depends", "upstream")
TYPE_VOCAB = {
    "adr": {"proposed", "accepted", "superseded", "deferred"},
    "discovery": {"open", "resolved", "toolized"},
    "process-spec": {"active", "deprecated"},
    "framework": {"active", "deprecated"},
    "template": {"draft", "in-review", "verified"},
    "design": {"draft", "in-review", "verified", "superseded"},
}
CHECKLIST_STATUS_VOCAB = {"pending", "accepting", "accepted"}

@dataclass(frozen=True)
class Violation:
    code: str
    file: str
    severity: str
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

#### 实施要点

- **frontmatter 解析**：在前 10 行找首个 `---`；逐行匹配 `^([A-Za-z_-]+):\s?(.*)$`；不匹配 → `UNPARSABLE` P1；无 front-matter → 跳过（`None`）。
- **DC1/DC2**：缺七字段 → P1；`type` 不在 `TYPE_VOCAB` → P1；`status` 按 type 词表校验，`id` 含 `-CHECKLIST` 段时用 `CHECKLIST_STATUS_VOCAB`。
- **M5 链接**：跳过 fenced code、行内代码跨度、引文行（`引文:` / `"quote":`）、外部 scheme（`http://`/`https://`/`#`/`mailto:`）、模板占位符（含 `<`/`>`）；相对 `.md`/文件链接按文档目录解析，不存在 → P2。
- **DC5 头部版本引用**：仅匹配 `**基于实施|基于设计|基于调研|设计来源|设计依据|被验收物**：` 行内的 markdown 链接；标签内或链接后 `vX.Y` 与目标 front-matter `version` 不一致 → P2；目标无 version 不判定。
- **M4 CHECKLIST §10.1**：`id` 含 `-CHECKLIST` 且存在精确标题 `### 10.1 验收统计` 时，解析 8 类行与总计行；非整数单元格/缺行 → 跳过（诚实降级）；整数但行/总计算术不自洽 → P1。
- **DC6 复用形态**：`id` 含 `-IMPLEMENTATION` 时，要求出现 `外部复用: N/A`（允许中文冒号）或同时出现五节关键词（外部方案扫描/源码级锚点/复用决策/集成与回退/验证锚点）；否则 P2。
- **路径与遍历**：默认 `Path(__file__).resolve().parents[2] / "spec"`；目录递归 `*.md` 排序；跳过 `spec/templates/` 与 `__pycache__`；读取失败 → 退出码 2。
- **输出**：违规按 `(file, line, code)` 排序打印；无违规输出 `DC subset check passed: N files`。

#### 低效操作排除

| 潜在低效                           | 排除措施                                              |
| ---------------------------------- | ----------------------------------------------------- |
| 重复读同一文档做多项检查           | `check_document` 一次读取，多个纯函数共享 `text`      |
| 全盘扫描无关目录                   | 仅遍历给定路径的 `*.md`，跳过模板/缓存                |
| 链接/版本检查重复解析 front-matter | 目标文档按路径缓存 `parse_frontmatter` 结果（小字典） |

### 3.2 `test_spec_docs.py`

- 通过 `importlib.util.spec_from_file_location` 加载 `impl/scripts/check_spec_docs.py`（不污染包导入）。
- 正例：合法 RESEARCH/DESIGN/CHECKLIST/IMPLEMENTATION 文本 → 0 违规；无 front-matter 文档 → 跳过。
- 反例：缺字段/非法 type/非法 status → P1；断链 → P2（行内代码中的链接不误报）；版本引用过期 → P2；§10.1 算术不符 → P1；IMPLEMENTATION 缺 N/A 与五节 → P2。
- 全部为定向断言，不依赖网络/外部 F 盘路径；使用 `tempfile.TemporaryDirectory` 隔离。

### 3.3 `ENGINEERING_STANDARDS.md`

固定章节：§1 权威层级、§2 批次与文档契约、§3 代码/测试/格式门禁、§4 证据与验收、§5 跨平台/远程/移动/文件夹工作区、§6 提交与发布、§7 主仓集成边界、§8 命令清单、§9 违规处置。front-matter：`type: process-spec`、`status: active`。

### 3.4 CI 与基线修复

- `.github/workflows/spec-workflow-plugin.yml` 增加步骤（在 Python 测试前）：
  `python examples/plugins/spec-workflow/impl/scripts/check_spec_docs.py examples/plugins/spec-workflow/spec examples/plugins/spec-workflow/ENGINEERING_STANDARDS.md`
- `spec/p001-orca-spec-workflow/H1-H2-REAL.md`：`type: evidence` → `discovery`，`status: verified` → `resolved`（不改正文与结论）。
- `impl/README.md`：在 Development 段补充 `ENGINEERING_STANDARDS.md` 与校验命令。

---

## 4. 接口实施

### 4.1 CLI

```python
def main(argv: list[str] | None = None) -> int:
    ...
```

**签名一致性**: 与 DESIGN.md §4.1/§4.2 一致 ✅

### 4.2 退出码

| 退出码 | 含义                               |
| ------ | ---------------------------------- |
| 0      | 全部通过（含无 front-matter 跳过） |
| 1      | 存在 P1/P2 违规                    |
| 2      | 用法错误/路径不存在/读取失败       |

---

## 5. 兼容性

### 5.1 Python 版本兼容

| Python 版本             | 支持 | 说明                                   |
| ----------------------- | ---- | -------------------------------------- |
| 3.10 / 3.13             | ✅   | CI matrix 既有版本；仅 stdlib          |
| Windows / Linux / macOS | ✅   | `pathlib` + UTF-8 读写；CI 3 OS matrix |

### 5.2 向后兼容

- 不改变现有插件/MCP/worker 行为；不修改既有 P-001~P-003 结论（仅修 H1-H2-REAL front-matter 词表违规）。

---

## 6. 错误处理实施

| 错误场景（来自 DESIGN §7）  | 处理                               | 测试                                                                                                                      |
| --------------------------- | ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| front-matter 不可解析       | `Violation("dc1", ..., "P1", ...)` | `test_unparsable_frontmatter`                                                                                             |
| 缺七字段 / 非法 type/status | `dc1`/`dc2` P1                     | `test_missing_fields_and_invalid_vocab`                                                                                   |
| 相对链接不可解析            | `m5` P2                            | `test_broken_link_and_code_span_ignored`                                                                                  |
| 版本引用过期                | `dc5` P2                           | `test_version_ref_mismatch` / `test_version_ref_target_without_version_skipped`                                           |
| §10.1 算术不符              | `m4` P1                            | `test_checklist_stats_mismatch` / `test_checklist_stats_total_mismatch` / `test_checklist_stats_missing_category_skipped` |
| IMPLEMENTATION 复用形态缺失 | `dc6` P2                           | `test_reuse_evidence_required`                                                                                            |
| 无 front-matter             | 跳过                               | `test_non_dc_doc_skipped`                                                                                                 |
| 路径不存在                  | stderr + exit 2                    | `test_cli_exit_codes`                                                                                                     |

---

## 7. 不变式实施

| 不变式（来自 DESIGN §8）      | 实施位置                                 | 验证方式              |
| ----------------------------- | ---------------------------------------- | --------------------- |
| I-1 权威顺序                  | `ENGINEERING_STANDARDS.md` §1 + 本批文档 | 读码/文档对读         |
| I-2 不改核心                  | 变更路径仅插件目录 + 插件 workflow       | `git diff --stat`     |
| I-3 stdlib/只读/确定性        | `check_spec_docs.py` 导入与纯函数        | 读码 + 多次运行同输出 |
| I-4 CI 无 skip/违规 exit 1    | workflow step + `main()` 返回码          | 本地红/绿 + CI 配置   |
| I-5 全量文档 0 违规           | 子集校验器 + F 盘 `dc_validator`         | 实跑读数              |
| I-6 不依赖 F 盘               | 默认路径推导自脚本位置                   | 子集校验器独立运行    |
| I-7 测试范围                  | `test_spec_docs.py` unittest             | 红→绿读数             |
| I-8 规范覆盖第一公民 + RULE-4 | `ENGINEERING_STANDARDS.md` §5 + REVIEWS  | 文档对读              |

---

## 8. 测试策略

### 8.1 单元测试

| 模块              | 测试文件                           | 测试数 | 说明                                                         |
| ----------------- | ---------------------------------- | ------ | ------------------------------------------------------------ |
| `check_spec_docs` | `impl/mcp/tests/test_spec_docs.py` | 13     | 正例/跳过 2 + 反例 10 + CLI 退出码 1（含 RULE-5 复审补测 3） |

### 8.2 集成验证

- 全量运行：`python examples/plugins/spec-workflow/impl/scripts/check_spec_docs.py examples/plugins/spec-workflow/spec examples/plugins/spec-workflow/ENGINEERING_STANDARDS.md`。
- F 盘全量复核（PowerShell 可原样重放）：`& 'C:\ProgramData\Anaconda3\python.exe' F:\Spec_Workflow\scripts\dc_validator.py --check-all (Get-ChildItem D:\orca-main\examples\plugins\spec-workflow\spec -Recurse -Filter *.md | ForEach-Object FullName) D:\orca-main\examples\plugins\spec-workflow\ENGINEERING_STANDARDS.md`。
- 插件既有测试：Python `unittest` 全量、Node `node --test`；主仓 `corepack pnpm check:changed`。

### 8.3 TDD 红→绿记录（Step 9，命令统一为仓根相对路径）

| 阶段                | 读数                                                                                                                                                                                                     |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 红（脚本缺失）      | `python -m unittest discover -s examples/plugins/spec-workflow/impl/mcp/tests -p test_spec_docs.py -v` → `Ran 10 tests ... FAILED (errors=10)`；`FileNotFoundError: .../impl/scripts/check_spec_docs.py` |
| 红（实现首跑）      | 首版脚本因动态加载 + `from __future__ import annotations` 的 dataclass 解析 → 10 errors（`AttributeError: 'NoneType' object has no attribute '__dict__'`）；移除 future import 后修复                    |
| 绿（初版）          | 同命令 `Ran 10 tests ... OK`（0.139s）；全量 `python -m unittest discover -s examples/plugins/spec-workflow/impl/mcp/tests -v` → `Ran 44 tests ... OK`（2.748s）                                         |
| 绿（RULE-5 补测后） | 增补 3 个复审回归测试（M4 总计列、M4 缺类跳过、DC5 无 version 跳过）→ `Ran 13 tests ... OK`（0.144s）；全量 `Ran 47 tests ... OK`（见 ACCEPTANCE/REVIEW-R5）                                             |

---

## 9. 幻觉抑制审查（Step 6 Review）

### 9.1 依赖版本验证

- [x] 无新增第三方依赖（stdlib）；Python 3.10/3.13 为现有 CI matrix
- [x] 无虚构库/函数（argparse/dataclasses/pathlib/re 均 stdlib）

### 9.2 接口签名验证

- [x] 与 DESIGN §4.1/§4.2 一致；所有签名可实现

### 9.3 实施与设计对齐

- [x] 模块一一对应 DESIGN §3.1；无设计未覆盖的实施（H1-H2-REAL 修复与 README 指针已在 DESIGN §2.3 登记）

### 9.4 低效操作排除

- [x] 单次读取共享；仅扫描目标路径；目标 front-matter 缓存

> 自查结论：P1=0 / P2=0；Step 6 独立复审见 [REVIEWS.md](./REVIEWS.md)。

---

## 10. 实施步骤

### Step 1: 写失败测试（红）

- 文件：`impl/mcp/tests/test_spec_docs.py`
- 内容：正反例 + 退出码；先于脚本存在运行，记录 ModuleNotFound/加载失败读数。

### Step 2: 实现校验器（绿）

- 文件：`impl/scripts/check_spec_docs.py`
- 内容：frontmatter/links/version_refs/checklist_stats/reuse_evidence/CLI。

### Step 3: 规范文档与入口

- 文件：`ENGINEERING_STANDARDS.md`、`impl/README.md`
- 内容：规范九章 + README 指针与校验命令。

### Step 4: CI 与基线修复

- 文件：`.github/workflows/spec-workflow-plugin.yml`、`spec/p001-orca-spec-workflow/H1-H2-REAL.md`
- 内容：CI 文档契约步骤；修复 type/status。

### Step 5: 全量验证与门禁

- 运行子集校验器、F 盘 `dc_validator`、Python/Node 测试、oxfmt/oxlint、`check:changed`、`spec_gate`/`spec_audit`。

---

## 11. 外部复用证据（P-187 / DC6）

> 外部复用: N/A（理由：本批仅新增仓内 Python stdlib 校验脚本与规范/CI 文档；F 盘 `SPEC_PROCESS.md`/`dc_validator.py` 为流程权威与本机复核工具，不进入运行时或 CI 依赖）

---

**Review 签字**: _________ 日期: _________

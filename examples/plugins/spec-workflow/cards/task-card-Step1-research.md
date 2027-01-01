---
proj: orca-main
task: 'Spec Workflow Step 1 调研：按附件模板产出 RESEARCH 草稿（readonly、local-only）'
model: flash-next-a
cli: opencode
complexity: standard
task-type: reason
sensitivity: local-only
readonly: true
timeout_s: 600
accept:
  - test -f out/step1-research.md
  - test "$(wc -l < out/step1-research.md)" -ge 20
  - grep -q '^## 问题与范围' out/step1-research.md
  - grep -q '^## 候选方案' out/step1-research.md
  - grep -q '^## 风险与未决' out/step1-research.md
  - grep -q '^## 结论与下一步' out/step1-research.md
evidence-manifest:
  version: 1
  subjects:
    - name: step1-research
      path: step1-research.md
      state: out/step1-research.md
      digest: sha256
---

> 本卡 = P-003 P2「RPC 并行加速 Step 1 调研」的单卡模板（`readonly: true` + `local-only`）。
> 输入由主控 `-Attach` 提供（调研模板 / 需求材料）；站上工作区为 `orca-main` 工作区，`cwd` 内可读同步件。
> 派发（从主控任意目录，传卡绝对路径）：
> `powershell -NoProfile -ExecutionPolicy Bypass -File d:\RPC\ops\station-bin\agent-cli.ps1 task orca-main -Card D:\orca-main\examples\plugins\spec-workflow\cards\task-card-Step1-research.md -Model flash-next-a -Sensitivity local-only`
> `flash-next-a` = A 站 `local/qwen3.8-flash-next`（当前 A 站实际加载模型；`strixfold/dsv41` 经 ROUTE_TABLE 也路由 A 站，但站上 opencode 走 dsv41 时曾出现循环编辑/超时）；产物回收到主控 `D:\orca-main\agent-out\<ts>\`。
> 本卡只做调研草稿，不修改仓库已有文件。

## 任务描述

你是 Spec Workflow Step 1（调研）执行员。**只读 `.attach/` 下的附件**（当前为 `RESEARCH.md`）；**不要 `ls`/遍历/读取工作区其它文件，不要运行测试或构建命令**，**不要修改工作区已有文件**，只写 `out/step1-research.md`。

### 唯一产物：`out/step1-research.md`

必须按以下二级标题组织，每个结论后标注依据（附件文件名/章节，或站上可复现的命令读数）；无依据的写「未验证」：

1. `## 问题与范围` — 要解决的问题、边界、明确不做什么。
2. `## 现状与事实` — 已知代码/文档事实，附可复现命令或文件路径锚点。
3. `## 候选方案` — 至少 2 个方案，逐项列做法、改动面、风险。
4. `## 风险与未决` — 未验证项与需要用户裁决的问题。
5. `## 结论与下一步` — 推荐方案与交给 Step 2/3 的输入。

### 硬性要求

- 只引用 `.attach/RESEARCH.md` 中的内容，不编造事实；不确定处明确标注「未验证」。
- 只写 `out/step1-research.md` 一个文件（总长度 80–150 行），不改其它文件。
- 不要读取工作区其它文件，不要运行测试/构建/长命令；直接归纳附件后写文件。
- stdout 只输出一行：`ORCA_STEP1_RESEARCH_OK`

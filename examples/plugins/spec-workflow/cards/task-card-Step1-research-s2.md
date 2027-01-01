---
proj: orca-main
task: 'P2 Step1 调研分片 2：现状与事实 + 风险与未决 + 结论（readonly、local-only、无附件）'
model: strixfold/dsv41
cli: opencode
complexity: standard
task-type: reason
sensitivity: local-only
readonly: true
timeout_s: 300
accept:
  - test -f out/step1-research-s2.md
  - test "$(wc -l < out/step1-research-s2.md)" -ge 20
  - grep -q '^## 现状与事实' out/step1-research-s2.md
  - grep -q '^## 风险与未决' out/step1-research-s2.md
  - grep -q '^## 结论与下一步' out/step1-research-s2.md
evidence-manifest:
  version: 1
  subjects:
    - name: step1-research-s2
      path: step1-research-s2.md
      state: out/step1-research-s2.md
      digest: sha256
---

## 任务描述

你是 Spec Workflow Step 1（调研）分片 2 执行员。**只写 `out/step1-research-s2.md` 一个文件**，不要读取工作区其它文件，不要运行测试/构建命令，不要修改其它文件。

### 背景（内嵌，不需要读附件）

- 目标：P-003 P2「RPC 并行加速 Step 1/2/4」，验证 `agent-cli task` 单卡与并行派发的 wall-clock。
- 现状：三站集群 A 站加载 `qwen3.8-flash-next`；B+C 为 StrixFold `dsv41` pair（三站 18084 访问面）。
- 已做：注册 `orca-main`、编写 Step 1 调研卡、`cluster.py agent runs` 读数确认。
- 风险：停 pair 断主会话、三站异构未补表、同站并发恶化、本地引擎可能忽略 model 字段。

### 唯一产物：`out/step1-research-s2.md`

只写以下三节，总长度 30–50 行：

1. `## 现状与事实` — 已知集群事实与命令锚点。
2. `## 风险与未决` — 未验证项与需裁决的问题。
3. `## 结论与下一步` — 推荐方案与交给 Step 2/3 的输入。

### 硬性要求

- 只写一次文件（一次写入完整内容）；**不要反复编辑/修改**，写完后立即结束。
- 不要读取工作区其它文件，不要运行测试/构建/长命令。
- stdout 只输出一行：`ORCA_STEP1_SHARD2_OK`

---
proj: orca-main
task: 'P2 Step1 调研分片 1：问题与范围 + 候选方案（readonly、local-only、无附件）'
model: flash-next-a
cli: opencode
complexity: standard
task-type: reason
sensitivity: local-only
readonly: true
timeout_s: 300
accept:
  - test -f out/step1-research-s1.md
  - test "$(wc -l < out/step1-research-s1.md)" -ge 20
  - grep -q '^## 问题与范围' out/step1-research-s1.md
  - grep -q '^## 候选方案' out/step1-research-s1.md
evidence-manifest:
  version: 1
  subjects:
    - name: step1-research-s1
      path: step1-research-s1.md
      state: out/step1-research-s1.md
      digest: sha256
---

## 任务描述

你是 Spec Workflow Step 1（调研）分片 1 执行员。**只写 `out/step1-research-s1.md` 一个文件**，不要读取工作区其它文件，不要运行测试/构建命令，不要修改其它文件。

### 背景（内嵌，不需要读附件）

- 目标：P-003 P2「RPC 并行加速 Step 1/2/4」，验证 `agent-cli task` 单卡与并行派发的 wall-clock。
- 现状：三站集群 A 站加载 `qwen3.8-flash-next`；B+C 为 StrixFold `dsv41` pair（三站 18084 访问面）。
- 候选：方案 A 单引擎串行；方案 B 双引擎并行（A 站 qwen + B+C dsv41）；方案 C 三站异构基座（需停 pair，未做）。

### 唯一产物：`out/step1-research-s1.md`

只写以下两节，总长度 30–50 行：

1. `## 问题与范围` — 要解决的问题、边界、明确不做什么。
2. `## 候选方案` — 至少 2 个方案，逐项列做法、改动面、风险。

### 硬性要求

- 只写一次文件（一次写入完整内容）；**不要反复编辑/修改**，写完后立即结束。
- 不要读取工作区其它文件，不要运行测试/构建/长命令。
- stdout 只输出一行：`ORCA_STEP1_SHARD1_OK`

# P-001 开发日志（DEVLOG）

> 批次：`p001-orca-spec-workflow`（Orca × Spec Workflow 适配层）
> 时间跨度：2026-12-08 ~ 2026-12-09
> 会话基座：调研/设计/实施主体 = DeepSeek-V4.1-Flash；Step 4/6 独立复审与 Step 10 自评 = GLM-5.3-Flash（RULE-5 异构）

## 时间线

| 日期 | 步骤 | 事件与读数 |
|---|---|---|
| 12-08 | Step 1-2 | RESEARCH v0.1~v0.6；PoC 离线 21/21；R1（Nemotron）/R2（Qwen4-Max）复审；F-R2-1 回写关闭 H-6 |
| 12-08 | H-1/H-2 | 源码构建 CLI/orcad；`plugin validate/check` 通过；orcad 无 PluginService |
| 12-09 | H-1/H-2 | 安装版 v1.4.299（SHA256+Authenticode 校验）真机确认：worker `spawnSync('python')`、MCP 注入 `env=ok`；H-1/H-2 关闭 |
| 12-09 | Step 3-4 | DESIGN v1.0→v1.3；REVIEW-D1（GLM 异构）PASS-WITH-FIXES：P1=0/P2=5/P3=5，全部回写 |
| 12-09 | Step 5 | 外部复用取证（mcp 2.3.0 MCPServer、filelock 3.24.3、E2 冒烟）；IMPLEMENTATION v1.0 + §11 五节；DC6/链接 0 违规；实施偏差 DEV-1~5 回写 DESIGN v1.4 |
| 12-09 | Step 6 | REVIEW-I1（GLM 异构）PASS-WITH-FIXES：P1=0/P2=2/P3=9；双根模型 batchesDir、session 命名 sid 回写；IMPLEMENTATION v1.1 + DESIGN v1.5 |
| 12-09 | Step 7 | CHECKLIST v1.0：95 项（DoR/DoD），DC `--check-all` 0 违规 |
| 12-09 | Step 8 | 机械校验修复 RESEARCH DC2 type；三对一致性对读 17/18 通过；统计 95=17+0+78 |
| 12-09 | Step 9 | TDD 红 6 errors → 绿 Python 25/25 + Node 4/4；oxlint 0/0；真机 validate/check/dev load running/MCP initialize/面板截图/hooks continue |
| 12-09 | Step 10 | E2 边界取证、卸载演练（I-10）、ADD 四阶段、取证矩阵；ACCEPTANCE.md；统计 95=80+0+15；有条件通过 |
| 12-09 | RULE-5 | Qwen4-Max 异构复审 **BLOCK**：P1=INV-12 发现链未实现；P2×5（F-A1 误判/坏行报数/统计漂移/证据工件/弱断言）；P3×2。修复：`resolvePython` 链、64KB 对抗单测、坏行 warnings、工件归档、limit 夹紧与穿越向量；重评 4.4/B；Python 30/30 + Node 6/6 |
| 12-09 | 真机补验 | 官方 `settings.set`（`spec.configure`）配置 root；strict fresh-fail → deny、fresh-pass → continue；`plugin shot --act` 刷新 ok；三命令经共享实现验证；evidence 主路径新增行；status p95 1.4ms；Python 30/30 + Node 10/10；统计 95=91+0+4 |
| 12-09 | 面板修复 | UI 报 `spec_workflow_mcp is not installed for this Python`：GUI PATH 把 `python` 解析到 Python 3.12（无包）。修复：`resolvePython` 增加 import 探针；清单默认 `pythonPath` 写绝对 Anaconda 路径；修正 Orca 持久化 settings 与 MCP command（已备份）。复验面板 `P-001/Step 7/gate passed/evidence 1` |

## 关键命令与读数

```text
python -m unittest discover -s tests -v        # 红：6 tests/6 errors → 绿：25/25 OK（2.45s）
node --test impl/plugin/test/worker.test.mjs   # 4/4 pass
pnpm exec oxlint impl/plugin impl/scripts      # 0 warnings / 0 errors
python scripts/dc_validator.py --check-all <四文档>  # 4 文件 0 违规
orca plugin validate d:\orca-main\impl\plugin --json  # valid=true（evidence/plugin-validate.json）
orca plugin check   d:\orca-main\impl\plugin --json  # ok=true，4 elements，0 issues（evidence/plugin-check.json）
orca plugin dev load  ... --approve ap1-adc21b57b1409f287e20fddbd864859b  # status=running
orca mcp list --json   # spec-runner-2 / pluginKey=local.spec-workflow
orca mcp connect <id> --agent claude --outside-workspace  # initialize → serverInfo.name=spec-runner
python -m spec_workflow_mcp status --root F:\Spec_Workflow --batches-dir D:\orca-main\spec --batch P-001 --json
                       # P-001 / Step 7 / CHECKLIST
python C:\...\p001_step10_evidence.py  # 已归档：evidence/p001_step10_evidence.py（E2 边界取证）
```

## 教训与发现

1. **mcp 2.x 改名**：`FastMCP`→`MCPServer`，旧导入直接抛错；Step 5 取证避免了幻觉 API。
2. **Orca Job Object**：前台 Shell 命令结束会杀掉 `Start-Process` 启动的 Orca；必须后台命令 + `Wait-Process` 保活（两次踩坑）。
3. **`plugin check` 的 check harness 无 statusBar**：worker 需判空（`orca.statusBar?`）；`Button` 用 `onPress` 不是 `onClick`、`Text` 无 `tone="muted"`。
4. **mcpServers args 原样透传**：Orca 不做插件根解析 → `python -m` + `prepare-manifest` 注入 env 是唯一可行路径。
5. **CLI 只能触达 panel handler**：命令 handler 的真机验证需 UI（H1-H2-REAL 既有观察）。
6. **取证方法**：PowerShell 字符串 hash 对照有编码假阳性；文件级 mtime 对照更可靠。
7. **自评必须对抗复核**：F-A1「64KB 分支不可达」被异构复审的对抗重跑证伪——边界结论要用超阈值场景验证，不能只用「通常情况」推理。
8. **不变式逐条 grep 实现**：INV-12 发现链只写了设计没写代码，自评却标通过；P0 不变式验收前必须对实现做存在性检索。

## 遗留（见 CHECKLIST §10.2 / ACCEPTANCE §5）

- 平台实测：Linux / macOS / Python 3.10
- 真机 UI：PANEL-2、CMD-1/2/3、HOOK-1（strict deny）、PERF-1/2/5
- 真机主路径：配置 `specRoot` 后复验 evidence 主路径（F-A5）与 ERR-2/4/8/13
- RULE-5 异构复审（ADD 自评待复核）

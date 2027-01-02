---
id: p006-unresolved-research-U4-PILOT
type: design
version: 1.0
status: verified
date: 2027-01-02
depends: 'p006-unresolved-research-RESEARCH v1.0, p007-ocr-evidence-mapper-RESEARCH v1.0'
upstream: null
---

# P-006 U-4：OCR 审查臂质量度量 pilot（2027-01-02）

> **Feature**: U-4「OCR 审查质量度量」首轮真实 pilot（[RESEARCH.md](./RESEARCH.md) §4.2.4 / §6.1 U-4）
> **判据**：在真实 PR/diff 上测出 OCR 的 precision/recall/actionability 与 cost per confirmed serious bug，并与异构 reviewer/人工确认对比
> **状态**：首轮基线已测（E1）；真 recall（独立人工真值）与异构 reviewer 对比仍 E5

## 1. 数据与运行

**数据集**：提交 `fe1312f4`（`4b43b0e5..fe1312f4`，23 文件 +2694/-27；OCR 选中 6 个可审文件共 1,185 行：`__main__.py` 112、`ocr_evidence.py` 321、`evidence-record.schema.json` 74、`tools.py` 148、`evidence.py` 128、`spec_service.py` 402；17 个测试/文档文件 excluded）。全部运行使用 OCR v1.15.7、模型 `local/qwen3.8-flash-next`（A 站 halogen Qwen，`127.0.0.1:18083`，`timeout_sec=900`）、规则配置一致（`rule_config_sha256=c33657b2…`）。

| 运行              | sessionId                              | 格式/预算                            | terminal | selected/completed/failed                      | findings                           | LLM 请求 | 工具调用 | tokens（input+output）        | cache_read | 耗时   | evidence 行       |
| ----------------- | -------------------------------------- | ------------------------------------ | -------- | ---------------------------------------------- | ---------------------------------- | -------- | -------- | ----------------------------- | ---------- | ------ | ----------------- |
| R1 JSON 全量      | `ebe867c4-ddc2-4c54-a6bb-5f5c65b2611c` | json / 无限                          | complete | 6/6/0                                          | 5（medium 2 + low 3）              | 33       | 46       | 1,032,916（1,002,852+30,064） | 871,126    | 606.6s | `ev-90d109115c3e` |
| R2 SARIF 全量     | `71211d1e-8459-44c1-a3c9-fbd5b5214228` | sarif / 无限                         | complete | 6/6/0                                          | 2（warning→medium 1 + note→low 1） | 28       | 41       | 750,743（724,376+26,367）     | 616,091    | 390.4s | `ev-f0ecc59f7fe8` |
| R3 SARIF 预算截断 | `1b108fc1-ce5b-49f0-86b6-1b6431a1b51f` | sarif / `--max-tokens-budget 600000` | partial  | 6/4/2（budget）                                | 3（medium 1 + low 2）              | 24       | 34       | 637,818（615,836+21,982）     | 490,586    | 336.8s | `ev-3ea8857d28b9` |
| R4 修复后复跑     | `6a9ab6cd-6c0b-419b-9b97-7e7076a8b9d9` | sarif / 无限                         | complete | 1/1/0（`e3f389ab` diff，仅 `ocr_evidence.py`） | 0                                  | 9        | 9        | 182,959（176,111+6,848）      | 157,617    | 112.3s | `ev-b75da6b55330` |

> R4 为修复后**不同提交**（`e3f389ab`，1 文件）的稳定性观察，不纳入 §3 并集指标与成本（并集仅 R1+R2+R3 同一 `fe1312f4` diff）。

**排除的运维失败运行**（`fe1312f4`，OCR v1.14.7，不计入质量指标）：`f6b56fc2-a58d-4716-be97-9a58dbc9e03b`（dsv41 经 cc-switch，6/6 timeout，1,811.3s，3,687,557 tokens）、`a08b17c8-070f-445c-8ac7-ea7d5da01017`（A 站隧道中断 + 300s 超时，6/6 failed，390.3s，58,392 tokens）；合计浪费 3,745,949 tokens / 2,201.6s。

## 2. 裁定（实施者人工确认）

跨 R1/R2/R3 去重由 `ocr-quality` 工具完成（同 path + 同 category + 行区间重叠，或同 path 精确指纹；JSON 自算 16hex 与 SARIF `ocrFinding/v1` 64hex 指纹不同，故跨格式靠行区间重叠归并；见 §7）得到 6 条唯一 finding：

| 编号 | 问题                                                                                        | 严重度          | R1 JSON | R2 SARIF | R3 partial | 确认                                                           | disposition        | 修复                                                  |
| ---- | ------------------------------------------------------------------------------------------- | --------------- | ------- | -------- | ---------- | -------------------------------------------------------------- | ------------------ | ----------------------------------------------------- |
| U1   | SARIF `endLine` 缺省回退 0 产生倒置区间（消息附 `startLine` 缺省应默认 1）                  | medium          | ✓       | ✓        | —          | 是（真实缺陷）                                                 | acted              | `e3f389ab`（endLine）；`4c168bf1`（startLine 默认 1） |
| U2   | 仅映射 `runs[0]`，`runs[1:]` 的 findings 被静默丢弃                                         | medium          | ✓       | —        | —          | 是（真实缺陷）                                                 | acted              | `e3f389ab`                                            |
| U3   | `discover_outputs` 的 `iterdir()` `OSError` 未包装为 `SpecError`                            | low             | ✓       | —        | ✓          | 是（真实缺陷）                                                 | acted              | `4c168bf1`                                            |
| U4   | SARIF 外部指纹 `partialFingerprints["ocrFinding/v1"]` 未脱敏                                | low             | ✓       | —        | —          | 是（真实缺陷）                                                 | acted              | `4c168bf1`                                            |
| U5   | SARIF `level` 缺省映射 `unknown` 而非 `warning`                                             | low             | ✓       | ✓        | ✓          | 是（真实缺陷）                                                 | acted              | `4c168bf1`                                            |
| U6   | SARIF `invocations`/`executionSuccessful` 缺省默认 `true`，本映射按 fail-closed 记 `failed` | medium（仅 R3） | —       | —        | ✓          | 非缺陷（DESIGN 刻意 fail-closed；真实 OCR 恒发 `invocations`） | ignored（wontfix） | —                                                     |

确认口径：U1–U5 均按真实缺陷修复并提交（`e3f389ab` / `4c168bf1`）；U6 为规范默认值与 P-007 fail-closed 契约的差异，保留现状（见 [ACCEPTANCE.md](../p007-ocr-evidence-mapper/ACCEPTANCE.md) §7.5）。

## 3. 指标结果

定义：precision = 确认/总 findings；serious = medium 及以上；actionability = acted/总 findings；recall = 命中已确认唯一缺陷 / 跨运行并集已确认缺陷（U1–U5，共 5 条；serious 为 U1/U2 共 2 条）。本地站无 USD 计价，成本用 tokens（input+output）与墙钟时间表示。

| 运行                                  | findings   | 确认  | precision | serious findings | 确认 serious | serious precision | actionability | recall（vs 5）           | serious recall（vs 2） | tokens/确认缺陷 | tokens/确认严重缺陷   | 秒/确认严重缺陷 |
| ------------------------------------- | ---------- | ----- | --------- | ---------------- | ------------ | ----------------- | ------------- | ------------------------ | ---------------------- | --------------- | --------------------- | --------------- |
| R1 JSON 全量                          | 5          | 5     | 100%      | 2                | 2            | 100%              | 100%          | 5/5 = 100%               | 2/2 = 100%             | 206,583         | 516,458               | 303.3s          |
| R2 SARIF 全量                         | 2          | 2     | 100%      | 1                | 1            | 100%              | 100%          | 2/5 = 40%                | 1/2 = 50%              | 375,372         | 750,743               | 390.4s          |
| R3 SARIF partial                      | 3          | 2     | 66.7%     | 1                | 0            | 0%                | 66.7%         | 2/5 = 40%                | 0/2 = 0%               | 318,909         | N/A（0 确认 serious） | N/A             |
| R4 修复后复跑（`e3f389ab`，剩 U3–U5） | 0          | 0     | N/A       | 0                | 0            | N/A               | N/A           | 0/3 = 0%                 | N/A                    | N/A             | N/A                   | N/A             |
| **R1+R2+R3 并集**                     | **6 唯一** | **5** | **83.3%** | **3 唯一**       | **2**        | **66.7%**         | **83.3%**     | **5/5 = 100%**（按定义） | **2/2 = 100%**         | **484,295**     | **1,210,739**         | **666.9s**      |

并集成本：tokens 2,421,477（1,032,916+750,743+637,818）、耗时 1,333.8s（606.6+390.4+336.8）；`serious precision 66.7%` 的唯一未确认项是 U6（刻意 fail-closed，非缺陷）。

## 4. 假设检验（P-006 §4.2.4）

1. **「OCR precision/recall/actionability/成本尚未测量」→ 已取得首轮基线**：JSON 全量单跑在 6 文件 diff 上 5/5 确认（serious 2/2），actionability 5/5，成本 516,458 tokens / 303.3s per confirmed serious bug；跨运行并集 5/6 确认（serious 2/3，唯一未确认项 U6 为设计取舍），成本 1,210,739 tokens / 666.9s per confirmed serious bug。
2. **「OCR recall 偏低」→ 仍无法证实/证伪真 recall**：相对跨运行并集，单跑 recall 波动明显——R1 5/5（100%）、R2 2/5（40%）、R3 2/5（40%）、R4（修复后小 diff）0/3（0%）；同一文件在不同运行/格式/上下文下 findings 不稳定（R4 在 1 文件 diff 上 0 findings）。多跑并集可把 recall 拉回 5/5，但成本约 2.34×（2,421,477 vs 1,032,916 tokens）。
3. **格式与预算影响**：同一 diff 上 JSON 全量比 SARIF 全量多报 3 条（U2/U3/U4），且成本仅高 1.38×（1,032,916 vs 750,743）；SARIF 预算截断（R3，4/6 完成）漏报 U1/U2 且产出 1 条非行动项 U6，precision/actionability 降至 66.7%。
4. **异构 reviewer / 人工确认对比**：本轮仅有实施者人工确认（修复动作作为 acted 信号）；异构 reviewer 对比未执行（在不占用 dsv41 的约束下，本机可用端点只有同一模型 `qwen3.8-flash-next`）→ 仍 E5。

## 5. 局限与后续

- **样本量**：1 个 diff（6 文件 1,185 行）、全部 findings 集中在 `ocr_evidence.py`（P-007 新增代码，同一实施者编写）→ 不能外推到其他仓库/diff；CodeReviewBench（arXiv:2611.26942）表明工具 precision/recall 随版本与仓库变化，需持续度量。
- **裁定偏差**：确认/acted 由实施者自评，非独立人工评审；U1–U5 已以真实修复提交佐证；U6 的 ignored 为设计取舍。
- **真 recall 缺口**：recall 仅相对 OCR 跨运行并集计算（按构造并集 recall=100%），没有独立人工逐行审查真值；可能仍有未被任何运行发现的缺陷。
- **成本口径**：本地 A 站 Qwen 无 USD 计价，仅报 tokens 与墙钟时间；`cache_read` 未计入 tokens/成本（与 OCR summary `total_tokens=input+output` 口径一致）。
- **跨运行去重**：P-007 `runId` 为整文件 digest，不同运行/格式的同一缺陷会落成多条 evidence 行；已由 `ocr-quality` 工具自动聚类（§7），裁定通过 `u4-pilot/adjudication.json` 的 path+line 锚点文件给出；仍为启发式（跨提交行号漂移需更新锚点），且未改变 evidence schema/落盘格式。
- **后续 pilot 设计**：≥3 个独立 diff（不同作者/目录）；加入异构 reviewer（不同模型家族）与独立人工裁定；记录 `reviewerFamily`/`gateType`/`commentLimit`（本轮 commentLimit 未设上限）；同时测 `--analysis` 与 `--no-filter` 对 precision/recall 的影响。

## 6. 证据与可重放

- 产物与 session：`.build/p007-real-ocr/result-qwen2.json`（R1）、`report-qwen-fe1312f4.sarif`（R2）、`report-qwen-partial.sarif`（R3）、`report-qwen.sarif`（`e3f389ab` 空 results）；session 日志 `~/.opencodereview/sessions/D_orca-main/{ebe867c4…,71211d1e…,1b108fc1…,6a9ab6cd…}.jsonl`（本地 `.git/info/exclude` 排除，不入库）。
- 证据行：[`../p007-ocr-evidence-mapper/evidence/agent-tool.jsonl`](../p007-ocr-evidence-mapper/evidence/agent-tool.jsonl) 第 4/6/7 行（R1/R2/R3）与第 5 行（R4）；P-007 ACCEPTANCE §7.1/§7.3/§7.5。
- 重放：`OCR_NO_UPDATE=1 ocr review --commit fe1312f4 --format json|sarif --audience agent --concurrency 4 --timeout 30 [--max-tokens-budget 600000]`（A 站 Qwen，OCR v1.15.7）。

## 7. 工具化与跨运行去重（2027-01-02）

- **工具**：`spec_workflow_mcp` 新增 `ocr_quality.py` 与 CLI 子命令 `ocr-quality`（仅 CLI，不新增 MCP 工具）：读批次 `ocr.review` evidence 行（`evidence.read_all`），按 `--run` 选定运行，可选 `--adjudication`（裁定锚点）与 `--run-metrics`（补 SARIF 行缺失的 tokens/耗时，按 runId 映射），输出 per-run 与 union 指标 JSON。
- **跨运行去重规则**：同一 finding 归并条件为「同 `path` 且（精确指纹相同 或 同 `category` 且行区间重叠）」；cluster 取成员行区间并集与最高严重度；cluster id = `u-<sha256(path|category|minStart|maxEnd)[:12]>`；输出成员 `runs`/`fingerprints`/`occurrences`/`sampleMessage`。
- **裁定匹配**：`u4-pilot/adjudication.json` 的每条 `{id, path, line, confirmed, disposition, note}` 按 `path` + 行号落入任一成员区间匹配到唯一 cluster；未匹配/歧义/重复进 `unmatchedAdjudication`，未裁定 cluster 进 `unadjudicatedClusters` 并告警；`findingCount > len(findings)`（20 条截断）告警 `truncated`；缺 tokens/耗时告警。
- **输入/输出文件**（均入库于 `u4-pilot/`）：
  - `u4-pilot/adjudication.json`：U1–U6 锚点裁定（U1–U5 `confirmed=true/acted`；U6 `confirmed=false/ignored`）。
  - `u4-pilot/run-metrics.json`：R1–R4 的 tokens/耗时（来自 OCR session 日志）。
  - `u4-pilot/report.json`：工具复算输出（8,692 bytes）。
- **复算命令**：
  `python -m spec_workflow_mcp ocr-quality --root F:\Spec_Workflow --batches-dir D:\orca-main\examples\plugins\spec-workflow\spec --batch p007-ocr-evidence-mapper --run ocr-dc918bb79b4d5825 --run ocr-f64a5e0675828029 --run ocr-c473128bdda848a5 --adjudication <u4-pilot/adjudication.json> --run-metrics <u4-pilot/run-metrics.json> --json`
- **复算核对（与 §2/§3 一致）**：6 clusters（U1–U6；U5 occurrences=3、U1/U3=2、U2/U4/U6=1）；R1 `precision=1.0 / seriousPrecision=1.0 / actionability=1.0 / recall=1.0 / seriousRecall=1.0 / tokensPerConfirmedSerious=516458.0 / secondsPerConfirmedSerious=303.3`；R2 `1.0 / 1.0 / 1.0 / 0.4 / 0.5 / 750743.0 / 390.4`；R3 `0.6667 / 0.0 / 0.6667 / 0.4 / 0.0 / null / null`；union `clusters=6 / confirmed=5 / seriousClusters=3 / confirmedSerious=2 / precision=0.8333 / seriousPrecision=0.6667 / actionability=0.8333 / tokens=2421477 / durationSeconds=1333.8 / tokensPerConfirmed=484295.4 / tokensPerConfirmedSerious=1210738.5 / secondsPerConfirmedSerious=666.9`；`unmatchedAdjudication=[]`、`unadjudicatedClusters=[]`、`warnings=[]`。
- **测试**：新增 `impl/mcp/tests/test_ocr_quality.py` 4 测试（跨格式去重+指标、指纹精确合并+ignored/unmatched/未裁定、缺失 run/非法输入、截断告警+service）；全量 Python 74/74、Node 11/11。

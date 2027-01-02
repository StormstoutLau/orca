# opencode 调用持续占用 StrixFold dsv41（cc-switch 显示 opencode → dsv41）

## 现象（2027-01-02，Windows）

- cc-switch 的用量/请求记录中 `app_type=opencode` 持续出现 `model=dsv41`、`request_model=dsv41`。
- 本机 `opencode.exe` 后台服务同时保持 3 条到 `127.0.0.1:18084`（StrixFold 1214 隧道）的连接；
  对应 3 个 `agent-judge-*` 临时目录会话（标题 `D6 rubric and JSON verdict schema` /
  `D6 rubric and conclusion contract`），每个已累积 3.1 万～3.3 万条消息，约每 20 秒一轮
  空内容工具调用循环，持续 30～50 分钟未结束。
- 同期 A 站 halogen Qwen（`127.0.0.1:18083`，`qwen3.8-flash-next`）空闲，用户要求
  opencode 不要争抢 dsv41。

## 排查步骤

1. **确认 cc-switch 是否在路由 opencode**
   - 查 `~/.cc-switch/cc-switch.db` 的 `proxy_request_logs`：`app_type=opencode` 的行全部是
     `provider_id=_opencode_session`、`data_source=opencode_session`，`request_id` 形如
     `opencode_session:ses_...:msg_...` ⇒ 来自 opencode 会话库同步，不是代理流量。
   - `proxy_config` 仅启用 `claude` 代理（15721），无 opencode；`providers` 中 opencode 的
     `local` 与 `strixfold` 均 `is_current=0`；`live-state.json` 无 opencode 条目。
2. **定位实际调用会话**
   - 查 `~/.local/share/opencode/opencode.db`：`session_v2` 最近活跃会话位于
     `%TEMP%\agent-judge-*` 等临时目录，模型均为 `{"id":"dsv41","providerID":"strixfold"}`；
     `session_message` 的 `seq` 已到 3 万+，`data` 中 `content:[]`、`finish` 为工具调用，
     每 ~20 秒一轮 ⇒ 判官会话陷入工具调用死循环，且客户端进程已不存在（孤儿会话）。
3. **核对进程与端口**
   - `opencode.exe`（PID 7088，自 2026-12-28 常驻）`Established` 3 条 → `127.0.0.1:18084`。
   - 隧道：`18084 → 192.168.10.37:18080`（StrixFold 1214 C+B）；`18083 → 192.168.10.33:8080`
     （A 站 halogen Qwen，当时由临时后台 ssh 维持，未在自启脚本中）。
4. **核对 opencode 配置**
   - `~/.config/opencode/opencode.jsonc` 已有两个 provider：
     `local`（`http://127.0.0.1:18083/v1`，`qwen3.8-flash-next`）与
     `strixfold`（`http://127.0.0.1:18084/v1`，`dsv41`），但**没有顶层默认 `model`**；
     `local` 显示名仍写旧的「18082 → C 站 halogen」。
5. **定位默认模型来源**
   - `D:\RPC\ops\station-bin\agent-cli.ps1` 的 `Invoke-Judge` `local` 分支：
     `if (-not $m) { $m = 'strixfold/dsv41' }`，注释基于 2026-12-26 的旧状态
     （当时主控只有 `strixfold` provider）；`agent-judge-<guid>` 临时目录即由该函数创建
     （L6264）。
   - `agent-cli-lib/10-tables.ps1` 的 `JUDGE_TABLE['main']` 仍标 `backend='strixfold:dsv41'`。
6. **验证 A 站网关与 opencode 路由**
   - `POST http://127.0.0.1:18083/v1/chat/completions`（`model=dsv41`）返回 200，
     响应 `model=halogen-qwen3.8-flash-next`（网关忽略请求 model 字段，与 RPC 既有注记一致）。
   - `opencode run -m local/qwen3.8-flash-next` 返回 `> build · qwen3.8-flash-next` + `OK`。

## 归因

1. cc-switch 的 opencode 记录是 opencode 会话日志同步，不参与路由；cc-switch 并未把
   opencode 指向 dsv41。
2. 实际调用方是 RPC `agent-cli` 的判官（`Invoke-Judge` `local` 分支）——默认模型硬编码为
   `strixfold/dsv41`；2026-12-29 opencode 配置重新加入 `local`（18083 → A 站 Qwen）后，
   该默认值未同步更新。
3. 3 个判官会话已陷入工具调用死循环（每 ~20 秒一轮空内容工具调用）且调用方进程已退出，
   后台服务继续执行，形成对 18084 的 3 路并发占用。
4. 18083 隧道未纳入登录自启（自启脚本仅启动 18084），只靠临时 ssh 进程维持，易断。

## 处理方法

1. **改 RPC 判官默认模型**（`D:\RPC\ops\station-bin\agent-cli.ps1` L6256-L6261）：
   `strixfold/dsv41` → `local/qwen3.8-flash-next`，注释同步更新；
   `REVIEW_MAIN_MODEL` 环境变量覆盖仍保留；PowerShell 语法检查 `parse_errors=0`。
2. **opencode 默认模型**（`~/.config/opencode/opencode.jsonc`）：
   - 顶层新增 `"model": "local/qwen3.8-flash-next"`（裸 `opencode run` 默认走 A 站 Qwen）；
   - `local` provider 显示名改为 `A 站 halogen（SSH 隧道 18083 → 192.168.10.33:8080）`。
3. **补 18083 自启隧道**（`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\cc-switch-tunnels.cmd`）：
   增加 `-L 127.0.0.1:18083:127.0.0.1:8080 scott-lau@192.168.10.33` 一行（原仅 18084）。
4. **清理死循环会话**：`opencode session delete` 删除
   `ses_d2fa06cfcffeJ5h1cYkMMCYWM4`、`ses_d2f94d10affefYsADgLNwZB3wQ`、
   `ses_d2f8859a5ffeIYUkoKRsSPd8HA`；opencode 后台服务随之停止（下次调用自动重启并加载新配置）。
5. cc-switch 数据库/配置未改动。

## 验证

- `opencode run`（不带 `-m`）与 `opencode run -m local/qwen3.8-flash-next` 均输出
  `> build · qwen3.8-flash-next` 并返回 `OK`；会话记录模型为
  `{"id":"qwen3.8-flash-next","providerID":"local"}`。
- 删除卡死会话后：`18084` 仅剩 cc-switch 自身进程（PID 18856）的连接，无 opencode 连接；
  cc-switch 的 opencode 同步日志停在 `01:22:02`，之后无新 dsv41 记录；`opencode service status`
  为 `stopped`。

## 备注

- 若调用方显式传 `-m strixfold/dsv41` / `--model strixfold/dsv41`（例如 O-204 pilot 脚本），
  仍会命中 dsv41，需调用方改传 `local/qwen3.8-flash-next` 或 `flash-next`。
- `D:\RPC` 的 `JUDGE_TABLE['main'].backend` 仍标 `strixfold:dsv41`、`flash-next` 仍标
  `c-halogen:qwen3.8-flash-next`（同后端去重元数据已过期）；因该仓工作树有另一会话的未提交
  改动且 golden test 断言该值，本次未动，需与 RPC 侧测试一并更新。
- cc-switch 的 opencode `local` provider 显示名仍为旧「18082 → C 站 halogen」，仅展示用途，
  本次未改 cc-switch。
- OCR 自身配置（`~/.opencodereview/config.json`）已直连 `18083`（`timeout_sec=900`），
  不经 cc-switch，也不使用 dsv41。

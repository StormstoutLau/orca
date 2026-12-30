# CodeBuddy CLI 经 localhost:1080 代理导致 502 会话中断

## 现象（2026-12-30，Windows 10）

CodeBuddy Code CLI（`@tencent-ai/codebuddy-code` 2.192.0）在 Shadowsocks 4.4.1.0
PAC 模式下发起模型请求失败，会话反复中断：

```text
502 安全连接建立失败：可能被防火墙或代理拦截了 HTTPS 流量
（Client network socket disconnected before secure TLS connection was established）
(proxy: http://localhost:1080 -> https://www.codebuddy.ai)
```

日志 `~/.codebuddy/logs/2026-12-30/orca-main__*.log` 中从 13:48 起共出现 29 次
`Connection-level failure`（`ECONNRESET`，attempt 1/3～3/3）。

## 根因

1. **PAC 模式下注册表仍保留手动代理。** 切换 PAC（14:56/15:01 重启 Shadowsocks，
   `pac.txt` 于 14:59 修改）后，CodeBuddy 日志在 15:02:20、15:03:39 仍记录
   `[ProxyResolver] OS proxy detected: localhost:1080 bypass=[*.local,...]`。
   `ss_win_temp/user-wininet.json` 同时存在 `Flags=1`、`ProxyServer=localhost:1080`
   与 `PacUrl=http://127.0.0.1:1080/pac?...`。
2. **CodeBuddy 在 Windows 上不读取 PAC。** `detectWindows()` 只检查
   `ProxyEnable == 0x1`，随后读取 `ProxyServer`/`ProxyOverride`，完全忽略
   `AutoConfigURL`。因此 `pac.txt` 中为 `.codebuddy.ai` 等域名添加的 DIRECT
   规则不会生效，CodeBuddy 仍把 `http://localhost:1080` 当 HTTP 代理使用。
3. **端口协议不匹配。** 1080 是 Shadowsocks 的本地 SOCKS5 端口；HTTP 代理由
   privoxy 提供在 `127.0.0.1:7353`（见 `ss_win_temp/privoxy_*.conf`）。
   CodeBuddy 向 1080 发送 HTTP 代理请求后对端断开，表现为 TLS 握手前
   `ECONNRESET`，即 502 安全连接建立失败。
4. **重试直连成功但耗时过长。** 失败后日志出现
   `[HttpProxyInterceptor] proxy unreachable (source=system), clearing and retrying direct`，
   改直连后成功，但单次请求约 94 秒，期间 SSE 断开，用户侧表现为会话中断。

直连验证：`curl --noproxy "*" https://www.codebuddy.ai/` 返回 HTTP 200（0.56s）。

## 修复

新建 `C:\Users\Peng\.workbuddy\settings.json`：

```json
{
  "http.proxySupport": "off"
}
```

`ProxyResolver.resolve()` 优先读取该文件，`http.proxySupport: "off"` 返回
`source: "config-direct"`，跳过环境变量与 OS 代理探测。

## 验证

写入后无需重启进程（按文件 mtime 热加载），日志在 15:15:14 出现：

```text
[ProxyResolver] resolved from config: explicit DIRECT (proxySupport=off)
```

之后 `OS proxy detected`、`HttpProxyInterceptor`、`Connection-level failure` 均为 0 条，
本轮模型请求正常完成。

## 备注

- 若希望 CodeBuddy 走代理，应配置 `"http.proxy": "http://127.0.0.1:7353"`（privoxy
  HTTP 端口），而不是 1080。
- 仅切换 Shadowsocks 全局/PAC 模式无效：两种模式都会留下
  `ProxyServer=localhost:1080`，CodeBuddy 都会命中。
- 修改 `pac.txt` 的 DIRECT 规则对 CodeBuddy 无效，因为其 Windows 探测不解析 PAC。

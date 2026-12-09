<div align="center">

# Arknights-MCP

**基于 MAA 改造的明日方舟 MCP：为 AI 提供一个轻量的 Windows 读图与输入接口**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![MCP](https://img.shields.io/badge/Protocol-MCP%20(stdio)-2ea44f.svg)](https://modelcontextprotocol.io/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Python%203.12-0078d4.svg)](https://www.python.org/)

</div>

## 为什么做这个项目？

从让 AI 玩《杀戮尖塔》开始，我们想试试：如果模型能看见《明日方舟》的当前界面，它能不能读懂局势、解释自己的选择，再决定下一步？这个项目把窗口截图、点击和拖动做成几项简单的 MCP 工具，让你把精力放在策略和交互上，不必先写一整套固定脚本。

第一次用，建议先问一句：

> 只看当前界面，告诉我在哪一页，不要点击。

截图和输入由 [MaaFramework](https://github.com/MaaXYZ/MaaFramework) 提供；本仓库实现 MCP 接入、窗口校验与输入限制。不包含 MAA 的自动作战、公招识别或日常任务流程。这是独立的社区实验，不是鹰角或 MAA 官方项目。

## 安装与接入

需要 Windows、Python 3.12、原生 PC 客户端和支持本地 stdio 的 MCP 客户端。在仓库目录打开 PowerShell：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

以 Codex 为例，把下面这段合并到自己的 `config.toml`，换掉三个绝对路径，不要覆盖已有配置。也可用仓库里的[配置模板](codex-config.toml.example)。

```toml
[mcp_servers.arknights]
command = "D:/path/to/arknights-maa-mcp/.venv/Scripts/python.exe"
args = [
  "-I",
  "D:/path/to/arknights-maa-mcp/arknights_mcp.py",
  "--game",
  "D:/path/to/Arknights/Arknights.exe"
]
```

打开游戏，保持窗口未最小化，重载 MCP 客户端。先调用 `status` 看窗口是否可用，再用 `screenshot` 读图。其他支持本地 stdio 的客户端可以用同样的命令和参数。

默认是只读模式。确认已获授权并希望开放输入时，在 `args` 末尾加上 `--enable-input`，然后重启 MCP。如果 `input_enabled` 是 `false`，说明仍在只读模式。已开启输入但 `input_ready` 是 `false` 时，检查游戏和 MCP 的权限是否一致。游戏权限更高时不能输入，可以保持普通权限尝试截图；找到窗口不代表一定能取图。

## 读图和操作

| 工具 | 用途 |
| :--- | :--- |
| `status` | 查看游戏窗口、尺寸和输入是否就绪。 |
| `screenshot` | 读取当前画面，返回截图、尺寸和 `frame_id`。 |
| `click`（可选） | 点击截图上的一点，返回操作后的新画面。 |
| `swipe`（可选） | 在游戏窗口内拖动，返回操作后的新画面。 |

坐标以返回的截图为准，左上角是 `(0, 0)`，不是桌面坐标。截图编号 30 秒有效，只能用于一笔输入。切页、改窗口尺寸或重启游戏后请重新截图。编号能限制旧帧重用，但不知道游戏画面有没有突变；若输入结果不明，先看新画面，不要重复发送。

## 权限与隐私

MCP 走本机 stdio，不监听 HTTP。它只匹配启动时指定的游戏路径和窗口，不接收任意窗口句柄或脚本。截图会返回给调用客户端；如果客户端连接云端模型，画面仍可能离开本机。

请遵守[《明日方舟》游戏使用许可及服务协议](https://user.hypergryph.com/protocol/plain/ak/service)。仓库开源不代表游戏运营方授权自动化，也不保证使用不会影响账号。项目不分发游戏素材、账号截图或第三方二进制。

## 测试与来源

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_arknights_mcp
```

测试覆盖默认只读、坐标越界、截图过期、重复输入、权限和窗口变化。测试使用模拟画面，不点击实际游戏。公开版不带管理员输入助手。

项目自写部分以 [MIT](LICENSE) 发布；MaaFramework、MAA 与其他依赖的角色和许可证见[第三方声明](THIRD_PARTY_NOTICES.md)。

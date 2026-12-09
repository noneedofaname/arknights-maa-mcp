# Arknights MCP: Let AI see the game and decide what to do next

[简体中文](README.md) | **English**

> An independent community experiment, not an official Hypergryph or MAA project. Read-only by default; input is opt-in.

Can it play Arknights for you? Not at the push of a button. It gives an AI client eyes and, if you enable input, a mouse. The AI can look at the game window, tell you what it sees, and click or drag when you ask.

## What you can do

- **Look:** Ask the AI which screen you're on, what buttons are available, or what the current situation looks like.
- **Think:** Talk through the next move. For example, “Which button starts recruitment?” or “Why would you pick that option?”
- **Click or drag:** With input enabled, the AI uses the latest screenshot's `frame_id` and coordinates, then gets a fresh screenshot to check the result.

The project is for step-by-step interactions and experiments with AI making decisions from a game screen. It doesn't include farming routines, automatic recruitment recognition, daily chores, memory reading, or an autoplay script.

We started with AI playing *Slay the Spire*. That made us curious: given only the Arknights screen, could a model make sense of what was happening and explain its next move? Start in read-only mode with a prompt like:

> Just look at the current screen and tell me where I am. Don't click anything.

## How it works

```text
AI client ↔ Local MCP server ↔ MaaFramework ↔ Arknights window
```

[MaaFramework](https://github.com/MaaXYZ/MaaFramework) captures the window and sends mouse input. This repo provides the MCP interface, selects the game window, maps coordinates, and checks that the screenshot is recent. The server offers **Tools** over local stdio. It doesn't define **Resources** or **Prompts**. See the [MCP architecture overview](https://modelcontextprotocol.io/docs/learn/architecture).

### What the AI sees and how many tokens it uses

A capture returns a JPEG plus the frame ID, dimensions, and coordinate origin. In a development test, a 1600×900 game window produced a 1280×720 screenshot. This is a series of still images, not a video stream or a feed of game state. The model works out which buttons it can see and whether the last action worked.

The MCP server doesn't call a model. When a client sends a screenshot to a vision model, that image contributes to the model's input. At 1280×720, [GPT-6 Astra's API image rules](https://developers.openai.com/api/docs/guides/images-vision#calculating-costs) give an estimate of **1,104 image input tokens per screenshot** at the original size. A sequence such as opening recruitment, choosing to expedite, and confirming would return four images including the initial screenshot: **about 4,400 image input tokens**, before text, reasoning, or retries. This is an API estimate, not a measurement of Codex usage or its five-hour allowance.

## Quick start

You'll need Windows, Python 3.12, the native Arknights PC client, and an MCP client that supports local stdio servers. In PowerShell, from the repo root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For Codex, merge this block into your existing `config.toml` and replace the three absolute paths. See the [config template](codex-config.toml.example).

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

Open Arknights, keep the game window restored, and reload the MCP client. Call `status` first, then `screenshot`. Other stdio MCP clients can use the same command and arguments.

If you intend to allow input and are authorized to do so, append `"--enable-input"` to the `args` array and restart the MCP server. If `input_enabled` is false, you're still in read-only mode. If input is enabled but `input_ready` is false, check whether the game and MCP server are running at the same Windows privilege level. The server won't elevate. With a higher-privilege game window, you can still try `screenshot` in read-only mode; finding a window doesn't guarantee capture will work.

## Tools

| Tool | What it does |
| --- | --- |
| `status` | Reports whether the game window is available, its size, and whether input is ready. |
| `screenshot` | Returns a screenshot, its dimensions, and a `frame_id`. |
| `click` (optional) | Clicks a point on the screenshot and returns a fresh image. |
| `swipe` (optional) | Drags between two points in the game window and returns a fresh image. |

Coordinates are relative to the returned image, with `(0, 0)` at its top left. A frame ID is valid for 30 seconds and can be used for only one input. Take a fresh screenshot after a page change, window resize, or game restart. The frame ID can't tell whether the game screen changed on its own. If the outcome is unclear, look again before sending more input.

## Permissions and privacy

The MCP server uses local stdio and doesn't listen over HTTP. It only targets the game executable selected at startup and doesn't accept arbitrary window handles or scripts. It returns screenshots to the calling client. If that client uses a cloud model, the images may leave your machine.

Follow the [Arknights game service agreement](https://user.hypergryph.com/protocol/plain/ak/service). The project's open-source license doesn't grant permission to automate the game. The repository does not ship game assets, account screenshots, or third-party binaries.

## Tests and credits

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_arknights_mcp
```

The tests use synthetic frames and do not interact with a running game. They cover the read-only default, coordinate bounds, frame expiry and reuse, permissions, and window changes. The public version does not include the development version's UAC helper.

Code written for this repo is under the [MIT License](LICENSE). See [Third-party notices](THIRD_PARTY_NOTICES.md) for the roles and licenses of MaaFramework, MAA, and other dependencies.

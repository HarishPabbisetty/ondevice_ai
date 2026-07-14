# Offline Agent

Offline Agent is a Python desktop application for running private, on-device AI models. It provides a ChatGPT-style chat interface, device-aware GGUF model recommendations, live usage monitoring, configurable themes, and experimental Model Context Protocol (MCP) integration.

> [!IMPORTANT]
> This project is currently an early preview. Local chat and model management are usable, but MCP interoperability and packaged installers should be tested carefully before production use.

## Features

- Native PySide6 desktop interface with Chat, Usage, Settings, Models, and MCP tabs
- Local GGUF inference through `llama-cpp-python`
- Device-aware model catalog and Hugging Face downloads
- Automatic loading of the selected default model
- Streaming/typewriter responses with Markdown, code blocks, and copy actions
- Persistent chat sessions and per-query token usage
- CPU and memory activity monitoring
- Estimated savings from using local rather than cloud inference
- Classic and blue/cyan Glass themes
- Optional OpenRouter cloud inference
- Experimental local and remote MCP client support
- Local MCP server entry point for exposing Offline Agent to compatible clients

## Screens and data privacy

Downloaded models, settings, conversations, usage data, and logs are local to the device. The application only uses the internet when downloading a model or when the user explicitly selects a remote service such as OpenRouter or a remote MCP server.

The default application-data directory is:

- macOS/Linux: `~/.edgeagent/`
- Windows: `%USERPROFILE%\.edgeagent\`

The current development build also writes chat-session files to the repository's `chat/` folder. This folder is excluded from Git so personal prompts are not uploaded accidentally.

## Requirements

- Python 3.10 or newer (3.11 recommended)
- macOS, Windows, or Linux
- Enough free disk space for the selected GGUF model
- A C/C++ toolchain may be required if `llama-cpp-python` does not provide a compatible wheel

Local inference performance depends on the model, quantization, RAM, CPU, and available GPU acceleration.

## Development setup

Clone the repository and enter its directory:

```bash
git clone https://github.com/YOUR-USERNAME/offline-agent.git
cd offline-agent
```

Create and activate a virtual environment.

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start the application:

```bash
python app.py
```

## First use

1. Open the **Models** tab.
2. Choose a model marked as a good fit for the device.
3. Download it and set it as the default model.
4. Return to **Chat**. The default installed model should load automatically.
5. Enter a message and wait for local generation to begin.

Models are stored in `~/.edgeagent/models/` by default. Catalog entries are not treated as installed unless the expected GGUF file exists locally and is larger than the minimum validity threshold.

## OpenRouter

OpenRouter is optional. Add an API key and model identifier under **Settings**, then choose the OpenRouter entry in Chat. Selecting it sends prompts and conversation context to the configured remote provider.

The current preview stores application settings in `~/.edgeagent/settings.json`. Do not distribute that file or commit it to Git, because it may contain an OpenRouter key. Secure OS-keychain storage is planned for a later release.

## MCP support

The MCP tab supports two experimental workflows:

- Connect external MCP servers so their discovered tools can be included in Chat.
- Copy a local server configuration for an MCP-compatible IDE or client.

Local command-based servers require their command to be installed and available on `PATH`. Remote HTTP servers do not require Node.js. Some remote MCP services may require OAuth, special headers, or Streamable HTTP behavior that is not fully implemented in this preview.

## Build a macOS disk image

Install build dependencies and run the build script:

```bash
chmod +x build_macos.sh
./build_macos.sh
```

The script uses PyInstaller and creates:

```text
dist/Offline-Agent-Setup.dmg
```

The generated app is ad-hoc signed. Public distribution normally requires an Apple Developer ID signature and notarization.

## Windows packaging status

The application code is largely cross-platform, including NVIDIA detection through `nvidia-smi`, but a Windows installer script is not included yet. Before publishing a Windows release, add and test:

- A Windows-specific PyInstaller build
- A `.ico` application icon
- An Inno Setup or comparable installer definition
- CPU and optional CUDA inference builds
- Clean-machine Windows 10/11 installation tests
- Windows-native application-data and credential storage

## Project structure

```text
app.py                     Application entry point
setup_app.py               PySide6 setup wizard used by the macOS package
build_macos.sh             macOS PyInstaller/DMG build script
assets/                    Application artwork
edgeagent/device.py        Hardware detection and model sizing
edgeagent/models.py        Model catalog, status, and downloads
edgeagent/runtime.py       Local/cloud inference and agent behavior
edgeagent/storage.py       Settings and usage persistence
edgeagent/mcp_client.py    MCP client transports and tool discovery
edgeagent/mcp_server.py    Local MCP server entry point
edgeagent/ui.py            PySide6 application interface
```

## Before opening a pull request

Run the syntax check:

```bash
python -m compileall -q app.py setup_app.py edgeagent
```

Then verify manually:

- The application opens and closes cleanly.
- A downloaded GGUF model is detected correctly.
- Chat retains context and saves its session.
- Copying a response does not create a new session.
- CPU/RAM graphs update.
- Logs respect the selected level and directory.
- Classic and Glass themes render all tabs correctly.
- Secrets, chats, logs, models, and build output are absent from the staged Git files.

## Security and responsible use

- Review external model licenses before redistributing models.
- Treat third-party GGUF files and MCP servers as untrusted dependencies.
- MCP tools can access files or external services depending on their implementation.
- Never commit `settings.json`, API keys, chat history, logs, or downloaded models.
- Do not expose the local MCP server to an untrusted network without authentication and authorization controls.

## Contributing

Issues and pull requests are welcome. Please describe the operating system, Python version, hardware, model filename, and relevant sanitized logs when reporting a problem.

## License

No repository-level license file is included yet. Add a `LICENSE` file before accepting external contributions or redistributing the project. Model files remain subject to their publishers' individual licenses.

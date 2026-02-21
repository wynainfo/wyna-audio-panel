# Wyna Audio Panel

A terminal-based remote control for [VLC media player](https://www.videolan.org/), built with Python and curses for Windows. Manage your media library, control playback, and browse streams/files — all from the terminal.

![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)

![Wyna Audio Panel Screenshot](https://github.com/wynainfo/wyna-audio-panel/blob/main/screenshots/main-ui.jpg?raw=true)

## Why?

We wanted a simple, keyboard-driven interface to control VLC running on a Raspberry Pi without leaving the terminal. Existing solutions were either too complex or lacked features. Wyna Audio Panel is designed to be lightweight, intuitive, and focused on core media control features.

## Features

- **Media library** with categories (streams, files, playlists) and inline editing
- **Playback controls** — play, pause, stop, seek, volume, repeat, loop, shuffle
- **Focus-based navigation** — Tab between panels, arrows within them
- **Config editor** — change server connection without leaving the TUI
- **Command bar** (F12) — quick commands like `stats`, `config`, `new`, `edit`, `delete`
- **Menu overlay** (F10) with keyboard shortcuts
- **Scrollable help** (F1) for help, lists all keybindings
- **Server support** includes scripts to run VLC in server mode on Windows, Linux, or macOS

## Requirements

- Windows Terminal (cmd, PowerShell, Windows Terminal) with UTF-8 encoding
- **VLC media player** running anywhere with the HTTP API enabled

## Quick Start

### 1. Start VLC with the HTTP API

Use one of the provided server scripts:

Windows: `server\start-vlc.bat` 
Linux: `server/start-vlc.sh` 
macOS: `server/start-vlc-macos.command` 

These scripts auto-detect VLC's install location and start it with the HTTP interface on port `8080` (password: `vlc`). Override with environment variables:

```bash
VLC_HTTP_PORT=9090 VLC_HTTP_PASSWORD=secret ./server/start-vlc.sh
```

### 2. Run the client

The client is a standalone executable built with PyInstaller. Download the latest release for your platform from the Releases page and run it!

### 3. Alternatively, run from source

```bash
python -m venv venv

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

```bash
python main.py
```

The client connects to VLC at `127.0.0.1:8080` by default. Press **Alt+C** to open the config editor and change the server address, port, or password.

## Keybindings

### General

| Key | Action |
|-----|--------|
| `Tab` / `Shift+Tab` | Cycle focus between panels |
| `Arrow keys` | Navigate within focused panel |
| `Enter` / `Space` | Activate |
| `F1` | Help overlay |
| `F2` | Edit selected library item |
| `F10` | Menu |
| `F12` | Command bar |
| `Ctrl+Q` | Exit |

### Playback

| Key | Action |
|-----|--------|
| `Space` | Toggle play/pause |
| `+` / `-` | Volume up/down |
| `Alt+Space` | Stop |
| `Alt+R` | Toggle repeat |
| `Alt+O` | Toggle loop |
| `Alt+X` | Toggle shuffle |

### Library

| Key | Action |
|-----|--------|
| `<` / `>` | Switch category (streams/files/playlists) |
| `Enter` | Play selected item |
| `Alt+0`–`9` | Quick-play item by number |
| `Alt+N` | New item |
| `Del` | Delete item |

### Command Bar

Open with `F12`, then type a command:

`stats` `help` `config` `new` `edit` `delete` `menu` `exit`

## Configuration

Settings are stored in `config.json` (auto-created on first run):

```json
{
  "server": "127.0.0.1",
  "port": 8080,
  "user": "",
  "password": "vlc",
  "default_filter": "stream",
  "default_focus": "nothing"
}
```

| Field | Description |
|-------|-------------|
| `server` | VLC host address |
| `port` | VLC HTTP API port |
| `user` | HTTP auth username (usually empty) |
| `password` | HTTP auth password (matches `--http-password`) |
| `default_filter` | Library tab on startup: `stream`, `file`, or `playlist` |
| `default_focus` | Focused panel on startup: `nothing`, `timebar`, `volume`, `transport`, or `library` |

Media items are stored in `media.json`.

## Project Structure

```
main.py              Main loop, threads, curses setup
input_handlers.py    All keyboard/input handling
ui.py                Layout, header, draw_interface
ui_primitives.py     Shared drawing primitives (box, text field, cursor)
overlays.py          Stats, help, config, edit, menu overlays
appdata.py           Application state and media persistence
vlc_api.py           VLC HTTP API client
config.py            Config file loading and validation
snake.py             Snake game (easter egg)
server/              Scripts to start VLC with the HTTP API
```

## Terminal Size

Minimum terminal size is **46 columns x 15 rows**. The UI scales to fill larger terminals — a wider window gives more room for the library panel and now-playing text.

## License

MIT

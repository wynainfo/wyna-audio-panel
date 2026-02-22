# Wyna Audio Panel

A terminal-based remote control for [VLC media player](https://www.videolan.org/), built with Python and curses. Manage your media library, control playback, and browse streams/files — all from the terminal. Runs on Linux, macOS, and Windows.

![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)

![Wyna Audio Panel Screenshot](https://github.com/wynainfo/wyna-audio-panel/blob/main/screenshots/main-ui.png?raw=true)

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
- **Server support** includes scripts to run VLC in server mode on Linux, macOS, or Windows

## Requirements

- A terminal emulator with UTF-8 support
- **VLC media player** running on any OS with the HTTP API enabled

### If running from source:
- Python 3.8+
- Python venv and pip

## Quick Start

### Run the client

Simply download the latest release for your platform from the [Releases](https://github.com/wynainfo/wyna-audio-panel/releases) page and run the executable.

### Run the client from source

```bash
# Linux / macOS
chmod +x run.sh
./run.sh

# Windows
run.bat
```

On first run, a virtual environment is created and dependencies are installed.

### Start VLC with the HTTP API

Use one of the provided server scripts:

| Platform | Script |
|----------|--------|
| Linux | `server/start-vlc.sh` |
| macOS | `server/start-vlc-macos.command` |
| Windows | `server\start-vlc.bat` |

These scripts auto-detect VLC's install location and start it with the HTTP interface on port `8080` (password: `vlc`).

On Linux/macOS, override with environment variables:

```bash
VLC_HTTP_PORT=9090 VLC_HTTP_PASSWORD=secret ./server/start-vlc.sh
```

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
| `Ctrl+C` | Exit |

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

## Terminal Size

Minimum terminal size is **46 columns x 15 rows**. The UI scales to fill larger terminals — a wider window gives more room for the library panel and now-playing text.

## License

MIT

#!/bin/bash
#
# Start VLC with HTTP API for Wyna Audio Panel
# Works on Linux and macOS
#

PORT=${VLC_HTTP_PORT:-8080}
PASSWORD=${VLC_HTTP_PASSWORD:-vlc}

# --- Detect OS ---
OS="$(uname -s)"

# --- Find VLC ---
VLC_BIN=""

case "$OS" in
    Linux)
        if command -v vlc &>/dev/null; then
            VLC_BIN="vlc"
        elif command -v cvlc &>/dev/null; then
            VLC_BIN="cvlc"
        elif [ -x /usr/bin/vlc ]; then
            VLC_BIN="/usr/bin/vlc"
        elif [ -x /snap/bin/vlc ]; then
            VLC_BIN="/snap/bin/vlc"
        elif [ -x /usr/bin/flatpak ] && flatpak list 2>/dev/null | grep -q org.videolan.VLC; then
            VLC_BIN="flatpak run org.videolan.VLC"
        fi
        ;;
    Darwin)
        if command -v vlc &>/dev/null; then
            VLC_BIN="vlc"
        elif [ -x /Applications/VLC.app/Contents/MacOS/VLC ]; then
            VLC_BIN="/Applications/VLC.app/Contents/MacOS/VLC"
        fi
        ;;
    *)
        echo "ERROR: Unsupported operating system: $OS"
        echo "Use start-vlc.bat for Windows."
        exit 1
        ;;
esac

if [ -z "$VLC_BIN" ]; then
    echo "============================================"
    echo "  ERROR: VLC media player not found!"
    echo "============================================"
    echo ""
    case "$OS" in
        Linux)
            echo "Install VLC using your package manager:"
            echo ""
            echo "  Ubuntu/Debian:  sudo apt install vlc"
            echo "  Fedora:         sudo dnf install vlc"
            echo "  Arch:           sudo pacman -S vlc"
            echo "  Snap:           sudo snap install vlc"
            echo "  Flatpak:        flatpak install org.videolan.VLC"
            ;;
        Darwin)
            echo "Install VLC on macOS:"
            echo ""
            echo "  Homebrew:       brew install --cask vlc"
            echo "  Download:       https://www.videolan.org/vlc/download-macosx.html"
            ;;
    esac
    echo ""
    exit 1
fi

# --- Detect graphical environment ---
HAS_DISPLAY=false

case "$OS" in
    Linux)
        if [ -n "$DISPLAY" ] || [ -n "$WAYLAND_DISPLAY" ]; then
            HAS_DISPLAY=true
        fi
        ;;
    Darwin)
        # macOS always has a GUI unless running via SSH without forwarding
        if [ -n "$DISPLAY" ] || command -v open &>/dev/null; then
            HAS_DISPLAY=true
        fi
        ;;
esac

# --- Start VLC ---
echo "============================================"
echo "  Wyna Audio Panel - VLC Server"
echo "============================================"
echo ""
echo "  HTTP API port:  $PORT"
echo "  Password:       $PASSWORD"
echo ""
echo "  Firewall: Make sure TCP port $PORT is open"
echo "  for inbound connections."
echo ""
case "$OS" in
    Linux)
        echo "    ufw:       sudo ufw allow ${PORT}/tcp"
        echo "    firewalld: sudo firewall-cmd --add-port=${PORT}/tcp --permanent"
        echo "    iptables:  sudo iptables -A INPUT -p tcp --dport ${PORT} -j ACCEPT"
        ;;
    Darwin)
        echo "    Allow in: System Settings > Network > Firewall > Options"
        echo "    Or disable temporarily: sudo pfctl -d"
        ;;
esac
echo ""

if [ "$HAS_DISPLAY" = true ]; then
    echo "  Mode:           GUI + HTTP"
    echo ""
    echo "Starting VLC..."
    $VLC_BIN \
        --extraintf http \
        --http-port "$PORT" \
        --http-password "$PASSWORD" \
        "$@"
else
    echo "  Mode:           Headless (HTTP only)"
    echo ""
    echo "Starting VLC (headless)..."
    $VLC_BIN \
        --intf http \
        --http-port "$PORT" \
        --http-password "$PASSWORD" \
        --no-video \
        "$@"
fi

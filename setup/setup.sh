#!/usr/bin/env bash
set -e

cd "$(dirname "$0")/.."

echo "=== Wyna Audio Panel - Setup ==="
echo

if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not installed."
    echo "Install it with your package manager, e.g.:"
    echo "  sudo apt install python3 python3-venv   (Debian/Ubuntu)"
    echo "  sudo dnf install python3                 (Fedora)"
    echo "  brew install python                      (macOS)"
    exit 1
fi

echo "Creating virtual environment..."
python3 -m venv venv

echo "Installing dependencies..."
venv/bin/pip install -r requirements.txt

echo
echo "Setup complete!"

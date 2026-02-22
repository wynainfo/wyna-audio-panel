#!/usr/bin/env bash
set -e

echo "=== Wyna Audio Panel - Build Script ==="
echo

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup first..."
    echo
    ./setup/setup.sh
fi

source venv/bin/activate

pip install pyinstaller > /dev/null 2>&1

echo "Building executable..."
pyinstaller --onefile --name wyna-audio-panel --console --clean client/main.py

echo
if [ -f "dist/wyna-audio-panel" ]; then
    echo "Copying server scripts..."
    cp -r server dist/server
    echo
    echo "Build successful: dist/"
    echo "  wyna-audio-panel"
    echo "  server/"
else
    echo "Build failed. Check output above for errors."
fi

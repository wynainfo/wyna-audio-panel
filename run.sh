#!/usr/bin/env bash
set -e

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Running setup first..."
    echo
    ./setup/setup.sh
fi

source venv/bin/activate
python3 client/main.py

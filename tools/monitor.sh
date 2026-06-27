#!/bin/bash
# monitor.sh — serial monitor для ESP32
# Использование: ./monitor.sh [PORT]

set -e
PORT="${1:-${ESP32_PORT:-/dev/ttyUSB0}}"
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
VENV_DIR="$PROJECT_DIR/.venv"

if [ ! -d "$VENV_DIR" ]; then
    echo "🔧 Creating venv..."
    uv venv "$VENV_DIR"
    "$VENV_DIR/bin/pip" install mpremote
fi
export PATH="$VENV_DIR/bin:$PATH"

echo "📡 ESP32 Serial Monitor on $PORT (Ctrl+] to exit)"
mpremote connect "$PORT" resume repl

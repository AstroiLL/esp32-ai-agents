#!/bin/bash
# flash.sh — прошивка ESP32-S3 DevKitC-1 N16R8 MicroPython + загрузка кода
#
# Использование:
#   ./flash.sh                    # полная прошивка (firmware + код)
#   ./flash.sh --firmware         # только MicroPython firmware
#   ./flash.sh --code             # только загрузка кода агента
#   ./flash.sh --monitor          # serial monitor (REPL)
#   ./flash.sh --erase            # полная очистка flash
#
# Требует: esptool, mpremote (ставятся в venv автоматически)
# Плата: ESP32-S3 DevKitC-1 N16R8 (16MB Flash, 8MB Octal PSRAM)

set -e

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
VENV_DIR="$PROJECT_DIR/.venv"
PORT="${ESP32_PORT:-/dev/ttyACM0}"
DEVICE="${ESP32_DEVICE:-}"
# Firmware variant: use SPIRAM_OCT for boards with Octal PSRAM (e.g. GOOUUU ESP32-S3-CAM)
# Standard ESP32_GENERIC_S3 is for boards without PSRAM or with Quad PSRAM.
FW_VARIANT="${ESP32_FW_VARIANT:-ESP32_GENERIC_S3}"  # or ESP32_GENERIC_S3-SPIRAM_OCT
if [ "$FW_VARIANT" = "ESP32_GENERIC_S3-SPIRAM_OCT" ]; then
    FW_URL="https://micropython.org/resources/firmware/ESP32_GENERIC_S3-SPIRAM_OCT-20260406-v1.28.0.bin"
    FW_FILE="$PROJECT_DIR/.firmware-ESP32_GENERIC_S3-SPIRAM_OCT-v1.28.0.bin"
else
    FW_URL="https://micropython.org/resources/firmware/ESP32_GENERIC_S3-20260406-v1.28.0.bin"
    FW_FILE="$PROJECT_DIR/.firmware-ESP32_GENERIC_S3-20260406-v1.28.0.bin"
fi

# --- venv ---
if [ ! -d "$VENV_DIR" ] || [ ! -f "$VENV_DIR/bin/python" ]; then
    echo "🔧 Creating venv..."
    uv venv "$VENV_DIR"
    uv pip install --python "$VENV_DIR/bin/python" esptool mpremote
fi
export PATH="$VENV_DIR/bin:$PATH"
PYTHON="$VENV_DIR/bin/python"
MPREMOTE="$VENV_DIR/bin/mpremote"

# --- helpers ---
wait_for_port() {
    echo "⏳ Waiting for $PORT..."
    for i in $(seq 1 20); do
        if [ -e "$PORT" ]; then
            echo "✅ Found $PORT"
            return 0
        fi
        sleep 0.5
    done
    echo "❌ $PORT not found. Plug in ESP32-S3 and/or set ESP32_PORT=/dev/ttyXXX"
    exit 1
}

detect_port() {
    # Try common ports for ESP32-S3
    for p in /dev/ttyACM0 /dev/ttyACM1 /dev/ttyUSB0 /dev/ttyUSB1; do
        if [ -e "$p" ]; then
            PORT="$p"
            echo "📌 Auto-detected: $PORT"
            return 0
        fi
    done
    echo "❌ No serial port found"
    exit 1
}

# Auto-detect port if default not found
if [ ! -e "$PORT" ]; then
    detect_port
fi

case "${1:-all}" in
    --erase)
        wait_for_port
        echo "🧹 Erasing flash..."
        $PYTHON -m esptool --port "$PORT" erase_flash
        echo "✅ Flash erased"
        ;;

    --firmware|all)
        wait_for_port
        if [ ! -f "$FW_FILE" ]; then
            echo "📦 Downloading MicroPython firmware..."
            curl -L -o "$FW_FILE" "$FW_URL"
        else
            echo "📦 Using cached firmware: $FW_FILE"
        fi

        echo "⚡ Erasing flash..."
        $PYTHON -m esptool --port "$PORT" erase_flash

        echo "⚡ Flashing firmware (ESP32-S3 N16R8)..."
        $PYTHON -m esptool --port "$PORT" --baud 460800 \
            --chip esp32s3 \
            write_flash 0x0 "$FW_FILE"
        echo "✅ Firmware flashed"
        ;;&

    --code|all)
        wait_for_port
        CONFIG_SRC="$PROJECT_DIR/micropython/config.py"
        if [ -n "$DEVICE" ]; then
            CONFIG_SRC="$PROJECT_DIR/devices/$DEVICE/config.py"
            if [ ! -f "$CONFIG_SRC" ]; then
                echo "❌ Device config not found: $CONFIG_SRC"
                exit 1
            fi
            echo "📌 Using device config: devices/$DEVICE/config.py"
        fi

        echo "📁 Uploading agent code..."
        $MPREMOTE connect "$PORT" exec "import os; os.mkdir('skills') if 'skills' not in os.listdir() else None" 2>/dev/null || true
        $MPREMOTE connect "$PORT" exec "import os; os.mkdir('umqtt') if 'umqtt' not in os.listdir() else None" 2>/dev/null || true
        $MPREMOTE connect "$PORT" cp "$PROJECT_DIR/micropython/main.py" :
        $MPREMOTE connect "$PORT" cp "$CONFIG_SRC" :config.py
        $MPREMOTE connect "$PORT" cp "$PROJECT_DIR/micropython/agent.py" :
        $MPREMOTE connect "$PORT" cp "$PROJECT_DIR/micropython/boot.py" :
        $MPREMOTE connect "$PORT" cp "$PROJECT_DIR/micropython/skills/__init__.py" :skills/
        $MPREMOTE connect "$PORT" cp "$PROJECT_DIR/micropython/skills/gpio.py" :skills/
        $MPREMOTE connect "$PORT" cp "$PROJECT_DIR/micropython/skills/system.py" :skills/
        $MPREMOTE connect "$PORT" cp "$PROJECT_DIR/micropython/skills/rgb.py" :skills/
        $MPREMOTE connect "$PORT" cp "$PROJECT_DIR/micropython/skills/ota.py" :skills/
        $MPREMOTE connect "$PORT" cp "$PROJECT_DIR/micropython/skills/registry.py" :skills/
        $MPREMOTE connect "$PORT" cp "$PROJECT_DIR/micropython/lib/simple.py" :umqtt/
        echo "✅ Code uploaded"
        ;;

    --monitor)
        wait_for_port
        echo "📡 Serial monitor on $PORT (Ctrl+] to exit)..."
        $MPREMOTE connect "$PORT" resume repl
        ;;

    *)
        echo "Usage: $0 [--erase|--firmware|--code|--monitor|all]"
        echo ""
        echo "  --erase     Полная очистка flash"
        echo "  --firmware  Прошить MicroPython"
        echo "  --code      Загрузить код агента"
        echo "  --monitor   Serial monitor (REPL)"
        echo "  all         firmware + code (по умолчанию)"
        exit 1
        ;;
esac

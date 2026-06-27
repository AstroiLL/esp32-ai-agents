#!/bin/bash
# gen-passwd.sh — генерация/обновление password файла для Mosquitto
# Пароль берётся из ../.env (MQTT_PASS), не передаётся в параметрах.
# Использование: ./gen-passwd.sh [user]  (по умолчанию user=esp32)
set -e
cd "$(dirname "$0")"

USER="${1:-esp32}"

# Загрузить пароль из .env
ENV_FILE="../.env"
if [ ! -f "$ENV_FILE" ]; then
    echo "❌ .env not found at $ENV_FILE"
    exit 1
fi
PASS=$(grep "^MQTT_PASS=" "$ENV_FILE" | cut -d'=' -f2-)
if [ -z "$PASS" ]; then
    echo "❌ MQTT_PASS not found in .env"
    exit 1
fi

echo "Generating mosquitto passwd for user '$USER'..."
docker run --rm -v "$(pwd)/passwd:/passwd" eclipse-mosquitto \
  mosquitto_passwd -b /passwd "$USER" "$PASS"

chmod 0644 passwd
echo "✅ Done. File: passwd"

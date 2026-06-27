#!/bin/bash
# up.sh — запуск Mosquitto MQTT broker
set -e
cd "$(dirname "$0")"

# Генерируем passwd если его нет
if [ ! -f passwd ]; then
    ./gen-passwd.sh
fi

docker compose up -d
echo "---"
docker compose ps
echo "---"
echo "Mosquitto: mqtt://$(grep ^MQTT_HOST= ../.env | cut -d= -f2):$(grep ^MQTT_PORT= ../.env | cut -d= -f2)"

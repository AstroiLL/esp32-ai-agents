#!/bin/bash
# update.sh — обновление образа Mosquitto и перезапуск
set -e
cd "$(dirname "$0")"
docker compose pull
docker compose up -d
echo "---"
docker compose ps
echo "---"
echo "Mosquitto updated."

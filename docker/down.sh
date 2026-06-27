#!/bin/bash
# down.sh — остановка Mosquitto
set -e
cd "$(dirname "$0")"
docker compose down
echo "Mosquitto stopped."

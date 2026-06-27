"""
secrets.py — загрузка секретов из .env для серверных скриптов.

Единая точка для всех инструментов (tools/*.py).
Секреты НЕ хранятся в самих скриптах.
"""

import os
from pathlib import Path

# Путь к .env
ENV_PATH = Path(__file__).parent.parent / ".env"


def _load_env():
    """Загрузить .env файл в словарь."""
    env = {}
    if not ENV_PATH.exists():
        raise FileNotFoundError(f".env not found at {ENV_PATH}")
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, val = line.split("=", 1)
                env[key.strip()] = val.strip()
    return env


_env = _load_env()

# Публичные константы
WIFI_SSID = _env["WIFI_SSID"]
WIFI_PASS = _env["WIFI_PASS"]
MQTT_HOST = _env["MQTT_HOST"]
MQTT_PORT = int(_env.get("MQTT_PORT", "1883"))
MQTT_USER = _env["MQTT_USER"]
MQTT_PASS = _env["MQTT_PASS"]
WEBREPL_PASS = _env.get("WEBREPL_PASS", "")

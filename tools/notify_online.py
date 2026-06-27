#!/usr/bin/env python3
"""
notify_online.py — контроль появления и пропадания ESP32-плат в сети.

Скрипт рассчитан на запуск из Hermes cron/no_agent: он печатает сообщение
только при изменении состояния устройства:
  - offline/unknown → online: плата появилась;
  - online → offline: плата пропала.
Пустой stdout означает: изменений нет, уведомлять не нужно.

Использование:
  python3 tools/notify_online.py                  # обычная проверка
  python3 tools/notify_online.py --notify-initial # уведомить даже при первом online
  python3 tools/notify_online.py --reset          # сбросить сохранённое состояние
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = TOOLS_DIR.parent
REGISTRY_PATH = PROJECT_DIR / "registry" / "registry.json"
STATE_DIR = PROJECT_DIR / ".state"
STATE_PATH = STATE_DIR / "online_notify_state.json"

sys.path.insert(0, str(TOOLS_DIR))
from esp32_cmd import send_cmd  # noqa: E402


def load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def load_devices(registry_path: Path = REGISTRY_PATH) -> dict:
    reg = load_json(registry_path, {"devices": {}})
    return reg.get("devices", {})


def quiet_send_cmd(name: str, skill: str):
    """send_cmd печатает MQTT-команды в stderr; для cron-уведомлений это шум."""
    with contextlib.redirect_stderr(io.StringIO()):
        return send_cmd(name, skill)


def check_device(name: str, registry_info: dict) -> dict:
    """Проверить плату через heartbeat, затем уточнить IP через wifi_status."""
    info = {
        "name": name,
        "online": False,
        "ip": registry_info.get("ip", "-"),
        "uptime": None,
        "free_mem": None,
        "error": None,
    }

    hb = quiet_send_cmd(name, "heartbeat")
    if not hb or not hb.get("ok"):
        info["error"] = "heartbeat timeout/error"
        return info

    result = hb.get("result", {})
    info["online"] = True
    info["uptime"] = result.get("uptime")
    info["free_mem"] = result.get("free_mem")

    wifi = quiet_send_cmd(name, "wifi_status")
    if wifi and wifi.get("ok"):
        wifi_result = wifi.get("result", {})
        info["ip"] = wifi_result.get("ip") or info["ip"]
        info["rssi"] = wifi_result.get("rssi")

    return info


def format_uptime(seconds) -> str:
    if seconds is None:
        return "-"
    try:
        seconds = int(seconds)
    except Exception:
        return str(seconds)
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, secs = divmod(rem, 60)
    if days:
        return f"{days}d {hours}h {minutes}m"
    if hours:
        return f"{hours}h {minutes}m"
    if minutes:
        return f"{minutes}m {secs}s"
    return f"{secs}s"


def build_online_message(device_info: dict, registry_info: dict) -> str:
    name = device_info["name"]
    board_type = registry_info.get("type", "ESP32")
    ip = device_info.get("ip") or registry_info.get("ip", "-")
    uptime = format_uptime(device_info.get("uptime"))
    free_mem = device_info.get("free_mem")
    mem = f", free_mem: {free_mem // 1024}KB" if isinstance(free_mem, int) else ""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"🟢 Плата появилась в сети: {name}\nТип: {board_type}\nIP: {ip}\nUptime: {uptime}{mem}\nВремя проверки: {now}"


def build_offline_message(device_info: dict, registry_info: dict, previous: dict) -> str:
    name = device_info["name"]
    board_type = registry_info.get("type", "ESP32")
    ip = previous.get("ip") or registry_info.get("ip", "-")
    last_online = previous.get("last_online", "-")
    error = device_info.get("error") or "no response"
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"🔴 Плата пропала из сети: {name}\nТип: {board_type}\nПоследний IP: {ip}\nПоследний online: {last_online}\nПричина проверки: {error}\nВремя проверки: {now}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Notify when ESP32 boards change online/offline state")
    parser.add_argument("--notify-initial", action="store_true", help="notify if device is online on first run")
    parser.add_argument("--reset", action="store_true", help="delete saved online/offline state and exit")
    parser.add_argument("--state", default=str(STATE_PATH), help="state file path")
    parser.add_argument("--registry", default=str(REGISTRY_PATH), help="registry.json path")
    args = parser.parse_args()

    state_path = Path(args.state)
    if args.reset:
        if state_path.exists():
            state_path.unlink()
        return 0

    registry_path = Path(args.registry)
    devices = load_devices(registry_path)
    if not devices:
        return 0

    state = load_json(state_path, {"devices": {}})
    previous_devices = state.setdefault("devices", {})
    messages = []

    for name, registry_info in sorted(devices.items()):
        previous = previous_devices.get(name, {})
        was_online = previous.get("online")

        current = check_device(name, registry_info)
        is_online = current["online"]

        came_online = is_online and (was_online is False or (was_online is None and args.notify_initial))
        went_offline = (not is_online) and (was_online is True)

        if came_online:
            messages.append(build_online_message(current, registry_info))
        elif went_offline:
            messages.append(build_offline_message(current, registry_info, previous))

        now_iso = datetime.now().isoformat(timespec="seconds")
        previous_devices[name] = {
            "online": is_online,
            "ip": current.get("ip") or previous.get("ip") or registry_info.get("ip"),
            "last_checked": now_iso,
            "last_online": now_iso if is_online else previous.get("last_online"),
            "last_offline": now_iso if not is_online else previous.get("last_offline"),
            "last_error": current.get("error"),
        }

    save_json(state_path, state)

    if messages:
        print("\n\n".join(messages))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

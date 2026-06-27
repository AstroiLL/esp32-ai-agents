#!/usr/bin/env python3
"""
monitor.py — дашборд всех ESP32 устройств.

Использование:
  python3 monitor.py              # быстрый статус
  python3 monitor.py --watch      # обновлять каждые 10 сек
"""

import sys
import json
import os
import time
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp32_cmd import send_cmd

REGISTRY_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "registry", "registry.json")


def load_registry():
    with open(REGISTRY_PATH) as f:
        return json.load(f)


def check_device(name):
    """Проверить одно устройство."""
    info = {"name": name, "status": "offline", "ip": "-", "uptime": "-",
            "mem": "-", "skills": 0, "type": "-"}

    # heartbeat
    hb = send_cmd(name, "heartbeat")
    if hb and hb.get("ok"):
        info["status"] = "online"
        info["uptime"] = f"{hb['result']['uptime']}s"
        info["mem"] = f"{hb['result']['free_mem']//1024}KB"

    # wifi_status
    wifi = send_cmd(name, "wifi_status")
    if wifi and wifi.get("ok") and wifi["result"].get("connected"):
        info["ip"] = wifi["result"]["ip"]

    return info


def print_dashboard(devices_info):
    os.system("clear" if os.name == "posix" else "cls")
    print(f"{'='*70}")
    print(f"  ESP32 Edge Agent Monitor  |  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}")
    print(f"  {'Device':<15} {'Status':<8} {'IP':<16} {'Uptime':<10} {'Mem':<8} {'Type'}")
    print(f"  {'-'*15} {'-'*8} {'-'*16} {'-'*10} {'-'*8} {'-'*10}")

    online = 0
    for d in devices_info:
        status_icon = "🟢" if d["status"] == "online" else "🔴"
        print(f"  {d['name']:<15} {status_icon} {d['status']:<5} {d['ip']:<16} "
              f"{d['uptime']:<10} {d['mem']:<8} {d['type']}")
        if d["status"] == "online":
            online += 1

    total = len(devices_info)
    print(f"{'='*70}")
    print(f"  Total: {total}  |  Online: {online}  |  Offline: {total - online}")
    print(f"{'='*70}")


def main():
    do_watch = "--watch" in sys.argv

    while True:
        reg = load_registry()
        devices = reg.get("devices", {})

        # Загрузить типы из registry
        devices_info = []
        for name, data in devices.items():
            info = {"name": name, "status": "offline", "ip": data.get("ip", "-"),
                    "uptime": "-", "mem": "-", "skills": len(data.get("skills", [])),
                    "type": data.get("type", "-")}
            devices_info.append(check_device(name))

        print_dashboard(devices_info)

        if not do_watch:
            break
        time.sleep(10)


if __name__ == "__main__":
    main()

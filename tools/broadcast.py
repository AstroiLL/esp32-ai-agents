#!/usr/bin/env python3
"""
broadcast.py — отправка команды всем устройствам из registry.

Использование:
  python3 broadcast.py ping
  python3 broadcast.py heartbeat
  python3 broadcast.py led_off
"""

import sys
import json
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esp32_cmd import send_cmd

REGISTRY_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "registry", "registry.json")


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <skill> [args_json]")
        sys.exit(1)

    skill = sys.argv[1]
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}

    with open(REGISTRY_PATH) as f:
        reg = json.load(f)

    devices = reg.get("devices", {})
    print(f"📡 Broadcast '{skill}' to {len(devices)} device(s)\n")

    online = 0
    offline = 0
    for name in devices:
        result = send_cmd(name, skill, args)
        if result and result.get("ok"):
            print(f"  ✅ {name:15s} → {json.dumps(result.get('result', {}), ensure_ascii=False)}")
            online += 1
        else:
            err = result.get("error", "timeout") if result else "offline"
            print(f"  ❌ {name:15s} → {err}")
            offline += 1

    print(f"\n📊 Online: {online}, Offline: {offline}, Total: {len(devices)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
deploy_ota.py — загрузка кода на ESP32 по WiFi (MQTT OTA), без USB.

Использование:
  python3 deploy_ota.py <device>              # залить все файлы на устройство
  python3 deploy_ota.py <device> skills/rgb.py  # залить один файл
  python3 deploy_ota.py <device> --reboot     # + перезагрузка
  python3 deploy_ota.py --all --reboot        # все устройства из registry
  python3 deploy_ota.py <device> --list       # список файлов на устройстве
"""

import sys
import os
import json
import time
import uuid
import paho.mqtt.client as mqtt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from secrets import MQTT_HOST, MQTT_PORT, MQTT_USER, MQTT_PASS
from manifest import update_manifest

TIMEOUT = 10

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY_PATH = os.path.join(PROJECT_DIR, "registry", "registry.json")
MP_DIR = os.path.join(PROJECT_DIR, "micropython")
DEVICES_DIR = os.path.join(PROJECT_DIR, "devices")

FILES = [
    "main.py", "config.py", "agent.py", "boot.py",
    "skills/__init__.py", "skills/gpio.py", "skills/system.py",
    "skills/rgb.py", "skills/ota.py", "skills/registry.py",
    "lib/simple.py",
]


def load_registry():
    with open(REGISTRY_PATH) as f:
        return json.load(f)


def get_device_files(device_name):
    """Получить список файлов: общие + уникальные для устройства."""
    files = list(FILES)
    device_dir = os.path.join(DEVICES_DIR, device_name)
    if os.path.isdir(device_dir):
        for root, dirs, filenames in os.walk(device_dir):
            for fn in filenames:
                if fn.endswith(".py"):
                    rel = os.path.relpath(os.path.join(root, fn), device_dir)
                    files.append(("device:" + device_name + "/" + rel, rel))
    return files


def send_cmd(device, skill, args=None):
    req_id = f"ota-{uuid.uuid4().hex[:8]}"
    cmd = json.dumps({"id": req_id, "skill": skill, "args": args or {}})
    topic_cmd = f"esp32/{device}/cmd/incoming"
    topic_result = f"esp32/{device}/status/result"
    response = {"received": False, "data": None}

    def on_connect(client, userdata, flags, rc, *a):
        client.subscribe(topic_result)

    def on_message(client, userdata, msg):
        try:
            data = json.loads(msg.payload)
            if data.get("id") == req_id:
                response["received"] = True
                response["data"] = data
                client.disconnect()
        except json.JSONDecodeError:
            pass

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"deploy-{req_id}")
    client.username_pw_set(MQTT_USER, MQTT_PASS)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(MQTT_HOST, MQTT_PORT, 60)
    client.loop_start()
    time.sleep(0.5)
    client.publish(topic_cmd, cmd, qos=1)
    start = time.time()
    while time.time() - start < TIMEOUT:
        if response["received"]:
            break
        time.sleep(0.1)
    client.loop_stop()
    client.disconnect()
    return response["data"]


def deploy_file(device, rel_path, local_path=None):
    """Залить один файл по OTA."""
    if local_path is None:
        local_path = os.path.join(MP_DIR, rel_path)
    if not os.path.exists(local_path):
        print(f"  ⚠️  {rel_path} — not found locally, skipping")
        return False
    with open(local_path, "r") as f:
        content = f.read()
    print(f"  📤 {rel_path} ({len(content)} bytes)...", end=" ")
    # Путь на устройстве: для lib/simple.py → umqtt/simple.py
    device_path = rel_path
    if rel_path == "lib/simple.py":
        device_path = "umqtt/simple.py"
    result = send_cmd(device, "ota_write", {"path": device_path, "content": content})
    if result and result.get("ok"):
        print(f"✅ {result['result']['size']} bytes")
        return True
    else:
        print(f"❌ {result.get('error', 'timeout') if result else 'timeout'}")
        return False


def deploy_device(device, do_reboot=False, single_file=None):
    """Деплой на одно устройство."""
    print(f"\n🚀 Deploy → {device}")
    changed = False

    if single_file:
        # Проверяем device-specific файл
        device_file = os.path.join(DEVICES_DIR, device, single_file)
        if os.path.exists(device_file):
            changed = deploy_file(device, single_file, device_file) or changed
        else:
            changed = deploy_file(device, single_file) or changed
    else:
        # Общие файлы
        print("  📦 Core files:")
        for f in FILES:
            if isinstance(f, tuple):
                changed = deploy_file(device, f[1], os.path.join(DEVICES_DIR, device, f[1])) or changed
            elif f == "config.py" and os.path.exists(os.path.join(DEVICES_DIR, device, "config.py")):
                changed = deploy_file(device, f, os.path.join(DEVICES_DIR, device, "config.py")) or changed
            else:
                changed = deploy_file(device, f) or changed

        # Уникальные файлы устройства
        device_dir = os.path.join(DEVICES_DIR, device)
        if os.path.isdir(device_dir):
            for root, dirs, filenames in os.walk(device_dir):
                for fn in filenames:
                    if fn.endswith(".py") and fn != "config.py":
                        rel = os.path.relpath(os.path.join(root, fn), device_dir)
                        print(f"  📦 Device-specific: {rel}")
                        changed = deploy_file(device, rel, os.path.join(root, fn)) or changed

    if do_reboot:
        print(f"\n  🔄 Rebooting {device}...")
        result = send_cmd(device, "ota_reboot")
        print("  ✅ Rebooting" if result and result.get("ok") else "  ❌ Reboot failed")
        if result and result.get("ok"):
            print("  ⏳ Waiting 10s before manifest refresh...")
            time.sleep(10)

    print(f"\n  🧾 Refreshing manifest for {device}...")
    try:
        update_manifest(device)
    except Exception as e:
        print(f"  ⚠️ Manifest update failed: {e}")

    return changed


def main():
    print("🚀 ESP32 OTA Deploy")
    print(f"   MQTT: {MQTT_HOST}:{MQTT_PORT}")

    do_reboot = "--reboot" in sys.argv
    do_list = "--list" in sys.argv
    do_all = "--all" in sys.argv

    # Найти аргумент-файл (не флаг)
    single_file = None
    for arg in sys.argv[1:]:
        if not arg.startswith("--") and not arg.startswith("-") and arg != "":
            # Если это не имя устройства (содержит / или .py), то это файл
            if "/" in arg or arg.endswith(".py"):
                single_file = arg
                break

    if do_all:
        reg = load_registry()
        for device in reg.get("devices", {}):
            deploy_device(device, do_reboot, None)
    else:
        # Найти имя устройства (первый аргумент без --)
        device = None
        for arg in sys.argv[1:]:
            if not arg.startswith("--") and not arg.endswith(".py") and "/" not in arg:
                device = arg
                break
        if not device:
            print("Usage: deploy_ota.py <device> [file] [--reboot|--list|--all]")
            sys.exit(1)

        if do_list:
            result = send_cmd(device, "ota_list")
            if result and result.get("ok"):
                files = result["result"]["files"]
                total = 0
                for f in files:
                    print(f"  {f['size']:>6}  {f['path']}")
                    total += f["size"]
                print(f"\n  Total: {total} bytes, {len(files)} files")
                print(f"\n  🧾 Refreshing manifest for {device}...")
                update_manifest(device)
        else:
            deploy_device(device, do_reboot, single_file)

    print("\n✅ Done")


if __name__ == "__main__":
    main()

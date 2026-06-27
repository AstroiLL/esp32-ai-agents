#!/usr/bin/env python3
"""
sync_check.py — сравнение локальных файлов с файлами на ESP32.

Проверяет какие файлы отличаются, отсутствуют или устарели.
Используется перед OTA-деплоем и для аудита.

Использование:
  python3 sync_check.py <device>              # проверить синхронизацию
  python3 sync_check.py <device> --deploy     # задеплоить отличающиеся
  python3 sync_check.py <device> --reboot     # + перезагрузка после деплоя
"""

import sys
import os
import json
import hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from secrets import MQTT_HOST, MQTT_PORT, MQTT_USER, MQTT_PASS
from esp32_cmd import send_cmd
from manifest import OTA_FILES, HARDWARE_ONLY, update_manifest

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MP_DIR = os.path.join(PROJECT_DIR, "micropython")


def local_hash(content):
    """SHA256 хэш (первые 16 символов)."""
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]


def get_remote_files(device):
    """Получить список файлов с ESP32 с хэшами."""
    result = send_cmd(device, "ota_list")
    if not result or not result.get("ok"):
        return None
    files = {}
    for f in result["result"]["files"]:
        path = f["path"].lstrip("/")
        files[path] = {"size": f["size"], "hash": f.get("hash", "unknown")}
    return files


def get_local_files(device):
    """Получить список локальных файлов с хэшами."""
    files = {}
    for local_rel, remote_path in OTA_FILES:
        local_path = os.path.join(PROJECT_DIR, local_rel)
        if remote_path == "config.py":
            device_config = os.path.join(PROJECT_DIR, "devices", device, "config.py")
            if os.path.exists(device_config):
                local_path = device_config
                local_rel = os.path.relpath(device_config, PROJECT_DIR)
        if not os.path.exists(local_path):
            files[remote_path] = {"size": 0, "hash": "missing", "local_path": local_rel}
            continue
        with open(local_path, "rb") as f:
            content_bytes = f.read()
        content_text = content_bytes.decode("utf-8")
        files[remote_path] = {
            "size": len(content_bytes),
            "hash": local_hash(content_text),
            "local_path": local_rel,
        }
    return files


def check_sync(device):
    """Сравнить локальные и удалённые файлы."""
    print(f"🔍 Sync check: {device}")
    print(f"{'='*75}")

    remote = get_remote_files(device)
    if remote is None:
        print(f"❌ Device '{device}' is offline or ota_list failed")
        return None

    local = get_local_files(device)

    synced = []
    different = []
    missing_remote = []
    missing_local = []

    for remote_path, local_info in local.items():
        if remote_path not in remote:
            missing_remote.append(remote_path)
        elif remote[remote_path]["hash"] == local_info["hash"]:
            synced.append(remote_path)
        elif remote[remote_path].get("hash") == "unknown" and remote[remote_path].get("size") == local_info.get("size"):
            synced.append(remote_path)
        else:
            different.append((remote_path, local_info, remote[remote_path]))

    # Файлы на устройстве, которых нет локально
    for remote_path in remote:
        if remote_path not in local:
            missing_local.append(remote_path)

    # Вывод
    print(f"\n{'File':<30} {'Status':<12} {'Local':>8} {'Remote':>8} {'Hash'}")
    print(f"{'-'*30} {'-'*12} {'-'*8} {'-'*8} {'-'*16}")

    for path in sorted(local.keys()):
        linfo = local[path]
        if path in synced:
            print(f"{path:<30} {'✅ synced':<12} {linfo['size']:>8} {linfo['size']:>8} {linfo['hash']}")
        elif path in missing_remote:
            print(f"{path:<30} {'⚠️ missing':<12} {linfo['size']:>8} {'0':>8} -")
        elif path in [d[0] for d in different]:
            rinfo = next(r for p, l, r in different if p == path)
            print(f"{path:<30} {'🔄 differs':<12} {linfo['size']:>8} {rinfo['size']:>8} {linfo['hash']}→{rinfo['hash']}")

    for path in sorted(missing_local):
        print(f"{path:<30} {'📦 extra':<12} {'-':>8} {remote[path]['size']:>8} {remote[path].get('hash', '?')}")

    # Hardware-only
    print(f"\n{'='*75}")
    print(f"🔧 Hardware-only (требуют USB):")
    for hw in HARDWARE_ONLY:
        print(f"  • {hw['name']}: {hw['current']}")
        print(f"    {hw['note']}")

    # Итог
    total = len(local)
    print(f"\n📊 Summary: {len(synced)} synced, {len(different)} differ, "
          f"{len(missing_remote)} missing on device, {len(missing_local)} extra on device")

    # Актуализировать серверный manifest в папке платы.
    try:
        update_manifest(device)
    except Exception as e:
        print(f"\n⚠️ Manifest update failed: {e}")

    return {
        "synced": synced,
        "different": different,
        "missing_remote": missing_remote,
        "missing_local": missing_local,
        "hardware_only": HARDWARE_ONLY,
    }


def deploy_diff(device, do_reboot=False):
    """Деплой только отличающихся файлов."""
    result = check_sync(device)
    if not result:
        return

    to_deploy = result["missing_remote"] + [d[0] for d in result["different"]]
    if not to_deploy:
        print("\n✅ All files synced. Nothing to deploy.")
        return

    print(f"\n🚀 Deploying {len(to_deploy)} file(s) via OTA...")

    for remote_path in to_deploy:
        # Найти локальный путь
        local_rel = None
        for lr, rp in OTA_FILES:
            if rp == remote_path:
                local_rel = lr
                break
        if not local_rel:
            continue

        local_path = os.path.join(PROJECT_DIR, local_rel)
        with open(local_path, "r") as f:
            content = f.read()

        print(f"  📤 {remote_path} ({len(content)} bytes)...", end=" ")
        r = send_cmd(device, "ota_write", {"path": remote_path, "content": content})
        if r and r.get("ok"):
            print(f"✅ {r['result']['size']} bytes, hash={r['result'].get('hash', '?')}")
        else:
            print(f"❌ {r.get('error', 'timeout') if r else 'timeout'}")

    if do_reboot:
        print(f"\n🔄 Rebooting {device}...")
        r = send_cmd(device, "ota_reboot")
        print("✅ Rebooting" if r and r.get("ok") else "❌ Reboot failed")
        print("Wait ~8s for device to come back online.")


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <device> [--deploy] [--reboot]")
        sys.exit(1)

    device = sys.argv[1]
    do_deploy = "--deploy" in sys.argv
    do_reboot = "--reboot" in sys.argv

    if do_deploy:
        deploy_diff(device, do_reboot)
    else:
        check_sync(device)


if __name__ == "__main__":
    main()

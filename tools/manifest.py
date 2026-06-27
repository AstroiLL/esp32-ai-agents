#!/usr/bin/env python3
"""
manifest.py — серверный manifest файлов, реально загруженных на ESP32.

Создаёт/обновляет devices/<device>/manifest.json по данным с платы:
- ota_list: remote files, size, hash;
- device_info: firmware, machine, MAC, IP, skills;
- локальные OTA-файлы: source path, size, sha256-prefix;
- статус синхронизации local vs remote.

Секреты не записываются: содержимое config.py не сохраняется, только size/hash.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = TOOLS_DIR.parent
DEVICES_DIR = PROJECT_DIR / "devices"
REGISTRY_PATH = PROJECT_DIR / "registry" / "registry.json"

sys.path.insert(0, str(TOOLS_DIR))
from esp32_cmd import send_cmd  # noqa: E402

# Локальный путь -> путь на устройстве. Это максимум, который текущий MicroPython
# OTA-runtime умеет безопасно контролировать и обновлять через MQTT.
OTA_FILES: list[tuple[str, str]] = [
    ("micropython/main.py", "main.py"),
    ("micropython/config.py", "config.py"),
    ("micropython/agent.py", "agent.py"),
    ("micropython/boot.py", "boot.py"),
    ("micropython/skills/__init__.py", "skills/__init__.py"),
    ("micropython/skills/gpio.py", "skills/gpio.py"),
    ("micropython/skills/system.py", "skills/system.py"),
    ("micropython/skills/rgb.py", "skills/rgb.py"),
    ("micropython/skills/ota.py", "skills/ota.py"),
    ("micropython/skills/registry.py", "skills/registry.py"),
    ("micropython/lib/simple.py", "umqtt/simple.py"),
]

HARDWARE_ONLY: list[dict[str, str]] = [
    {
        "name": "MicroPython firmware",
        "current": "v1.28.0 (2026-04-06)",
        "url": "https://micropython.org/resources/firmware/ESP32_GENERIC_S3-20260406-v1.28.0.bin",
        "note": "Требует USB + BOOT+RST. Текущий MQTT OTA обновляет файлы MicroPython, но не firmware/bootloader/partition table.",
        "update_cmd": "bash tools/flash.sh --firmware && bash tools/flash.sh --code",
    },
    {
        "name": "Bootloader / partition table / flash layout",
        "current": "hardware-flash only",
        "url": "https://docs.espressif.com/projects/esptool/en/latest/esp32s3/",
        "note": "Не обновлять через текущий MicroPython OTA. Нужен USB/UART recovery path.",
        "update_cmd": "USB/COM flash with esptool/mpremote workflow",
    },
]


def sha16(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()[:16]


def load_registry() -> dict[str, Any]:
    if not REGISTRY_PATH.exists():
        return {"devices": {}}
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def device_dir(device: str) -> Path:
    path = DEVICES_DIR / device
    path.mkdir(parents=True, exist_ok=True)
    return path


def manifest_path(device: str) -> Path:
    return device_dir(device) / "manifest.json"


def normalize_remote_path(path: str | None) -> str | None:
    if not path:
        return path
    return path.lstrip("/")


def local_file_info(local_rel: str, remote_path: str, device: str | None = None) -> dict[str, Any]:
    source_rel = local_rel
    # config.py у каждой платы свой; общий micropython/config.py — только fallback.
    if device and remote_path == "config.py":
        device_config = DEVICES_DIR / device / "config.py"
        if device_config.exists():
            source_rel = str(device_config.relative_to(PROJECT_DIR))

    path = PROJECT_DIR / source_rel
    info: dict[str, Any] = {
        "remote_path": remote_path,
        "source": source_rel,
        "exists": path.exists(),
        "size": None,
        "hash": None,
    }
    if path.exists():
        data = path.read_bytes()
        info.update({"size": len(data), "hash": sha16(data)})
    return info


def get_local_files(device: str | None = None) -> dict[str, dict[str, Any]]:
    files = {}
    for local_rel, remote_path in OTA_FILES:
        files[remote_path] = local_file_info(local_rel, remote_path, device=device)
    return files


def get_remote_files(device: str) -> tuple[dict[str, dict[str, Any]] | None, str | None]:
    result = send_cmd(device, "ota_list")
    if not result or not result.get("ok"):
        return None, result.get("error") if isinstance(result, dict) else "ota_list timeout/error"

    files = {}
    for item in result.get("result", {}).get("files", []):
        path = normalize_remote_path(item.get("path"))
        if not path:
            continue
        files[path] = {
            "remote_path": path,
            "size": item.get("size"),
            "hash": item.get("hash", "unknown"),
        }
    return files, None


def get_device_info(device: str) -> dict[str, Any] | None:
    result = send_cmd(device, "device_info")
    if result and result.get("device"):
        return {k: v for k, v in result.items() if k != "id"}
    return None


def compare_files(local: dict[str, dict[str, Any]], remote: dict[str, dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], dict[str, int]]:
    manifest_files: dict[str, dict[str, Any]] = {}
    counts = {"synced": 0, "synced_size_only": 0, "different": 0, "missing_remote": 0, "extra_remote": 0, "missing_local": 0}

    for remote_path, local_info in sorted(local.items()):
        remote_info = remote.get(remote_path)
        if not local_info.get("exists"):
            status = "missing_local"
        elif remote_info is None:
            status = "missing_remote"
        elif remote_info.get("hash") == local_info.get("hash"):
            status = "synced"
        elif remote_info.get("hash") == "unknown" and remote_info.get("size") == local_info.get("size"):
            status = "synced_size_only"
        else:
            status = "different"
        counts[status] += 1
        manifest_files[remote_path] = {
            "status": status,
            "source": local_info.get("source"),
            "local": {
                "exists": local_info.get("exists"),
                "size": local_info.get("size"),
                "hash": local_info.get("hash"),
            },
            "remote": remote_info,
            "ota_update": status in {"different", "missing_remote"},
        }

    for remote_path, remote_info in sorted(remote.items()):
        if remote_path in manifest_files:
            continue
        counts["extra_remote"] += 1
        manifest_files[remote_path] = {
            "status": "extra_remote",
            "source": None,
            "local": None,
            "remote": remote_info,
            "ota_update": False,
        }

    return manifest_files, counts


def build_manifest(device: str) -> dict[str, Any]:
    registry = load_registry()
    registry_device = registry.get("devices", {}).get(device, {})
    local = get_local_files(device)
    remote, error = get_remote_files(device)
    device_info = get_device_info(device) if remote is not None else None

    if remote is None:
        files = {
            path: {
                "status": "unknown_device_offline",
                "source": info.get("source"),
                "local": {
                    "exists": info.get("exists"),
                    "size": info.get("size"),
                    "hash": info.get("hash"),
                },
                "remote": None,
                "ota_update": False,
            }
            for path, info in sorted(local.items())
        }
        counts = {"synced": 0, "different": 0, "missing_remote": 0, "extra_remote": 0, "missing_local": 0}
        status = "offline_or_ota_failed"
    else:
        files, counts = compare_files(local, remote)
        status = "ok"

    now = datetime.now().isoformat(timespec="seconds")
    return {
        "schema_version": 1,
        "device": device,
        "generated_at": now,
        "status": status,
        "error": error,
        "registry": {
            "type": registry_device.get("type"),
            "firmware": registry_device.get("firmware"),
            "firmware_version": registry_device.get("firmware_version"),
            "mac": registry_device.get("mac"),
            "ip": registry_device.get("ip"),
            "ota_enabled": registry_device.get("ota_enabled"),
            "device_dir": registry_device.get("device_dir"),
        },
        "live_device_info": device_info,
        "summary": counts,
        "files": files,
        "hardware_only_updates": HARDWARE_ONLY,
        "notes": [
            "Manifest stores hashes/sizes only; config.py content and secrets are not stored here.",
            "Files with status different/missing_remote can usually be updated via MQTT OTA.",
            "synced_size_only means remote hash is unavailable, but local and remote sizes match.",
            "hardware_only_updates require USB/COM hardware flashing.",
        ],
    }


def save_manifest(device: str, manifest: dict[str, Any]) -> Path:
    path = manifest_path(device)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)
    return path


def update_manifest(device: str, quiet: bool = False) -> dict[str, Any]:
    manifest = build_manifest(device)
    path = save_manifest(device, manifest)
    if not quiet:
        summary = manifest.get("summary", {})
        print(f"🧾 Manifest updated: {path}")
        print(
            "   "
            f"status={manifest.get('status')} "
            f"synced={summary.get('synced', 0)} "
            f"size_only={summary.get('synced_size_only', 0)} "
            f"different={summary.get('different', 0)} "
            f"missing_remote={summary.get('missing_remote', 0)} "
            f"extra_remote={summary.get('extra_remote', 0)}"
        )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Update ESP32 device manifest")
    parser.add_argument("device", help="Device name, e.g. esp-s3-01")
    parser.add_argument("--quiet", action="store_true", help="Only update file, no summary output")
    args = parser.parse_args()
    update_manifest(args.device, quiet=args.quiet)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

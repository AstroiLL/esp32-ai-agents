"""
skills/ota.py — OTA обновление файлов по MQTT

Позволяет загружать и обновлять .py файлы на ESP32 без USB.
Код передаётся прямо в MQTT-сообщении.
"""

import os
import json
import hashlib
import ubinascii

# Максимальный размер файла для OTA (16 KB)
MAX_OTA_SIZE = 16384

# Файлы, которые нельзя обновлять через OTA (только USB)
HARDWARE_ONLY = []


def _hash_content(content):
    """SHA256 хэш содержимого, совместимо с MicroPython."""
    if isinstance(content, str):
        content = content.encode("utf-8")
    digest = hashlib.sha256(content).digest()
    return ubinascii.hexlify(digest).decode("ascii")[:16]


def ota_write(args):
    """
    Записать/обновить файл на ESP32 по MQTT.

    Args:
        path: путь к файлу (e.g. "skills/rgb.py", "config.py")
        content: содержимое файла (строка)
    """
    path = args.get("path")
    content = args.get("content")

    if not path or content is None:
        return {"ok": False, "error": "Missing 'path' or 'content'"}

    if len(content) > MAX_OTA_SIZE:
        return {"ok": False, "error": f"File too large: {len(content)} bytes (max {MAX_OTA_SIZE})"}

    # Безопасность: только .py файлы
    if not path.endswith(".py"):
        return {"ok": False, "error": "Only .py files allowed"}

    # Создаём поддиректории если нужно
    parts = path.split("/")
    if len(parts) > 1:
        d = parts[0]
        try:
            os.mkdir(d) if d not in os.listdir() else None
        except:
            pass  # уже существует

    try:
        with open(path, "w") as f:
            f.write(content)
        size = os.stat(path)[6]
        file_hash = _hash_content(content)
        return {"ok": True, "result": {"path": path, "size": size, "hash": file_hash}}
    except Exception as e:
        return {"ok": False, "error": f"Write error: {e}"}


def ota_read(args):
    """
    Прочитать файл с ESP32.

    Args:
        path: путь к файлу
    """
    path = args.get("path")

    if not path:
        return {"ok": False, "error": "Missing 'path'"}

    try:
        with open(path, "r") as f:
            content = f.read()
        return {"ok": True, "result": {"path": path, "size": len(content),
                                         "hash": _hash_content(content), "content": content}}
    except Exception as e:
        return {"ok": False, "error": f"Read error: {e}"}


def ota_list(args):
    """Список всех файлов на ESP32 с хэшами."""
    result = []

    def ls(path=""):
        list_path = path or "/"
        for f in os.listdir(list_path):
            full = f if not path else path + "/" + f
            stat_path = "/" + full if not full.startswith("/") else full
            try:
                st = os.stat(stat_path)
                is_dir = st[0] & 0x4000
                if is_dir:
                    ls(full)
                else:
                    # Вычисляем хэш. Для open() используем относительный путь:
                    # MicroPython на ESP32 не всегда корректно открывает "/file.py".
                    try:
                        with open(full, "r") as fh:
                            content = fh.read()
                        h = _hash_content(content)
                    except:
                        h = "unknown"
                    result.append({"path": full, "size": st[6], "hash": h})
            except:
                pass

    ls()
    return {"ok": True, "result": {"files": result}}


def ota_reboot(args):
    """Перезагрузка ESP32 для применения обновлений."""
    import machine
    import uasyncio

    async def _reboot():
        await uasyncio.sleep_ms(500)
        machine.reset()

    uasyncio.get_event_loop().create_task(_reboot())
    return {"ok": True, "result": {"rebooting": True}}

"""
skills/registry.py — саморегистрация устройства при запуске

При подключении к MQTT отправляет свои данные на топик register.
Hermes (сервер) слушает и обновляет registry.json.
"""

import json
import time
import network
import config


def get_device_info(args=None):
    """Собрать информацию об устройстве для регистрации."""
    wlan = network.WLAN(network.STA_IF)
    ip = wlan.ifconfig()[0] if wlan.isconnected() else "0.0.0.0"

    # MAC адрес
    mac = ":".join("%02x" % b for b in wlan.config("mac"))

    import os
    try:
        uname = os.uname()
        firmware = uname.version
        machine = uname.machine
    except:
        firmware = "unknown"
        machine = "unknown"

    # Динамически получаем список скиллов (избегаем циклического импорта)
    try:
        from skills import SKILLS
        skill_list = sorted(list(SKILLS.keys()))
    except:
        skill_list = []

    return {
        "device": config.DEVICE_NAME,
        "type": _detect_type(machine),
        "firmware": "micropython",
        "firmware_version": firmware,
        "machine": machine,
        "mac": mac,
        "ip": ip,
        "skills": skill_list,
        "pins": {
            "allowed_output": config.ALLOWED_OUTPUT_PINS,
            "allowed_input": config.ALLOWED_INPUT_PINS,
            "allowed_adc": config.ALLOWED_ADC_PINS,
        },
        "timestamp": time.time(),
    }


def _detect_type(machine):
    """Определить тип платы по строке machine."""
    m = machine.lower()
    if "esp32s3" in m:
        return "esp32-s3"
    elif "esp32" in m:
        return "esp32"
    elif "esp8266" in m:
        return "esp8266"
    elif "rp2040" in m:
        return "rp2040"
    return "unknown"


def register():
    """Вернуть данные регистрации для отправки по MQTT."""
    return get_device_info()

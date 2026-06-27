"""
skills/system.py — системные скиллы
"""

import machine
import time
import network
import config
import gc


def ping(args):
    """Проверка живости."""
    return {"ok": True, "result": {"pong": True}}


def heartbeat(args):
    """Состояние устройства."""
    return {
        "ok": True,
        "result": {
            "uptime": time.ticks_ms() // 1000,
            "free_mem": gc.mem_free(),
            "device": config.DEVICE_NAME,
        }
    }


def wifi_status(args):
    """Статус WiFi."""
    wlan = network.WLAN(network.STA_IF)
    if wlan.isconnected():
        ip, mask, gw, dns = wlan.ifconfig()
        return {
            "ok": True,
            "result": {
                "connected": True,
                "ip": ip,
                "mask": mask,
                "gateway": gw,
                "dns": dns,
            }
        }
    return {"ok": True, "result": {"connected": False}}


def list_skills(args):
    """Список доступных скиллов."""
    return {
        "ok": True,
        "result": {
            "skills": [
                "ping", "pin_set", "pin_get", "adc_read",
                "wifi_status", "heartbeat", "list_skills", "reboot",
                "set_led_color", "get_led_color", "led_off",
                "rainbow", "stop_rainbow",
                "ota_write", "ota_read", "ota_list", "ota_reboot"
            ]
        }
    }


def reboot(args):
    """Перезагрузка. Dangerous skill."""
    # Даём время отправить ответ
    import uasyncio
    async def _reboot():
        await uasyncio.sleep_ms(500)
        machine.reset()
    uasyncio.get_event_loop().create_task(_reboot())
    return {"ok": True, "result": {"rebooting": True}}

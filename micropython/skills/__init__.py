"""
skills/__init__.py — реестр скиллов

Каждый skill — это функция(args) → dict с ok/result или error.
Новые скиллы добавлять сюда.
"""

from skills import gpio, system, rgb, ota, registry

# Реестр: имя_скилла → функция
SKILLS = {
    "pin_set":        gpio.pin_set,
    "pin_get":        gpio.pin_get,
    "adc_read":       gpio.adc_read,
    "ping":           system.ping,
    "heartbeat":      system.heartbeat,
    "wifi_status":    system.wifi_status,
    "list_skills":    system.list_skills,
    "reboot":         system.reboot,
    "set_led_color":  rgb.set_led_color,
    "get_led_color":  rgb.get_led_color,
    "led_off":        rgb.led_off,
    "rainbow":        rgb.rainbow,
    "stop_rainbow":   rgb.stop_rainbow,
    "ota_write":      ota.ota_write,
    "ota_read":       ota.ota_read,
    "ota_list":       ota.ota_list,
    "ota_reboot":     ota.ota_reboot,
    "device_info":    registry.get_device_info,
}

# Скиллы, требующие подтверждения (dangerous)
DANGEROUS = {"reboot", "ota_write", "ota_reboot"}

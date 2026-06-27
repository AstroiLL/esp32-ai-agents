# Known issues — esp-cam-02

## Выявлено при первом запуске

- 2026-06-26: На стандартной MicroPython `ESP32_GENERIC_S3` `v1.28.0 on 2026-04-06` плата запускается, но boot log сообщает:
  `quad_psram: PSRAM chip is not connected, or wrong PSRAM line mode` / `PSRAM enabled but initialization failed`.
  `esptool` при этом видит `Embedded PSRAM 8MB (AP_3v3)`. Для camera-сценариев нужно отдельно проверить подходящий firmware/PSRAM mode.
- 2026-06-26: Камера физически отвечает по SCCB/I2C: `GPIO15` XCLK, `GPIO5` SIOC/SCL, `GPIO4` SIOD/SDA, address `0x3c`, PID `0x3660` → **OV3660**.
- 2026-06-26: Для SCCB-probe в MicroPython нужны internal pull-ups на `GPIO4/5`; без `Pin.PULL_UP` scan может возвращать пустой список.
- 2026-06-26: GPIO whitelist оставлен пустым для generic GPIO-команд: camera pins задокументированы как специальные и не должны управляться через `pin_set`.

## Общие напоминания

- Текущий MQTT OTA обновляет файлы MicroPython, но не firmware.
- Если сломать `skills/ota.py`, дальнейший OTA может стать невозможен до USB recovery.
- Если сломать `config.py`, плата может не подключиться к WiFi/MQTT.

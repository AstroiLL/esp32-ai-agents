# Firmware — esp-s3-01

## Текущая рабочая прошивка

- **Runtime:** MicroPython
- **Version:** v1.26.1
- **Build date:** 2025-09-11
- **Target:** `ESP32_GENERIC_S3`
- **Firmware URL:** https://micropython.org/download/ESP32_GENERIC_S3/

Live-проверка:

```bash
.venv/bin/python tools/esp32_cmd.py esp-s3-01 device_info
```

## Hardware-only update

Firmware `.bin`, bootloader, partition table и flash layout **не обновляются текущим MQTT OTA**.
Для них нужен USB/COM hardware update.

## Что не использовать для этой платы

- `ESP32_GENERIC_S3-SPIRAM_OCT` — ранее ломал USB/REPL на этой плате.
- MicroPython v1.19.1 — старая сборка, были проблемы с `umqtt`/совместимостью.

## Recovery / flash

См. `recovery.md`.

## Ссылки

- MicroPython ESP32-S3 firmware: https://micropython.org/download/ESP32_GENERIC_S3/
- MicroPython ESP32 docs: https://docs.micropython.org/en/latest/esp32/quickref.html
- esptool ESP32-S3 docs: https://docs.espressif.com/projects/esptool/en/latest/esp32s3/

# esp-s3-01 documentation

Краткая папка сопровождения конкретной платы `esp-s3-01`.

## Плата

- **Device name:** `esp-s3-01`
- **Board:** ESP32-S3 DevKitC-1 N16R8
- **Chip:** ESP32-S3
- **Flash:** 16 MB
- **PSRAM:** 8 MB Octal PSRAM
- **Firmware:** MicroPython v1.26.1, target `ESP32_GENERIC_S3`
- **Runtime:** MicroPython ESP32 Edge Agent
- **Transport:** MQTT через Mosquitto
- **Built-in RGB LED:** WS2812 / NeoPixel on GPIO 48

## Основные файлы

- `../config.py` — device-specific конфиг, содержит секреты, не коммитить.
- `../manifest.json` — серверный снимок файлов на плате: size/hash/status.
- `../notes.md` — краткая карточка платы.

## Рабочие команды

```bash
# Проверить, что плата жива
.venv/bin/python tools/esp32_cmd.py esp-s3-01 heartbeat

# Информация с платы
.venv/bin/python tools/esp32_cmd.py esp-s3-01 device_info

# Сравнить файлы и обновить manifest
.venv/bin/python tools/sync_check.py esp-s3-01

# Обновить manifest по запросу
.venv/bin/python tools/manifest.py esp-s3-01

# OTA-деплой всех файлов
.venv/bin/python tools/deploy_ota.py esp-s3-01 --reboot
```

## Документы в этой папке

- `hardware.md` — железо, питание, USB, особенности платы.
- `pinout.md` — разрешённые GPIO и специальные пины.
- `libraries.md` — ссылки на библиотеки и документацию.
- `firmware.md` — прошивка MicroPython, версии и ограничения.
- `ota.md` — что можно обновлять OTA, что требует USB.
- `recovery.md` — восстановление платы через USB/COM.
- `known-issues.md` — известные грабли именно этой платы.

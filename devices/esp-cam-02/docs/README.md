# esp-cam-02 documentation

Папка сопровождения конкретной платы `esp-cam-02`.

## Плата

- **Device name:** `esp-cam-02`
- **Board type:** `esp32-s3-cam-goouuu-v13`
- **Chip:** ESP32-S3
- **Firmware:** MicroPython, pending until first registration
- **Runtime:** MicroPython ESP32 Edge Agent
- **Transport:** MQTT
- **Created:** 2026-06-26

## Основные файлы

- `../config.py` — device-specific конфиг, содержит секреты, не коммитить.
- `../manifest.json` — серверный снимок файлов на плате: size/hash/status.
- `../notes.md` — краткая карточка платы.

## Рабочие команды

```bash
.venv/bin/python tools/esp32_cmd.py esp-cam-02 heartbeat
.venv/bin/python tools/esp32_cmd.py esp-cam-02 device_info
.venv/bin/python tools/sync_check.py esp-cam-02
.venv/bin/python tools/manifest.py esp-cam-02
.venv/bin/python tools/deploy_ota.py esp-cam-02 --reboot
```

## Документы

- `hardware.md` — железо, питание, USB, особенности платы.
- `pinout.md` — разрешённые GPIO и специальные пины.
- `libraries.md` — ссылки на библиотеки и документацию.
- `firmware.md` — прошивка MicroPython, версии и ограничения.
- `ota.md` — что можно обновлять OTA, что требует USB.
- `recovery.md` — восстановление платы через USB/COM.
- `known-issues.md` — грабли и нюансы этой платы.
- `camera-firmware-options.md` — варианты прошивки для OV3660, MicroPython camera API, ESP-IDF/Arduino и PSRAM findings.

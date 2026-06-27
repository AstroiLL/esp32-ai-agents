# esp-s3-01

**Плата:** ESP32-S3 DevKitC-1 N16R8 (16MB Flash, 8MB Octal PSRAM)
**Чип:** ESP32-S3, MAC: e0:72:a1:d7:2b:a0
**Firmware:** MicroPython v1.26.1
**WiFi:** Python (10.10.10.249)

## Распиновка

| Пин | Назначение |
|-----|-----------|
| 1-10 | GPIO + ADC1 |
| 11-14 | GPIO |
| 21 | GPIO |
| 38-42 | GPIO |
| 48 | WS2812 RGB LED (встроенный) |

## Подключённые датчики

(пока нет)

## Уведомления

- Сервер контролирует появление и пропадание плат через `tools/notify_online.py`.
- Hermes cron запускает wrapper `~/.hermes/scripts/esp32_notify_online.sh` раз в минуту.
- Уведомления отправляются только при изменении состояния: `offline/unknown → online` и `online → offline`.
- Runtime-state хранится в `.state/online_notify_state.json` и не коммитится.
- Проверка выполняется по всем платам из `registry/registry.json` через MQTT-скилл `heartbeat`, IP уточняется через `wifi_status`.

## Документация платы

Подробная документация по конкретной плате лежит в `devices/esp-s3-01/docs/`:

- `README.md` — обзор и быстрые команды.
- `hardware.md` — железо, питание, USB/BOOT/RST.
- `pinout.md` — разрешённые GPIO и специальные пины.
- `libraries.md` — ссылки на библиотеки и документацию.
- `firmware.md` — версия MicroPython и firmware-ограничения.
- `ota.md` — OTA policy.
- `recovery.md` — восстановление через USB/COM.
- `known-issues.md` — известные проблемы именно этой платы.

## Контроль файлов / manifest

- Актуальный серверный манифест платы: `devices/esp-s3-01/manifest.json`.
- Обновить вручную: `python3 tools/manifest.py esp-s3-01`.
- Проверить синхронизацию и обновить manifest: `python3 tools/sync_check.py esp-s3-01`.
- После `tools/deploy_ota.py` manifest обновляется автоматически.
- Manifest хранит размеры и SHA256-prefix hash файлов, но не хранит содержимое `config.py` и секреты.

## История

- 2026-06-24: Прошивка, первый запуск как edge-01
- 2026-06-25: Переименован в esp-s3-01, Phase 2
- 2026-06-26: Добавлено уведомление в Hermes/Telegram при появлении платы в сети

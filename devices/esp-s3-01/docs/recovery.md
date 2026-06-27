# Recovery — esp-s3-01

## Когда нужен recovery

- Плата не отвечает на `heartbeat`.
- Не появляется MQTT online/registration.
- Сломан `main.py`, `agent.py`, `config.py` или `skills/ota.py`.
- Требуется обновить MicroPython firmware.
- Нужно восстановиться после неудачного OTA.

## Быстрая диагностика

```bash
# Проверка доступности
.venv/bin/python tools/esp32_cmd.py esp-s3-01 heartbeat

# Проверка мониторинга всех плат
.venv/bin/python tools/monitor.py

# Проверка manifest/sync
.venv/bin/python tools/sync_check.py esp-s3-01
```

## USB/COM recovery path

1. Подключить плату по USB/COM.
2. Перевести в download mode:
   - зажать `BOOT`;
   - нажать/отпустить `RST`;
   - отпустить `BOOT`.
3. Прошить firmware, если нужно:

```bash
ESP32_PORT=/dev/ttyACM0 bash tools/flash.sh --firmware
```

4. Залить код/config:

```bash
ESP32_PORT=/dev/ttyACM0 bash tools/flash.sh --code
```

5. Проверить, что плата зарегистрировалась в MQTT:

```bash
.venv/bin/python tools/esp32_cmd.py esp-s3-01 device_info
.venv/bin/python tools/sync_check.py esp-s3-01
```

## Важно

- Секреты берутся из `.env` и device-specific `devices/esp-s3-01/config.py`.
- Не передавать пароли через CLI.
- После восстановления обновить `manifest.json`.

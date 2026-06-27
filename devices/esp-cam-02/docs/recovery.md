# Recovery — esp-cam-02

## Когда нужен recovery

- Плата не отвечает на `heartbeat`.
- Не появляется MQTT online/registration.
- Сломан `main.py`, `agent.py`, `config.py` или `skills/ota.py`.
- Требуется обновить MicroPython firmware.

## Быстрая диагностика

```bash
.venv/bin/python tools/esp32_cmd.py esp-cam-02 heartbeat
.venv/bin/python tools/esp32_cmd.py esp-cam-02 device_info
.venv/bin/python tools/sync_check.py esp-cam-02
```

## USB/COM recovery path

1. Подключить плату по USB/COM.
2. Перевести в download mode: `BOOT` + `RST`.
3. Прошить firmware, если нужно:

```bash
ESP32_PORT=/dev/ttyACM0 bash tools/flash.sh --firmware
```

4. Залить код/config:

```bash
ESP32_PORT=/dev/ttyACM0 bash tools/flash.sh --code
```

5. Проверить MQTT/manifest.

## Важно

- Секреты берутся из `.env` и `devices/esp-cam-02/config.py`.
- Не передавать пароли через CLI.
- После восстановления обновить `manifest.json`.

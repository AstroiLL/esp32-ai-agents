# OTA policy — esp-cam-02

Текущий OTA — MQTT file OTA для MicroPython-файлов. Это не firmware OTA.

## OTA-safe / обычные файлы

Обычно контролируются:

```text
main.py
config.py
agent.py
boot.py
skills/*.py
umqtt/simple.py
```

## OTA-risk

Можно обновлять OTA, но ошибка может потребовать USB recovery:

- `boot.py`
- `main.py`
- `agent.py`
- `config.py`
- `skills/ota.py`

## Hardware-only

Не обновлять текущим MQTT OTA:

- MicroPython firmware `.bin`.
- bootloader.
- partition table.
- flash layout.

## Команды

```bash
.venv/bin/python tools/sync_check.py esp-cam-02
.venv/bin/python tools/manifest.py esp-cam-02
.venv/bin/python tools/deploy_ota.py esp-cam-02 --reboot
```

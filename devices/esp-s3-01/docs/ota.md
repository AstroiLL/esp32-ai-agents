# OTA policy — esp-s3-01

Текущий OTA — MQTT file OTA для MicroPython-файлов. Это не firmware OTA.

## OTA-safe / обычные файлы

Эти файлы контролируются `tools/manifest.py` и `tools/sync_check.py`:

```text
main.py
config.py
agent.py
boot.py
skills/__init__.py
skills/gpio.py
skills/system.py
skills/rgb.py
skills/ota.py
skills/registry.py
umqtt/simple.py
```

## OTA-risk

Эти файлы можно обновлять OTA, но ошибка может потребовать USB recovery:

- `boot.py` — ошибка может сломать ранний старт/WebREPL.
- `main.py` — ошибка может остановить автозапуск агента.
- `agent.py` — ошибка может сломать MQTT loop.
- `config.py` — ошибка WiFi/MQTT-секретов или имени платы отключит агент.
- `skills/ota.py` — ошибка может сломать дальнейший OTA.

Перед изменением risk-файлов желательно держать USB recovery под рукой.

## Hardware-only

Не обновлять текущим MQTT OTA:

- MicroPython firmware `.bin`.
- bootloader.
- partition table.
- flash layout.

## Команды

```bash
# Проверить sync и обновить manifest
.venv/bin/python tools/sync_check.py esp-s3-01

# Обновить manifest без деплоя
.venv/bin/python tools/manifest.py esp-s3-01

# Залить один файл
.venv/bin/python tools/deploy_ota.py esp-s3-01 skills/rgb.py --reboot

# Залить все контролируемые файлы
.venv/bin/python tools/deploy_ota.py esp-s3-01 --reboot
```

## Manifest

Manifest лежит здесь:

```text
devices/esp-s3-01/manifest.json
```

Он хранит только size/hash/status. Содержимое `config.py` и секреты туда не пишутся.

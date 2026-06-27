#!/usr/bin/env python3
"""
provision.py — настройка нового ESP32 устройства.

Создаёт:
- devices/{name}/config.py с уникальным конфигом
- devices/{name}/notes.md
- Обновляет registry.json

Использование:
  python3 provision.py --name esp-s3-02 --type esp32-s3-devkitc1
  # WiFi/MQTT пароли берутся из .env, не передаются в параметрах

  # После прошивки USB (flash.sh), устройство само зарегистрируется по MQTT.
"""

import sys
import os
import json
import argparse
from datetime import datetime

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY_PATH = os.path.join(PROJECT_DIR, "registry", "registry.json")
DEVICES_DIR = os.path.join(PROJECT_DIR, "devices")
TEMPLATES_DIR = os.path.join(PROJECT_DIR, "registry", "templates")

sys.path.insert(0, os.path.join(PROJECT_DIR, "tools"))
from secrets import WIFI_SSID, WIFI_PASS, MQTT_HOST, MQTT_PORT, MQTT_USER, MQTT_PASS, WEBREPL_PASS

# Шаблоны пинов по типам плат
BOARD_TEMPLATES = {
    "esp32-s3-devkitc1": {
        "chip": "ESP32-S3",
        "allowed_output": [1,2,3,4,5,6,7,8,9,10,11,12,13,14,21,38,39,40,41,42,48],
        "allowed_input": [1,2,3,4,5,6,7,8,9,10,11,12,13,14,21,38,39,40,41,42],
        "allowed_adc": [1,2,3,4,5,6,7,8,9,10],
        "special": {"48": "WS2812 RGB LED"},
    },
    "esp32-s3-cam-goouuu-v13": {
        "chip": "ESP32-S3",
        # GOOUUU ESP32-S3-CAM v1.3: camera/PSRAM/flash pins must be treated as
        # reserved until the exact board schematic is captured in docs. Keep the
        # GPIO whitelist conservative for first provisioning.
        "allowed_output": [],
        "allowed_input": [],
        "allowed_adc": [],
        "special": {"camera": "ESP32-S3-CAM v1.3 GOOUUU camera pins reserved / TBD"},
    },
    "esp32-cam": {
        "chip": "ESP32-D0WDQ6",
        "allowed_output": [2,4,12,13,14,15,16],
        "allowed_input": [2,4,12,13,14,15,16],
        "allowed_adc": [],
        "special": {"4": "Camera DATA", "33": "Camera PWDN"},
    },
    "esp32-wroom": {
        "chip": "ESP32",
        "allowed_output": [2,4,5,12,13,14,15,16,17,18,19,21,22,23,25,26,27,32,33],
        "allowed_input": [2,4,5,12,13,14,15,16,17,18,19,21,22,23,25,26,27,32,33,34,35,36,39],
        "allowed_adc": [32,33,34,35,36,39],
        "special": {},
    },
    "esp8266": {
        "chip": "ESP8266",
        "allowed_output": [0,2,4,5,12,13,14,15,16],
        "allowed_input": [0,2,4,5,12,13,14,15,16],
        "allowed_adc": [0],
        "special": {"2": "Built-in LED (inverted)"},
    },
}


def generate_config(name, board_type, wifi_ssid, wifi_pass, template):
    """Сгенерировать config.py для устройства."""
    return f'''"""
config.py — конфигурация ESP32 Edge Agent

=== Устройство: {name} ===
=== Тип: {board_type} ===
"""

# === Устройство ===
DEVICE_NAME = "{name}"

# === WiFi ===
WIFI_SSID = "{wifi_ssid}"
WIFI_PASS = "{wifi_pass}"

# === MQTT Broker ===
MQTT_HOST = "{MQTT_HOST}"
MQTT_PORT = {MQTT_PORT}
MQTT_USER = "{MQTT_USER}"
MQTT_PASS = "{MQTT_PASS}"
MQTT_CLIENT_ID = DEVICE_NAME

# === Топики ===
TOPIC_CMD = f"esp32/{{DEVICE_NAME}}/cmd/incoming"
TOPIC_RESULT = f"esp32/{{DEVICE_NAME}}/status/result"
TOPIC_TELEMETRY = f"esp32/{{DEVICE_NAME}}/status/telemetry"
TOPIC_ONLINE = f"esp32/{{DEVICE_NAME}}/status/online"
TOPIC_OFFLINE = f"esp32/{{DEVICE_NAME}}/status/offline"
TOPIC_REGISTER = f"esp32/{{DEVICE_NAME}}/register"

# === Пины ===
ALLOWED_OUTPUT_PINS = {template["allowed_output"]}
ALLOWED_INPUT_PINS = {template["allowed_input"]}
ALLOWED_ADC_PINS = {template["allowed_adc"]}

# === Телеметрия ===
TELEMETRY_INTERVAL = 60

# === Таймауты ===
CMD_TIMEOUT = 5000
WIFI_TIMEOUT = 10

# === Отладка ===
DEBUG = True

# === WebREPL ===
WEBREPL_PASS = "{WEBREPL_PASS}"
'''


def generate_notes(name, board_type, template):
    return f'''# {name}

**Тип:** {board_type}
**Чип:** {template["chip"]}
**Создан:** {datetime.now().strftime("%Y-%m-%d")}

## Распиновка

| Пин | Назначение |
|-----|-----------|
{chr(10).join(f"| {k} | {v} |" for k, v in template.get("special", {}).items()) or "| - | - |"}

## Подключённые датчики

(пока нет)

## История

- {datetime.now().strftime("%Y-%m-%d")}: Создано через provision.py
'''


def generate_initial_manifest(name, board_type, template):
    """Начальный manifest до первой прошивки/регистрации платы."""
    return {
        "schema_version": 1,
        "device": name,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "status": "provisioned_not_synced",
        "error": None,
        "registry": {
            "type": board_type,
            "firmware": "micropython",
            "firmware_version": "pending",
            "mac": "pending",
            "ip": "pending",
            "ota_enabled": True,
            "device_dir": f"devices/{name}",
        },
        "live_device_info": None,
        "summary": {"synced": 0, "different": 0, "missing_remote": 0, "extra_remote": 0, "missing_local": 0},
        "files": {},
        "hardware_only_updates": [
            {
                "name": "MicroPython firmware / bootloader / partition table",
                "current": "pending",
                "note": "До первой прошивки и для firmware-level обновлений требуется USB/COM hardware update.",
            }
        ],
        "notes": [
            "Initial manifest created by provision.py.",
            "Run: python3 tools/manifest.py <device> after first successful boot/OTA.",
            "Secrets are not stored in manifest.",
        ],
    }


def _pin_list(values):
    return ",".join(str(v) for v in values) or "-"


def _special_pin_rows(template):
    special = template.get("special", {})
    if not special:
        return "| - | - |"
    return "\n".join(f"| {pin} | {desc} |" for pin, desc in special.items())


def generate_device_docs(name, board_type, template):
    """Сгенерировать набор docs/*.md для папки устройства."""
    today = datetime.now().strftime("%Y-%m-%d")
    chip = template["chip"]
    outputs = _pin_list(template["allowed_output"])
    inputs = _pin_list(template["allowed_input"])
    adc = _pin_list(template["allowed_adc"])
    special_rows = _special_pin_rows(template)

    return {
        "README.md": f"""# {name} documentation

Папка сопровождения конкретной платы `{name}`.

## Плата

- **Device name:** `{name}`
- **Board type:** `{board_type}`
- **Chip:** {chip}
- **Firmware:** MicroPython, pending until first registration
- **Runtime:** MicroPython ESP32 Edge Agent
- **Transport:** MQTT
- **Created:** {today}

## Основные файлы

- `../config.py` — device-specific конфиг, содержит секреты, не коммитить.
- `../manifest.json` — серверный снимок файлов на плате: size/hash/status.
- `../notes.md` — краткая карточка платы.

## Рабочие команды

```bash
.venv/bin/python tools/esp32_cmd.py {name} heartbeat
.venv/bin/python tools/esp32_cmd.py {name} device_info
.venv/bin/python tools/sync_check.py {name}
.venv/bin/python tools/manifest.py {name}
.venv/bin/python tools/deploy_ota.py {name} --reboot
```

## Документы

- `hardware.md` — железо, питание, USB, особенности платы.
- `pinout.md` — разрешённые GPIO и специальные пины.
- `libraries.md` — ссылки на библиотеки и документацию.
- `firmware.md` — прошивка MicroPython, версии и ограничения.
- `ota.md` — что можно обновлять OTA, что требует USB.
- `recovery.md` — восстановление платы через USB/COM.
- `known-issues.md` — грабли и нюансы этой платы.
""",
        "hardware.md": f"""# Hardware — {name}

## Идентификация

- **Board type:** `{board_type}`
- **Chip:** {chip}
- **MAC:** pending until first registration
- **IP:** pending until first registration

## Питание

- Обычно: USB 5V или 5V/VIN от стабильного БП.
- Для автономного питания желательно иметь запас по току.
- Не подавать внешнее питание напрямую на 3.3V без уверенности в стабилизации.

## Boot / Reset

Для hardware flash/recovery обычно нужен режим загрузчика:

1. Зажать `BOOT`.
2. Нажать/отпустить `RST`.
3. Отпустить `BOOT`.
4. Запустить прошивку через `tools/flash.sh` / `esptool` / `mpremote`.

## Полезные ссылки

- Espressif DevKits docs: https://docs.espressif.com/projects/esp-dev-kits/en/latest/
- ESP32-S3 DevKitC-1 User Guide: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide.html
- ESP32-S3 Datasheet: https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf
- ESP32 product docs: https://docs.espressif.com/projects/esp-idf/en/latest/
""",
        "pinout.md": f"""# Pinout — {name}

Источник правды для runtime — `registry/registry.json` и `devices/{name}/config.py`.

## Разрешённые output GPIO

```text
{outputs}
```

## Разрешённые input GPIO

```text
{inputs}
```

## Разрешённые ADC GPIO

```text
{adc}
```

## Специальные пины

| GPIO | Назначение |
|---:|---|
{special_rows}

## Правила безопасности

- Не трогать пины вне whitelist без проверки datasheet/devkit schematic.
- Не использовать пины, занятые flash/PSRAM/USB/JTAG/boot strapping, если нет явного подтверждения.
- Для новых датчиков сначала добавить wiring, затем расширить whitelist и skills.

## Полезные ссылки

- MicroPython `machine.Pin`: https://docs.micropython.org/en/latest/library/machine.Pin.html
- MicroPython ADC: https://docs.micropython.org/en/latest/library/machine.ADC.html
- MicroPython NeoPixel: https://docs.micropython.org/en/latest/library/neopixel.html
""",
        "libraries.md": f"""# Libraries and references — {name}

## MicroPython / ESP32

- MicroPython ESP32 quick reference: https://docs.micropython.org/en/latest/esp32/quickref.html
- MicroPython ESP32 firmware downloads: https://micropython.org/download/
- MicroPython `machine`: https://docs.micropython.org/en/latest/library/machine.html
- MicroPython `network`: https://docs.micropython.org/en/latest/library/network.html
- MicroPython `uasyncio`: https://docs.micropython.org/en/latest/library/asyncio.html
- MicroPython filesystem / `os`: https://docs.micropython.org/en/latest/library/os.html

## MQTT

- MQTT protocol overview: https://mqtt.org/
- Eclipse Mosquitto: https://mosquitto.org/
- Mosquitto Docker image: https://hub.docker.com/_/eclipse-mosquitto
- `umqtt.simple` source/reference: https://github.com/micropython/micropython-lib/tree/master/micropython/umqtt.simple
- Paho MQTT Python client: https://github.com/eclipse-paho/paho.mqtt.python

## Flash / USB tools

- esptool documentation: https://docs.espressif.com/projects/esptool/en/latest/
- mpremote documentation: https://docs.micropython.org/en/latest/reference/mpremote.html

## ESP-IDF на будущее

- ESP-IDF Programming Guide: https://docs.espressif.com/projects/esp-idf/en/latest/
- ESP-MQTT component: https://docs.espressif.com/projects/esp-idf/en/latest/api-reference/protocols/mqtt.html
- ESP HTTPS OTA: https://docs.espressif.com/projects/esp-idf/en/latest/api-reference/system/esp_https_ota.html
""",
        "firmware.md": f"""# Firmware — {name}

## Текущее состояние

- **Runtime:** MicroPython
- **Version:** pending until first flash/registration
- **Board type:** `{board_type}`
- **Chip:** {chip}

Live-проверка после запуска:

```bash
.venv/bin/python tools/esp32_cmd.py {name} device_info
```

## Hardware-only update

Firmware `.bin`, bootloader, partition table и flash layout **не обновляются текущим MQTT OTA**.
Для них нужен USB/COM hardware update.

## Ссылки

- MicroPython firmware downloads: https://micropython.org/download/
- MicroPython ESP32 docs: https://docs.micropython.org/en/latest/esp32/quickref.html
- esptool docs: https://docs.espressif.com/projects/esptool/en/latest/
""",
        "ota.md": f"""# OTA policy — {name}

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
.venv/bin/python tools/sync_check.py {name}
.venv/bin/python tools/manifest.py {name}
.venv/bin/python tools/deploy_ota.py {name} --reboot
```
""",
        "recovery.md": f"""# Recovery — {name}

## Когда нужен recovery

- Плата не отвечает на `heartbeat`.
- Не появляется MQTT online/registration.
- Сломан `main.py`, `agent.py`, `config.py` или `skills/ota.py`.
- Требуется обновить MicroPython firmware.

## Быстрая диагностика

```bash
.venv/bin/python tools/esp32_cmd.py {name} heartbeat
.venv/bin/python tools/esp32_cmd.py {name} device_info
.venv/bin/python tools/sync_check.py {name}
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

- Секреты берутся из `.env` и `devices/{name}/config.py`.
- Не передавать пароли через CLI.
- После восстановления обновить `manifest.json`.
""",
        "known-issues.md": f"""# Known issues — {name}

## Пока не заполнено

Записывать сюда всё, что выяснится именно по этой плате:

- несовместимые firmware builds;
- проблемные пины;
- особенности питания;
- recovery-грабли;
- нюансы датчиков/исполнителей;
- отличия от похожих плат.

## Общие напоминания

- Текущий MQTT OTA обновляет файлы MicroPython, но не firmware.
- Если сломать `skills/ota.py`, дальнейший OTA может стать невозможен до USB recovery.
- Если сломать `config.py`, плата может не подключиться к WiFi/MQTT.
""",
    }


def write_device_docs(device_dir, name, board_type, template):
    """Создать docs/*.md для устройства."""
    docs_dir = os.path.join(device_dir, "docs")
    os.makedirs(docs_dir, exist_ok=True)
    for filename, content in generate_device_docs(name, board_type, template).items():
        path = os.path.join(docs_dir, filename)
        with open(path, "w") as f:
            f.write(content)
        print(f"  ✅ {path}")


def update_registry(name, board_type, template, wifi_ssid):
    """Добавить устройство в registry.json."""
    with open(REGISTRY_PATH) as f:
        reg = json.load(f)

    reg["updated"] = datetime.now().isoformat(timespec="seconds")
    reg["devices"][name] = {
        "type": board_type,
        "firmware": "micropython",
        "firmware_version": "pending",
        "mac": "pending",
        "ip": "pending",
        "wifi_ssid": wifi_ssid,
        "status": "provisioned",
        "last_seen": None,
        "hardware": {
            "chip": template["chip"],
        },
        "pins": {
            "allowed_output": template["allowed_output"],
            "allowed_input": template["allowed_input"],
            "allowed_adc": template["allowed_adc"],
            "special": template.get("special", {}),
        },
        "sensors": [],
        "actuators": [],
        "skills": [],
        "ota_enabled": True,
        "auto_skills": {},
        "device_dir": f"devices/{name}",
        "notes": "",
    }

    with open(REGISTRY_PATH, "w") as f:
        json.dump(reg, f, indent=2, ensure_ascii=False)

    print(f"  ✅ registry.json updated")


def main():
    parser = argparse.ArgumentParser(description="Provision new ESP32 device")
    parser.add_argument("--name", required=True, help="Device name (e.g. esp-s3-02)")
    parser.add_argument("--type", required=True, choices=list(BOARD_TEMPLATES.keys()),
                        help="Board type")
    parser.add_argument("--wifi-ssid", default=WIFI_SSID, help="WiFi SSID (from .env)")
    parser.add_argument("--wifi-pass", default=WIFI_PASS, help="WiFi password (from .env)")
    args = parser.parse_args()

    template = BOARD_TEMPLATES[args.type]

    print(f"🔧 Provisioning: {args.name} ({args.type})")

    # Создать каталог
    device_dir = os.path.join(DEVICES_DIR, args.name)
    os.makedirs(device_dir, exist_ok=True)

    # Сгенерировать config.py
    config_path = os.path.join(device_dir, "config.py")
    with open(config_path, "w") as f:
        f.write(generate_config(args.name, args.type, args.wifi_ssid, args.wifi_pass, template))
    print(f"  ✅ {config_path}")

    # Сгенерировать notes.md
    notes_path = os.path.join(device_dir, "notes.md")
    with open(notes_path, "w") as f:
        f.write(generate_notes(args.name, args.type, template))
    print(f"  ✅ {notes_path}")

    # Сгенерировать начальный manifest.json
    manifest_path = os.path.join(device_dir, "manifest.json")
    with open(manifest_path, "w") as f:
        json.dump(generate_initial_manifest(args.name, args.type, template), f, indent=2, ensure_ascii=False)
    print(f"  ✅ {manifest_path}")

    # Сгенерировать docs/*.md
    write_device_docs(device_dir, args.name, args.type, template)

    # Обновить registry
    update_registry(args.name, args.type, template, args.wifi_ssid)

    print(f"\n📋 Следующие шаги:")
    print(f"  1. Подключить плату по USB")
    print(f"  2. Прошить: ESP32_PORT=/dev/ttyACM0 bash tools/flash.sh")
    print(f"  3. Заменить config.py на devices/{args.name}/config.py")
    print(f"  4. Залить код: bash tools/flash.sh --code")
    print(f"  5. Устройство само зарегистрируется по MQTT")


if __name__ == "__main__":
    main()

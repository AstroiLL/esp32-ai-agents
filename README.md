# ESP32-S3 AI Edge Agent

**Edge-агент на ESP32-S3, управляемый Hermes Agent с сервера.**

## Концепция

ESP32-S3 работает как **skill-executor** — не LLM, а исполнительный агент.
Hermes на сервере планирует задачи и отправляет команды → ESP32 выполняет
скиллы (GPIO, датчики, реле, телеметрия) → возвращает JSON-ответ.

Архитектура вдохновлена ESP-Claw (Espressif), но без переноса LLM на устройство.

```
┌─────────────────────────────────┐     MQTT/HTTP      ┌──────────────────────┐
│  Hermes Agent (сервер)          │  ←──────────────→   │  ESP32-S3 Edge Agent │
│                                 │                     │                      │
│  • LLM планировщик              │   JSON commands     │  • Skill runtime     │
│  • Память, policy               │  ──────────→        │  • GPIO/I2C/SPI      │
│  • Маршрутизация скиллов        │                     │  • Датчики/реле      │
│  • Hermes skill: esp32-agent    │   JSON responses    │  • Локальный state   │
│                                 │  ←──────────        │  • Телеметрия        │
└─────────────────────────────────┘                     └──────────────────────┘
```

## Фазы

### Фаза 1 — MVP (MicroPython) 📍 текущая
- Прошивка ESP32-S3 MicroPython
- MQTT-клиент на ESP32 (async)
- 5 базовых скиллов: pin_set, pin_get, adc_read, wifi_status, heartbeat
- Hermes skill для вызова агента
- Mosquitto MQTT broker на сервере

### Фаза 2 — Расширение (MicroPython)
- Датчики: DHT22/BME280, DS18B20
- I2C дисплей (SSD1306)
- OTA-обновление кода
事件的 → Events: кнопки, прерывания
- Telemetry cron
- Named devices (несколько ESP32)

### Фаза 3 — Production (ESP-IDF)
- Порт скиллов на ESP-IDF (C/C++)
- TLS/MQTT over SSL
- Watchdog, stable OTA
- Deep sleep / power management
- Integration с Home Assistant (MQTT Discovery)

## Стек

| Компонент       | Фаза 1-2 (MVP)        | Фаза 3 (Production)  |
|-----------------|----------------------|----------------------|
| Firmware        | MicroPython          | ESP-IDF (C/C++)      |
| Связь           | MQTT (mqtt_as)       | MQTT over TLS        |
| Broker          | Mosquitto (Docker)   | Mosquitto + TLS      |
| Сервер          | Hermes Agent skill   | Hermes + MCP-bridge  |
| Прошивка        | mpremote / webflash  | idf.py               |
| Формат          | JSON                 | JSON + schema        |

## Структура проекта

```
ESP32-AI-Agent/
├── README.md              # этот файл
├── docs/
│   ├── ARCHITECTURE.md    # архитектура и протокол
│   ├── PROTOCOL.md        # формат сообщений MQTT
│   └── SKILLS.md          # каталог скиллов
├── micropython/           # код для ESP32 (Фаза 1-2)
│   ├── main.py            # точка входа
│   ├── config.py          # WiFi, MQTT, пины
│   ├── agent.py           # core agent loop
│   ├── skills/            # модули скиллов
│   │   ├── gpio.py
│   │   ├── sensors.py
│   │   ├── system.py
│   │   └── display.py
│   └── lib/               # внешние библиотеки
│       └── mqtt_as.py
├── devices/               # device-specific данные
│   └── esp-s3-01/
│       ├── config.py       # секретный конфиг платы, gitignored
│       ├── manifest.json   # снимок файлов на плате
│       ├── notes.md        # краткая карточка платы
│       └── docs/           # документация конкретной платы
│           ├── README.md
│           ├── hardware.md
│           ├── pinout.md
│           ├── libraries.md
│           ├── firmware.md
│           ├── ota.md
│           ├── recovery.md
│           └── known-issues.md
├── hermes-skill/          # Hermes skill для управления ESP32
│   └── SKILL.md
├── tools/
│   ├── flash.sh           # скрипт прошивки
│   ├── monitor.sh         # serial monitor
│   ├── manifest.py        # manifest файлов на плате
│   └── notify_online.py   # уведомление при появлении/пропадании платы
└── docker/
    └── mosquitto.conf     # конфиг MQTT broker
```

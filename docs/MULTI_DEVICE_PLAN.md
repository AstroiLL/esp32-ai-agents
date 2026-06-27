# План развития мульти-контроллерной системы ESP32

## Концепция

Универсальная система управления множеством микроконтроллеров (ESP32-S3, ESP-CAM,
ESP8266, RP2040 и др.) с единой точкой управления через Hermes Agent.

Каждый контроллер:
- Имеет уникальное имя (esp-s3-01, esp-cam-01, relay-01, ...)
- Прошивается один раз (USB), затем работает автономно
- Обновляется по OTA (WiFi/MQTT), без USB
- Регистрируется в центральной базе при первом подключении
- Адресуется по имени из Hermes

---

## Архитектура

```
                         ┌─────────────────────────────┐
                         │     Hermes Agent (сервер)    │
                         │                             │
                         │  ┌─────────────────────┐    │
                         │  │  Device Registry     │    │
                         │  │  (registry.json)     │    │
                         │  └─────────┬───────────┘    │
                         │            │                │
                         │  ┌─────────▼───────────┐    │
                         │  │  MQTT Broker         │    │
                         │  │  (Mosquitto)         │    │
                         │  └──┬─────┬─────┬──────┘    │
                         └─────┼─────┼─────┼───────────┘
                               │     │     │
                    ┌──────────┘     │     └──────────┐
                    │                │                │
              ┌─────▼─────┐  ┌──────▼──────┐  ┌──────▼──────┐
              │ esp-s3-01  │  │ esp-cam-01  │  │ relay-01    │
              │ MicroPython│  │ MicroPython │  │ ESP-IDF     │
              │ edge-agent │  │ edge-agent  │  │ edge-agent  │
              └────────────┘  └─────────────┘  └─────────────┘
```

---

## Структура проекта

```
ESP32-AI-Agent/
├── README.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── PROTOCOL.md
│   ├── SKILLS.md               # общий каталог скиллов
│   └── DEVICE_TYPES.md         # типы поддерживаемых контроллеров
│
├── registry/
│   ├── registry.json           # база всех контроллеров
│   └── templates/              # шаблоны конфигов для типов
│       ├── esp32-s3.json
│       ├── esp32-cam.json
│       ├── esp8266.json
│       └── relay-board.json
│
├── core/                       # общий код агента (для всех плат)
│   ├── agent.py                # ядро: MQTT loop, dispatcher
│   ├── config.py               # загрузка конфига устройства
│   ├── skills/                 # базовые скиллы (общие для всех)
│   │   ├── __init__.py
│   │   ├── gpio.py
│   │   ├── system.py
│   │   ├── ota.py
│   │   └── registry.py         # саморегистрация при первом запуске
│   └── lib/
│       └── mqtt_as.py          # MQTT библиотека
│
├── devices/                    # файлы, уникальные для каждого устройства
│   ├── esp-s3-01/
│   │   ├── config.py           # имя, WiFi, пины, датчики; содержит секреты
│   │   ├── manifest.json       # снимок файлов на плате: size/hash/status
│   │   ├── notes.md            # заметки, история
│   │   ├── docs/               # документация конкретной платы
│   │   │   ├── README.md
│   │   │   ├── hardware.md
│   │   │   ├── pinout.md
│   │   │   ├── libraries.md
│   │   │   ├── firmware.md
│   │   │   ├── ota.md
│   │   │   ├── recovery.md
│   │   │   └── known-issues.md
│   │   └── skills/             # уникальные скиллы (rgb, camera, ...)
│   ├── esp-cam-01/
│   │   ├── config.py
│   │   ├── manifest.json
│   │   ├── docs/
│   │   └── skills/
│   │       └── camera.py
│   └── relay-01/
│       ├── config.py
│       ├── manifest.json
│       └── docs/
│
├── hermes-skill/
│   └── SKILL.md                # Hermes skill (управление всеми)
│
├── tools/
│   ├── flash.sh                # прошивка нового устройства (USB)
│   ├── provision.py            # настройка нового устройства
│   ├── deploy_ota.py           # OTA-деплой по WiFi
│   ├── esp32_cmd.py            # отправка команды одному устройству
│   ├── broadcast.py            # широковещательная команда всем
│   ├── registry.py             # CRUD реестра из CLI
│   └── monitor.py              # мониторинг всех устройств
│
└── docker/
    ├── compose.yaml
    ├── mosquitto.conf
    ├── up.sh / down.sh / update.sh
    └── gen-passwd.sh
```

---

## База контроллеров (registry.json)

```json
{
  "version": 1,
  "updated": "2026-06-25T19:00:00",
  "devices": {
    "esp-s3-01": {
      "type": "esp32-s3-devkitc1",
      "firmware": "micropython",
      "version": "v1.26.1",
      "mac": "e0:72:a1:d7:2b:a0",
      "ip": "10.10.10.249",
      "wifi_ssid": "Python",
      "status": "online",
      "last_seen": "2026-06-25T19:30:00",
      "hardware": {
        "chip": "ESP32-S3 N16R8",
        "flash_mb": 16,
        "psram_mb": 8,
        "usb_port": "COM (CH343)"
      },
      "pins": {
        "allowed_output": [1,2,3,4,5,6,7,8,9,10,11,12,13,14,21,38,39,40,41,42,48],
        "allowed_input": [1,2,3,4,5,6,7,8,9,10,11,12,13,14,21,38,39,40,41,42],
        "allowed_adc": [1,2,3,4,5,6,7,8,9,10],
        "special": {"48": "WS2812 RGB LED"}
      },
      "sensors": [],
      "actuators": [],
      "skills": ["ping","pin_set","pin_get","adc_read","wifi_status",
                  "heartbeat","list_skills","reboot","set_led_color",
                  "get_led_color","led_off","rainbow","stop_rainbow",
                  "ota_write","ota_read","ota_list","ota_reboot"],
      "ota_enabled": true,
      "auto_skills": {"rainbow": {"duration": 10, "brightness": 0.3}},
      "device_dir": "devices/esp-s3-01",
      "notes": "Тестовая плата на столе"
    },
    "esp-cam-01": {
      "type": "esp32-cam",
      "firmware": "micropython",
      "status": "planned",
      "hardware": {"chip": "ESP32-D0WDQ6", "camera": "OV2640"},
      "pins": {"special": {"4": "Camera DATA", "33": "Camera PWDN"}},
      "skills": ["ping","heartbeat","ota_*"],
      "planned_skills": ["take_photo","stream_video","detect_motion"],
      "notes": "Заказать плату"
    }
  }
}
```

---

## Жизненный цикл устройства

### 1. Прошивка (один раз, USB)

```bash
# Подключить плату по USB
# Запустить provisioning:
python3 provision.py --name esp-cam-01 --type esp32-cam
# WiFi/MQTT пароли берутся из .env

# Скрипт делает:
# 1. Прошивает MicroPython (если нужно)
# 2. Генерирует config.py с именем и WiFi
# 3. Заливает core/ + уникальные skills
# 4. При первом запуске устройство само регистрируется в registry.json
```

### 2. Регистрация (автоматически при первом запуске)

При подаче питания контроллер:
1. Подключается к WiFi
2. Подключается к MQTT
3. Отправляет `esp32/{name}/register` с описанием себя:
   - MAC, чип, версия firmware
   - Список доступных пинов
   - Список скиллов
   - Подключённые датчики (если есть)
4. Hermes получает это и обновляет `registry.json`

### 3. Работа (по MQTT, без USB)

```bash
# Команда конкретному устройству
python3 tools/esp32_cmd.py esp-s3-01 pin_set '{"pin":2,"value":1}'

# Широковещательная команда всем
python3 tools/broadcast.py ping

# OTA-обновление одного устройства
python3 tools/deploy_ota.py esp-s3-01 --reboot

# OTA-обновление всех
python3 tools/deploy_ota.py --all --reboot

# Мониторинг всех устройств
python3 tools/monitor.py
```

### 4. Добавление датчиков/aktuators

```bash
# Зарегистрировать датчик на устройстве
python3 tools/registry.py add-sensor esp-s3-01 \
    --name "temp-living" --type DS18B20 --pin 4

# Hermes автоматически:
# 1. Обновляет registry.json
# 2. Загружает skills/sensors.py на устройство (OTA)
# 3. Перезагружает устройство
# 4. Теперь доступен скилл read_temp
```

---

## Типы поддерживаемых контроллеров

### Уровень 1: MicroPython (текущий, отлажен)

| Тип | Чип | Особенности | Спец-скиллы |
|-----|-----|-------------|-------------|
| `esp32-s3-devkitc1` | ESP32-S3 | USB-JTAG, PSRAM, RGB LED | rgb, gpio, adc |
| `esp32-cam` | ESP32-D0WD | Camera OV2640, SD card | camera, stream |
| `esp32-wroom` | ESP32 | Базовый, дешёвый | gpio, adc |
| `esp8266` | ESP8266 | Дешёвый, мало памяти | gpio, adc (огранич.) |
| `esp32-s2` | ESP32-S2 | USB OTG, низкое потребление | gpio, usb-host |
| `rp2040-pico` | RP2040 | Dual-core, дешёвый | gpio, pwm |

### Уровень 2: ESP-IDF / Arduino (перспектива)

Для production: TLS, watchdog, deep sleep, OTA-partition.

---

## Фазы развития

### Фаза 1 — Текущая (готова ✅)

- [x] Mosquitto MQTT broker в Docker
- [x] ESP32-S3 DevKitC-1 (esp-s3-01 / edge-01) работает
- [x] 17 скиллов: GPIO, ADC, RGB LED, OTA, system
- [x] Hermes skill установлен
- [x] OTA-деплой по WiFi
- [x] Автозапуск радуги

### Фаза 2 — Мульти-устройство (следующая)

- [ ] `registry.json` — центральная база устройств
- [ ] `provision.py` — настройка новых устройств
- [ ] Саморегистрация при первом запуске
- [ ] Переименование `edge-01` → `esp-s3-01`
- [ ] Структура `devices/{name}/` для каждого
- [ ] `broadcast.py` — команды всем устройствам
- [ ] `monitor.py` — дашборд всех устройств
- [ ] Добавить 2-е устройство (esp-s3-02 или esp-cam-01)

### Фаза 3 — Датчики и актуаторы

- [ ] Скиллы: DS18B20, DHT22, BME280, SSD1306
- [ ] Автоматическая загрузка нужного скилла по датчику
- [ ] Регистрация датчиков в registry с привязкой к пинам
- [ ] Телеметрия: периодический опрос датчиков → база
- [ ] Cron: Hermes опрашивает датчики по расписанию
- [ ] Алерты: превышение порогов → уведомление

### Фаза 4 — ESP-CAM и зрение

- [ ] ESP32-CAM:拍照, стриминг
- [ ] Детекция движения
- [ ] Сохранение фото на сервер
- [ ] Интеграция с Home Assistant (MQTT Discovery)

### Фаза 5 — Production (ESP-IDF)

- [ ] Порт core/ на ESP-IDF (C/C++)
- [ ] TLS MQTT (шифрованный канал)
- [ ] Dual-partition OTA (надёжное обновление)
- [ ] Watchdog, deep sleep, power management
- [ ] Веб-интерфейс настройки (fallback)

### Фаза 6 — Экосистема

- [ ] Веб-дашборд (CosmOS-совместимый)
- [ ] Автодискавери новых устройств в сети
- [ ] Группы устройств (комната, этаж)
- [ ] Сценарии: "если движение → включи свет + сделай фото"
- [ ] Интеграция с Home Assistant / OpenHAB
- [ ] MCP-bridge для агентных экосистем

---

## Универсальность протокола

Все контроллеры говорят на одном языке JSON-over-MQTT:

```
Команда:  esp32/{name}/cmd/incoming     {"id":"...","skill":"...","args":{...}}
Ответ:    esp32/{name}/status/result     {"id":"...","ok":true,"result":{...}}
Телем:    esp32/{name}/status/telemetry  {"ts":...,"device":"...","sensors":{...}}
Онлайн:   esp32/{name}/status/online     {"device":"...","status":"online"}
Оффлайн:  esp32/{name}/status/offline    (retained, LWT)
Регис:    esp32/{name}/register          {"mac":"...","chip":"...","skills":[...]}
```

Это работает и для MicroPython, и для ESP-IDF — меняется только реализация на устройстве.

# Архитектура ESP32 Edge Agent

## Принцип

ESP32-S3 — **не LLM-агент**, а **skill-executor**: исполнительный узел,
который получает JSON-команды от Hermes и возвращает JSON-ответы.
Интеллект, планирование и память остаются на сервере.

## Поток выполнения

```
1. Пользователь → Hermes: "Включи свет на ESP-01"
2. Hermes LLM → понимает намерение → выбирает skill: pin_set
3. Hermes → MQTT: esp32/edge-01/cmd/incoming
   {"id":"req-001","skill":"pin_set","args":{"pin":2,"value":1}}
4. ESP32 получает → выполняет Pin(2).value(1)
5. ESP32 → MQTT: esp32/edge-01/status/result
   {"id":"req-001","ok":true,"result":{"pin":2,"value":1}}
6. Hermes получает ответ → сообщает пользователю
```

## Компоненты

### Сервер (Hermes)
- **Skill `esp32-agent`** — интерфейс вызова ESP32 устройств
- **MQTT client** — подписка на топики устройств
- **Device registry** — список известных устройств и их пинов
- **Timeout handler** — 5 сек ожидание, затем offline

### ESP32-S3 (Edge Agent)
- **agent.py** — main loop, MQTT subscribe, dispatch
- **config.py** — WiFi, MQTT broker, имя устройства, whitelist пинов
- **skills/** — модули с реализацией каждого скилла
- **Watchdog** — аппаратный WDT, перезагрузка при зависании

### MQTT Broker (Mosquitto)
- Docker контейнер на ryzen (10.10.10.50)
- Порт 1883 (Фаза 1), 8883 TLS (Фаза 3)
- Аутентификация: user/password (Фаза 1)

## Именование устройств

Каждое ESP32-устройство имеет уникальное имя (device_name):
- Задаётся в `config.py` при прошивке
- Используется в MQTT-топиках: `esp32/{device_name}/...`
- Hermes хранит реестр: имя → IP, пины, скиллы, описание

Пример:
- `edge-01` — настольная плата для тестов
- `relay-living` — реле в гостиной
- `sensor-kitchen` — датчик на кухне

## Масштабирование

- До 20+ устройств на один MQTT broker без проблем
- Hermes skill работает с любым количеством устройств
- Каждое устройство независимо — отказ одного не влияет на другие
- Добавление устройства = прошивка + регистрация в Hermes

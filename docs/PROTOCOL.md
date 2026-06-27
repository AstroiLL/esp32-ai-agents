# Протокол обмена сообщениями

## Топики MQTT

```
esp32/{device_name}/cmd/incoming     # ← Hermes → ESP32 (команды)
esp32/{device_name}/status/result     # → ESP32 → Hermes (ответы)
esp32/{device_name}/status/telemetry  # → ESP32 → Hermes (телеметрия)
esp32/{device_name}/status/online     # → ESP32 (LWT online)
esp32/{device_name}/status/offline    # → ESP32 (LWT offline, retained)
```

## Формат команды (Hermes → ESP32)

```json
{
  "id": "req-001",
  "skill": "pin_set",
  "args": {
    "pin": 2,
    "value": 1
  }
}
```

## Формат ответа (ESP32 → Hermes)

### Успех
```json
{
  "id": "req-001",
  "ok": true,
  "result": {
    "pin": 2,
    "value": 1
  }
}
```

### Ошибка
```json
{
  "id": "req-001",
  "ok": false,
  "error": "Pin 2 is not configured as output"
}
```

## Телеметрия (ESP32 → Hermes, каждые 60 сек)

```json
{
  "ts": 1719216000,
  "device": "edge-01",
  "uptime": 3600,
  "wifi_rssi": -55,
  "free_mem": 145000,
  "cpu_temp": 42.5,
  "pins": {
    "2": 1,
    "4": 0
  }
}
```

## Соглашения

- `id` — уникальный идентификатор запроса, генерируется Hermes
- `device_name` — имя устройства, задаётся в config.py при прошивке
- Все значения в SI единицах (градусы Цельсия, вольты и т.д.)
- Таймаут ответа: 5 секунд. Если нет — Hermes считает устройство оффлайн
- QoS: 1 для команд, 0 для телеметрии
- Retained: только offline/online статус

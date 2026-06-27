# Каталог скиллов ESP32 Edge Agent

**Плата:** ESP32-S3 DevKitC-1 N16R8 (16MB Flash, 8MB PSRAM)
**Firmware:** MicroPython v1.26.1
**Связь:** MQTT → Mosquitto 10.10.10.50:1883
**Устройство:** edge-01 (10.10.10.249)

## Базовые скиллы (GPIO)

| Skill          | Args                    | Result                  | Описание                     |
|----------------|-------------------------|-------------------------|------------------------------|
| `ping`         | `{}`                    | `{pong: true}`          | Проверка живости             |
| `pin_set`      | `{pin, value}`          | `{pin, value}`          | Установить GPIO (0/1)        |
| `pin_get`      | `{pin}`                 | `{pin, value}`          | Считать GPIO                 |
| `adc_read`     | `{pin}`                 | `{pin, mv: 2787}`       | Прочитать ADC (милливольты)  |
| `wifi_status`  | `{}`                    | `{ip, gateway, dns}`    | Статус WiFi                  |
| `heartbeat`    | `{}`                    | `{uptime, free_mem}`    | Состояние устройства         |
| `list_skills`  | `{}`                    | `{skills: [...]}`       | Список всех скиллов          |
| `reboot`       | `{}`                    | `{rebooting: true}`     | Перезагрузка ESP32 (dangerous) |

## RGB LED (WS2812, GPIO 48)

| Skill            | Args                         | Result                    | Описание                     |
|------------------|------------------------------|---------------------------|------------------------------|
| `set_led_color`  | `{r, g, b}`                  | `{r, g, b}`               | Установить цвет (0-255)      |
| `get_led_color`  | `{}`                         | `{r, g, b}`               | Текущий цвет                 |
| `led_off`        | `{}`                         | `{off: true}`             | Выключить LED                |
| `rainbow`        | `{duration, brightness}`     | `{rainbow: "started"}`    | Радуга: красный→синий→красный |
| `stop_rainbow`   | `{}`                         | `{rainbow: "stopped"}`    | Остановить анимацию          |

**Rainbow:** автозапуск при подаче питания. 10 сек красный→синий, 10 сек обратно.

## OTA (обновление по WiFi)

| Skill          | Args                    | Result                  | Описание                     |
|----------------|-------------------------|-------------------------|------------------------------|
| `ota_write`    | `{path, content}`       | `{path, size}`          | Записать .py файл (dangerous)|
| `ota_read`     | `{path}`                | `{path, size, content}` | Прочитать файл               |
| `ota_list`     | `{}`                    | `{files: [...]}`        | Список всех файлов           |
| `ota_reboot`   | `{}`                    | `{rebooting: true}`     | Перезагрузка после OTA (dangerous) |

## Контроль файлов на плате

- `devices/<device>/manifest.json` — серверный снимок файлов, загруженных на плату.
- `python3 tools/manifest.py <device>` — обновить manifest по запросу.
- `python3 tools/sync_check.py <device>` — сравнить локальные OTA-файлы с платой и обновить manifest.
- `python3 tools/deploy_ota.py <device> ...` — после OTA-деплоя manifest обновляется автоматически.
- Manifest содержит только размеры/hash/status; содержимое `config.py` и секреты в него не записываются.

## Серверные уведомления

- `tools/notify_online.py` проверяет все устройства из `registry/registry.json`.
- При переходе платы из `offline/unknown` в `online` печатает Telegram-ready уведомление о появлении.
- При переходе `online → offline` печатает Telegram-ready уведомление о пропадании.
- В штатном режиме запускается Hermes cron через `~/.hermes/scripts/esp32_notify_online.sh` раз в минуту.
- Если изменений состояния нет, stdout пустой — уведомление не отправляется.

## Перспективные скиллы (Фаза 2)

| Skill            | Args                         | Result                    | Описание                     |
|------------------|------------------------------|---------------------------|------------------------------|
| `read_temp`      | `{pin: 4}`                   | `{temp: 23.5}`            | DS18B20 температура          |
| `read_dht`       | `{pin: 5}`                   | `{temp, humidity}`        | DHT22/DHT11                  |
| `read_bme280`    | `{sda, scl, addr}`           | `{temp, humidity, pressure}` | BME280 по I2C             |
| `display_text`   | `{text, x, y, size}`         | `{ok: true}`              | SSD1306 OLED                 |
| `i2c_scan`       | `{}`                         | `{devices: [...]}`        | Скан I2C шины                |

## Безопасность

- Dangerous-скиллы (`reboot`, `ota_write`, `ota_reboot`) требуют подтверждения
- Пины должны быть в whitelist на устройстве (config.py)
- OTA: только .py файлы, нельзя перезаписать boot.py
- Произвольный код не выполняется — только предопределённые скиллы
- Таймаут ответа: 5 секунд

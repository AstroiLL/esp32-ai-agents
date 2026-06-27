# Known issues — esp-s3-01

## MicroPython firmware

- MicroPython v1.19.1 не использовать: ранее были проблемы с `umqtt`/совместимостью.
- `ESP32_GENERIC_S3-SPIRAM_OCT` не использовать для этой платы: ранее ломал USB/REPL.
- Рабочий target: `ESP32_GENERIC_S3`, MicroPython v1.26.1.

## OTA

- Текущий MQTT OTA обновляет файлы MicroPython, но не firmware.
- Если сломать `skills/ota.py`, дальнейший OTA может стать невозможен до USB recovery.
- Если сломать `config.py`, плата может не подключиться к WiFi/MQTT.

## Paths / hash

- `ota_list` должен отдавать пути без начального `/`.
- Hash на MicroPython считается через `ubinascii.hexlify(hashlib.sha256(...).digest())`, потому что `.hexdigest()` может отсутствовать.

## RGB LED

- Built-in RGB LED: GPIO 48.
- Автозапуск радуги настроен через `main.py`/`skills/rgb.py`.

## Документировать при появлении

- Новые датчики: добавить wiring и ссылки.
- Новые actuator/relay: добавить active-high/active-low, GPIO и ограничения.
- Любые recovery-грабли: сразу записывать сюда.

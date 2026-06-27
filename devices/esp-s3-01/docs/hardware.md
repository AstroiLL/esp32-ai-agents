# Hardware — esp-s3-01

## Идентификация

- **Плата:** ESP32-S3 DevKitC-1 N16R8
- **Чип:** ESP32-S3
- **MAC:** `e0:72:a1:d7:2b:a0`
- **Flash:** 16 MB
- **PSRAM:** 8 MB Octal PSRAM
- **USB/Serial:** COM / CH343 на этой плате
- **Built-in RGB LED:** GPIO 48, WS2812/NeoPixel

## Питание

- Нормальный вариант: USB 5V от БП или сервера.
- Для автономного питания: 5V/VIN от стабильного БП, желательно ≥500 mA.
- Не подавать внешнее питание напрямую на 3.3V pin без уверенности в стабилизации.

## Boot / Reset

Для hardware flash/recovery обычно нужен режим загрузчика:

1. Зажать `BOOT`.
2. Нажать/отпустить `RST`.
3. Отпустить `BOOT`.
4. Запустить прошивку через `tools/flash.sh` / `esptool` / `mpremote`.

## Полезные ссылки

- ESP32-S3 DevKitC-1 User Guide: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide.html
- ESP32-S3 Datasheet: https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf
- ESP32-S3 Technical Reference Manual: https://www.espressif.com/sites/default/files/documentation/esp32-s3_technical_reference_manual_en.pdf
- ESP32-S3 product page: https://www.espressif.com/en/products/socs/esp32-s3
- Espressif DevKits docs: https://docs.espressif.com/projects/esp-dev-kits/en/latest/

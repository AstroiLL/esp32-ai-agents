# Hardware — esp-cam-02

## Идентификация

- **Board type:** `esp32-s3-cam-goouuu-v13`
- **Chip:** ESP32-S3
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

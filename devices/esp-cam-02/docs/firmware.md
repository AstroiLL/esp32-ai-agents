# Firmware — esp-cam-02

## Текущее состояние

- **Runtime:** MicroPython
- **Version:** pending until first flash/registration
- **Board type:** `esp32-s3-cam-goouuu-v13`
- **Chip:** ESP32-S3

Live-проверка после запуска:

```bash
.venv/bin/python tools/esp32_cmd.py esp-cam-02 device_info
```

## Hardware-only update

Firmware `.bin`, bootloader, partition table и flash layout **не обновляются текущим MQTT OTA**.
Для них нужен USB/COM hardware update.

## Ссылки

- MicroPython firmware downloads: https://micropython.org/download/
- MicroPython ESP32 docs: https://docs.micropython.org/en/latest/esp32/quickref.html
- esptool docs: https://docs.espressif.com/projects/esptool/en/latest/

# Pinout — esp-s3-01

Источник правды для runtime — `registry/registry.json` и `devices/esp-s3-01/config.py`.

## Разрешённые output GPIO

```text
1,2,3,4,5,6,7,8,9,10,11,12,13,14,21,38,39,40,41,42,48
```

## Разрешённые input GPIO

```text
1,2,3,4,5,6,7,8,9,10,11,12,13,14,21,38,39,40,41,42
```

## Разрешённые ADC GPIO

```text
1,2,3,4,5,6,7,8,9,10
```

## Специальные пины

| GPIO | Назначение |
|---:|---|
| 48 | Built-in WS2812 RGB LED / NeoPixel |

## Правила безопасности

- Не трогать пины вне whitelist без проверки datasheet/devkit schematic.
- Не использовать пины, занятые flash/PSRAM/USB/JTAG/boot strapping, если нет явного подтверждения.
- Для новых датчиков сначала добавить wiring в `sensors.md`/`actuators.md`, затем расширить whitelist и skills.

## Полезные ссылки

- ESP32-S3 DevKitC-1 User Guide / pin layout: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide.html
- MicroPython `machine.Pin`: https://docs.micropython.org/en/latest/library/machine.Pin.html
- MicroPython ADC: https://docs.micropython.org/en/latest/library/machine.ADC.html
- MicroPython NeoPixel: https://docs.micropython.org/en/latest/library/neopixel.html

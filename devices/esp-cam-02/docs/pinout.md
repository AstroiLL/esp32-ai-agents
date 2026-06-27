# Pinout — esp-cam-02

Источник правды для runtime — `registry/registry.json` и `devices/esp-cam-02/config.py`.

## Разрешённые output GPIO

```text
-
```

## Разрешённые input GPIO

```text
-
```

## Разрешённые ADC GPIO

```text
-
```

## Специальные пины

| GPIO | Назначение |
|---:|---|
| 4 | CAM_SIOD / SCCB SDA |
| 5 | CAM_SIOC / SCCB SCL |
| 6 | CAM_VSYNC |
| 7 | CAM_HREF |
| 8 | CAM_Y4 / D2 |
| 9 | CAM_Y3 / D1 |
| 10 | CAM_Y5 / D3 |
| 11 | CAM_Y2 / D0 |
| 12 | CAM_Y6 / D4 |
| 13 | CAM_PCLK |
| 15 | CAM_XCLK |
| 16 | CAM_Y9 / D7 |
| 17 | CAM_Y8 / D6 |
| 18 | CAM_Y7 / D5 |
| camera | OV3660 detected: SCCB address `0x3c`, PID `0x3660` |

## Правила безопасности

- Не трогать пины вне whitelist без проверки datasheet/devkit schematic.
- Не использовать пины, занятые flash/PSRAM/USB/JTAG/boot strapping, если нет явного подтверждения.
- Для новых датчиков сначала добавить wiring, затем расширить whitelist и skills.

## Полезные ссылки

- MicroPython `machine.Pin`: https://docs.micropython.org/en/latest/library/machine.Pin.html
- MicroPython ADC: https://docs.micropython.org/en/latest/library/machine.ADC.html
- MicroPython NeoPixel: https://docs.micropython.org/en/latest/library/neopixel.html

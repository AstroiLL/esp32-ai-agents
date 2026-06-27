# Camera firmware options — esp-cam-02

Дата исследования: 2026-06-26

## Плата

- Device: `esp-cam-02`
- Board: GOOUUU ESP32-S3-CAM v1.3
- Sensor detected: OV3660
- SCCB/I2C: `0x3c`
- PID: `0x3660` (`0x300a=0x36`, `0x300b=0x60`)
- Camera pins:
  - XCLK `GPIO15`
  - SIOC/SCL `GPIO5`
  - SIOD/SDA `GPIO4`
  - VSYNC `GPIO6`
  - HREF `GPIO7`
  - PCLK `GPIO13`
  - D0..D7: `GPIO11,9,8,10,12,18,17,16`

## Вывод по MicroPython

Официальный `ESP32_GENERIC_S3` MicroPython не содержит `camera` module. На `esp-cam-02` проверено: `import camera` даёт `ImportError`.

Рабочие варианты для камеры на MicroPython есть, но это **community/custom firmware**, не официальный generic firmware:

1. `cnadler86/micropython-camera-API`
   - Современный camera API для MicroPython.
   - Есть prebuilt firmware `mpy_cam-v1.27.0-ESP32_GENERIC_S3-SPIRAM_OCT.zip`.
   - Поддерживает ESP32-S3 и сенсоры: OV7670, OV7725, OV2640, OV3660, OV5640, NT99141, GC2145, GC032A, GC0308, BF3005, BF20A6, SC030IOT.
   - Для generic firmware можно передать pin mapping в `Camera(...)`.
   - Требует активной PSRAM (`#error Camera only works on boards configured with spiram`).

2. `lemariva/micropython-camera-driver`
   - Старый вариант `import camera`, исторически ESP32-CAM/OV2640.
   - README говорит про MicroPython v1.18/v1.21 и ESP-IDF 4.4/5.0.
   - Для нашей ESP32-S3 + OV3660 менее подходящий вариант.

3. `jono-allen/esp32-camera-for-micropython`
   - По сути C-компонент/форк `esp32-camera`, а не готовый Python-level module.
   - Поддерживает OV3660, но требует интеграции в firmware.

## Вывод по Arduino / ESP-IDF

Самый надёжный путь для платы, ценной именно камерой — прошивка на Arduino/ESP-IDF с `esp32-camera`:

- `espressif/esp32-camera` поддерживает ESP32-S3 и OV3660.
- В примерах найден профиль `BOARD_ESP32S3_GOOUUU` с нашим pinout.
- Локально найден проект `zhuhai-esp/ESP32-S3-Goouuu-Cam`, где Goouuu-CAM WebServer использует ESP32-S3 + camera stack.

Плюс: максимальная вероятность быстро получить JPEG capture / MJPEG stream.
Минус: текущий MicroPython MQTT edge-agent нужно будет заменить или портировать как C/Arduino firmware с MQTT-командами.

## PSRAM issue

Текущий boot log на официальном `ESP32_GENERIC_S3 v1.28.0`:

```text
quad_psram: PSRAM chip is not connected, or wrong PSRAM line mode
esp_psram: PSRAM enabled but initialization failed
```

Найденные причины:

- MicroPython download page: standard `ESP32_GENERIC_S3` supports boards with/without SPIRAM, **but if board has Octal SPIRAM, use `spiram-oct` variant**.
- Espressif docs: PSRAM type/mode must match hardware; Quad/Octal PSRAM are distinct modes.
- MicroPython discussion #16306: identical `PSRAM ID read error ... wrong PSRAM line mode` on ESP32-S3 N8R8 was solved by using Octal PSRAM firmware variant.

Вероятность дефекта платы низкая, потому что `esptool` видит:

```text
Embedded PSRAM 8MB (AP_3v3)
```

Камера не должна вызывать PSRAM init failure: PSRAM находится внутри/на модуле ESP32-S3, камера — отдельный DVP/SCCB сенсор. Ошибка возникает на раннем boot до работы camera driver.

## Рекомендуемый следующий шаг

1. Безопасный диагностический тест: прошить официальный `ESP32_GENERIC_S3-SPIRAM_OCT-20260406-v1.28.0.bin` и проверить:
   - исчезла ли PSRAM ошибка;
   - `os.uname()`;
   - размер heap/free memory;
   - WiFi/MQTT edge-agent после перезаливки кода.

2. Если PSRAM заработает — попробовать `cnadler86/micropython-camera-API` prebuilt:
   - `mpy_cam-v1.27.0-ESP32_GENERIC_S3-SPIRAM_OCT.zip`;
   - проверить `from camera import Camera`;
   - инициализировать OV3660 с GOOUUU pin mapping.

3. Если MicroPython-camera нестабилен/не заводится — перейти на ESP-IDF/Arduino camera firmware с MQTT control. Это наиболее практичный путь для камеры.

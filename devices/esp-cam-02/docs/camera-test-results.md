# Camera test results — esp-cam-02

## Тестовая прошивка #1: `ESP32_GENERIC_S3-SPIRAM_OCT` v1.28.0

| Параметр | Значение |
|---|---|
| PSRAM | ✅ 8.3 MB доступно |
| MQTT Agent | ✅ онлайн, heartbeat |
| camera import | ❌ нет модуля |
| **Вывод** | Официальный MicroPython не содержит `camera` |

## Тестовая прошивка #2: `micropython-camera-API` `ESP32_GENERIC_S3-SPIRAM_OCT`

| Параметр | Значение |
|---|---|
| PSRAM | ✅ 8.3 MB |
| camera import | ✅ работает |
| **RGB565 QVGA capture** | ✅ 153600 bytes |
| **YUV422 QQVGA capture** | ✅ 38400 bytes |
| **GRAYSCALE QVGA capture** | ✅ 76800 bytes |
| **JPEG capture** | ❌ OSError "Failed to capture initial frame" |
| **Вывод** | Raw capture работает, JPEG compression в firmware не заведена |

## Тестовая прошивка #3: `micropython-camera-API` `FREENOVE_ESP32S3_CAM`

Те же результаты: RGB565 работает, JPEG падает.

## Итог

Камера **физически рабочая**: OV3660 отвечает по SCCB, захват в RGB565/YUV422/GRAYSCALE успешен.

JPEG не работает из-за программной JPEG-компрессии внутри cnadler86 firmware — возможно, не хватает размера буфера или конфигурация OV3660 для JPEG не совместима с этой сборкой MicroPython.

**Рекомендация:** для производства и стриминга JPEG/MJPEG — перейти на ESP-IDF/Arduino camera firmware, который проверенно работает с OV3660 на этой плате (см. `esp32-camera` driver + `BOARD_ESP32S3_GOOUUU` в коде).

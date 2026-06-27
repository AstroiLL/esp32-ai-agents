# Libraries and references — esp-s3-01

Этот файл — чтобы не искать заново документацию и библиотеки для сопровождения платы.

## MicroPython / ESP32-S3

- MicroPython ESP32 quick reference: https://docs.micropython.org/en/latest/esp32/quickref.html
- MicroPython ESP32 firmware downloads: https://micropython.org/download/ESP32_GENERIC_S3/
- MicroPython `machine`: https://docs.micropython.org/en/latest/library/machine.html
- MicroPython `network`: https://docs.micropython.org/en/latest/library/network.html
- MicroPython `uasyncio`: https://docs.micropython.org/en/latest/library/asyncio.html
- MicroPython `neopixel`: https://docs.micropython.org/en/latest/library/neopixel.html
- MicroPython filesystem / `os`: https://docs.micropython.org/en/latest/library/os.html

## MQTT

- MQTT protocol overview: https://mqtt.org/
- Eclipse Mosquitto: https://mosquitto.org/
- Mosquitto Docker image: https://hub.docker.com/_/eclipse-mosquitto
- `umqtt.simple` source/reference: https://github.com/micropython/micropython-lib/tree/master/micropython/umqtt.simple
- Paho MQTT Python client: https://github.com/eclipse-paho/paho.mqtt.python

## Flash / USB tools

- esptool documentation: https://docs.espressif.com/projects/esptool/en/latest/esp32s3/
- mpremote documentation: https://docs.micropython.org/en/latest/reference/mpremote.html
- MicroPython ESP32 tutorial: https://docs.micropython.org/en/latest/esp32/tutorial/intro.html

## Espressif / ESP-IDF на будущее

- ESP-IDF Programming Guide: https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/
- ESP-MQTT component: https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/protocols/mqtt.html
- ESP HTTPS OTA: https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/system/esp_https_ota.html

## Используется в текущем проекте

| Назначение | Библиотека / модуль |
|---|---|
| MQTT на ESP32 | `umqtt.simple` |
| async-loop | `uasyncio` |
| WiFi | `network.WLAN` |
| GPIO/ADC | `machine.Pin`, `machine.ADC` |
| RGB LED | `neopixel.NeoPixel` |
| Server-side MQTT tools | `paho-mqtt` |
| Flash/recovery | `esptool`, `mpremote` |

"""
config.py — конфигурация ESP32-S3 Edge Agent

=== ПЛАТА: ESP32-S3 DevKitC-1 N16R8 ===
  - 16 MB Quad Flash
  - 8 MB Octal PSRAM
  - USB-Serial (CP2102 или native USB)

Менять под каждое устройство при прошивке.
"""

# === Устройство ===
DEVICE_NAME = "esp-s3-01"

# === WiFi ===
WIFI_SSID = "CHANGE_ME"
WIFI_PASS = "CHANGE_ME"

# === MQTT Broker ===
MQTT_HOST = "10.10.10.50"
MQTT_PORT = 1883
MQTT_USER = "CHANGE_ME"
MQTT_PASS = "CHANGE_ME"
MQTT_CLIENT_ID = DEVICE_NAME  # уникальное per-устройство

# === Топики ===
TOPIC_CMD = f"esp32/{DEVICE_NAME}/cmd/incoming"
TOPIC_RESULT = f"esp32/{DEVICE_NAME}/status/result"
TOPIC_TELEMETRY = f"esp32/{DEVICE_NAME}/status/telemetry"
TOPIC_ONLINE = f"esp32/{DEVICE_NAME}/status/online"
TOPIC_OFFLINE = f"esp32/{DEVICE_NAME}/status/offline"
TOPIC_REGISTER = f"esp32/{DEVICE_NAME}/register"

# === Пины (ESP32-S3 DevKitC-1) ===
# Whitelist пинов, разрешённых для управления.
# DevKitC-1 безопасные GPIO (не strapping, не flash, не USB):
#
# Выходы (LED, реле, etc):
#   1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14,
#   21, 38, 39, 40, 41, 42
#
# Входы (кнопки, датчики):
#   1-14, 21, 38-42
#
# ADC (ADC1 channels 0-9 → GPIO 1-10):
#   1, 2, 3, 4, 5, 6, 7, 8, 9, 10
#
# Встроенный RGB LED: GPIO 48 (WS2812)
#
# ИЗБЕГАТЬ (strapping/flash/USB):
#   0 (boot), 19/20 (USB), 26-32 (flash), 33-37 (octal PSRAM),
#   45 (VDD_SPI), 46 (boot mode)

ALLOWED_OUTPUT_PINS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 21, 38, 39, 40, 41, 42, 48]
ALLOWED_INPUT_PINS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 21, 38, 39, 40, 41, 42]
ALLOWED_ADC_PINS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]  # ADC1: GPIO 1-10

# === Телеметрия ===
TELEMETRY_INTERVAL = 60  # секунд

# === Таймауты ===
CMD_TIMEOUT = 5000  # мс на выполнение одной команды
WIFI_TIMEOUT = 10   # секунд на подключение

# === Отладка ===
DEBUG = True

# === WebREPL ===
WEBREPL_PASS = "CHANGE_ME"

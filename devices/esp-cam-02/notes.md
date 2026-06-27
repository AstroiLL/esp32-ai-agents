# esp-cam-02

**Тип:** esp32-s3-cam-goouuu-v13
**Чип:** ESP32-S3
**Создан:** 2026-06-26

## Распиновка

| Пин | Назначение |
|-----|-----------|
| camera | ESP32-S3-CAM v1.3 GOOUUU camera pins reserved / TBD |

## Подключённые датчики

- **Camera:** OV3660
  - SCCB/I2C address: `0x3c`
  - PID registers: `0x300a=0x36`, `0x300b=0x60` → `0x3660`
  - Проверено через MicroPython probe: XCLK `GPIO15`, SIOC/SCL `GPIO5`, SIOD/SDA `GPIO4`.

## История

- 2026-06-26: Создано через provision.py
- 2026-06-26: Прошита через USB-TTL CH340 `/dev/ttyUSB1`, MAC `14:c1:9f:2e:27:dc`, IP `10.10.10.248`; MQTT heartbeat проверен.
- 2026-06-26: Обновлена MicroPython firmware с `v1.26.1 on 2025-09-11` до `v1.28.0 on 2026-04-06` (`ESP32_GENERIC_S3` stable). Код агента перезалит с `devices/esp-cam-02/config.py`, manifest синхронизирован.
- 2026-06-26: На стандартной MicroPython `ESP32_GENERIC_S3` плата запускается, но в boot log есть `PSRAM init failed` — для камеры может понадобиться отдельная проверка firmware/PSRAM.

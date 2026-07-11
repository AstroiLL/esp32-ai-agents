# modules/

Подключаемые модули и периферия для проектов с ESP32 и другими платами.

Каждый модуль — отдельная подпапка с README, схемами, кодом и описанием.

## Список модулей

| Модуль | Описание | Интерфейс |
|--------|----------|-----------|
| [amplifier-i2s](./amplifier-i2s/README.md) | MAX98357A — I2S audio amplifier, 3W Mono | I2S |
| [mic-i2s](./mic-i2s/README.md) | INMP441 — I2S MEMS microphone, omnidirectional, 24-bit | I2S |
| [tft-lcd-2inch](./tft-lcd-2inch/README.md) | 2.0" TFT LCD ST7789 — 240×320, RGB, SPI | SPI |
| [oled-091](./oled-091/README.md) | 0.91" OLED SSD1306/1309 — 128×32, monochrome, I²C | I²C |

---

*Добавляйте новые модули в отдельные подпапки с README и файлами.*

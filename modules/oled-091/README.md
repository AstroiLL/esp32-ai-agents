# 0.91" OLED — 128×32, SSD1306/SSD1309, I²C

![0.91 OLED](./091OLED.png)

## 📋 Характеристики

| Параметр | Значение |
|----------|----------|
| **Диагональ** | 0.91 дюйма |
| **Разрешение** | 128 × 32 пикселя |
| **Тип** | OLED monochrome (белый / голубой / жёлтый) |
| **Контроллер** | SSD1309 (полностью совместим с **SSD1306**) |
| **Интерфейс** | I²C |
| **Пинов** | 4 (GND, VCC, SCL, SDA) |
| **Напряжение** | 3.3 – 5 В |
| **Потребление** | ~10-20 мА (без подсветки — OLED не требует) |
| **Контрастность** | >10000:1 |
| **Рабочая температура** | –40°C … +85°C |

## 🔌 Распиновка

| Пин | Описание | На ESP32-S3 |
|-----|----------|-------------|
| **GND** | Земля | GND |
| **VCC** | Питание 3.3–5 В | 3.3V (или 5V) |
| **SCL** | I²C Clock | GPIO 9 |
| **SDA** | I²C Data | GPIO 8 |

> Адрес I²C по умолчанию: **0x3C** (реже 0x3D)

## 🔌 Подключение к ESP32-S3 (I²C)

```
ESP32-S3          0.91" OLED
─────────        ───────────
GPIO 9    ──────► SCL
GPIO 8    ──────► SDA
3.3V      ──────► VCC
GND       ──────► GND
```

## 💻 Пример кода

### Arduino (ESP32, библиотека Adafruit SSD1306)

```cpp
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 32
#define OLED_RESET    -1  // Нет пина reset
#define I2C_ADDR      0x3C

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

void setup() {
    Serial.begin(115200);

    if (!display.begin(SSD1306_SWITCHCAPVCC, I2C_ADDR)) {
        Serial.println("OLED не найден!");
        while (1);
    }

    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 0);
    display.println("Hello, 0.91 OLED!");
    display.display();

    Serial.println("OLED OK");
}

void loop() {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.printf("Free heap: %d", ESP.getFreeHeap());
    display.setCursor(0, 16);
    display.printf("Uptime: %ds", millis() / 1000);
    display.display();
    delay(1000);
}
```

### MicroPython

```python
from machine import Pin, I2C
import ssd1306
import time

i2c = I2C(0, scl=Pin(9), sda=Pin(8), freq=400000)
print("I2C devices:", [hex(d) for d in i2c.scan()])

display = ssd1306.SSD1306_I2C(128, 32, i2c)

display.text("Hello, 0.91!", 0, 0, 1)
display.text("OLED ready", 0, 16, 1)
display.show()

while True:
    display.fill(0)
    display.text("Free RAM: ?", 0, 0, 1)
    display.text("Uptime...", 0, 16, 1)
    display.show()
    time.sleep(1)
```

## 💡 Особенности

- **SSD1309 vs SSD1306**: SSD1309 — улучшенная версия с большим внутренним буфером (на 4 страницы против 8 у 1306) и более низким потреблением. **Полностью программно совместимы** — все библиотеки для SSD1306 работают с SSD1309.
- **Высота 32px**: в 2 строки (16px каждая) при стандартном шрифте.
- **I²C адрес**: проверьте через сканер — чаще всего 0x3C, но бывает 0x3D.
- **Контраст**: настраивается через `display.ssd1306_command(0x81)` + значение (0–255).

## 📚 Библиотеки

| Библиотека | Ссылка |
|------------|--------|
| **Adafruit SSD1306** | [GitHub — adafruit/Adafruit_SSD1306](https://github.com/adafruit/Adafruit_SSD1306) |
| **U8g2** (универсальная) | [GitHub — olikraus/u8g2](https://github.com/olikraus/u8g2) |
| **MicroPython ssd1306** | Встроена в MicroPython (`from machine import I2C; import ssd1306`) |

---

*Добавлено из Obsidian: `2.Areas/Electronic/0.91 OLED.md`*

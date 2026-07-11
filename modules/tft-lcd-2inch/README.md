# 2.0" TFT LCD — ST7789 (240×320, SPI)

![2" TFT LCD](./2_TFT_LCD.png)

## 📋 Характеристики

| Параметр | Значение |
|----------|----------|
| **Диагональ** | 2.0 дюйма |
| **Разрешение** | 240 × 320 пикселей |
| **Тип матрицы** | TFT LCD с LED подсветкой (IPS-like) |
| **Контроллер** | ST7789 |
| **Цветопередача** | 262K цветов (RGB 6-6-6 / RGB 5-6-5) |
| **Интерфейс** | 4-wire SPI / 8-bit параллельный |
| **Пинов** | 8 |
| **Напряжение** | 2.8 – 3.3 В (логика совместима с 5В через level shifter) |
| **Потребление** | ~150-200 мА (с подсветкой) |
| **Углы обзора** | 57° (H/V) |
| **Рабочая температура** | –20°C … +70°C |
| **Размер модуля** | 37.5 × 58 × 6.5 мм |
| **Вес** | ~17 г |

## 🔌 Распиновка (8-pin)

| Пин | Название | Описание | На ESP32-S3 |
|-----|----------|----------|-------------|
| 1 | **GND** | Земля | GND |
| 2 | **VCC** | Питание 2.8–3.3 В | 3.3V |
| 3 | **SCL** | SPI Clock (SCK) | GPIO 36 |
| 4 | **SDA** | SPI Data (MOSI) | GPIO 35 |
| 5 | **RES** | Reset | GPIO 37 |
| 6 | **DC** | Data / Command | GPIO 38 |
| 7 | **CS** | Chip Select | GPIO 39 |
| 8 | **BL** | Backlight (PWM) | GPIO 40 (PWM) |

> ⚠ Рекомендуемые пины для ESP32-S3 через библиотеку TFT_eSPI. Можно менять.

## 🔌 Подключение к ESP32-S3 (SPI)

```
ESP32-S3          2" TFT LCD (ST7789)
─────────        ────────────────────
GPIO 36   ──────► SCL (SPI Clock)
GPIO 35   ──────► SDA (SPI MOSI)
GPIO 37   ──────► RES (Reset)
GPIO 38   ──────► DC (Data/Command)
GPIO 39   ──────► CS (Chip Select)
GPIO 40   ──────► BL (Backlight, PWM ~1000Hz)
3.3V      ──────► VCC
GND       ──────► GND
```

## 💻 Настройка TFT_eSPI (Arduino / PlatformIO)

Рекомендуемая библиотека — **TFT_eSPI** (Bodmer). Она быстрее всех альтернатив.

### platformio.ini

```ini
[env:esp32-s3]
platform = espressif32
board = esp32-s3-devkitc-1
framework = arduino
lib_deps = bodmer/TFT_eSPI@^2.5.43
```

### User_Setup.h (TFT_eSPI)

Создать файл `User_Setup.h` в папке `.pio/libdeps/…/TFT_eSPI/` или через `build_flags`:

```ini
build_flags =
    -D TFT_CS=39
    -D TFT_DC=38
    -D TFT_RST=37
    -D TFT_MOSI=35
    -D TFT_SCLK=36
    -D TFT_BL=40
    -D TFT_BACKLIGHT_ON=1
    -D TFT_WIDTH=240
    -D TFT_HEIGHT=320
    -D ST7789_DRIVER=1
    -D TFT_INVERSION_ON=1
    -D SPI_FREQUENCY=40000000
```

Либо скопировать `User_Setup.h` из `libraries/TFT_eSPI` и отредактировать.

### Пример кода (Arduino)

```cpp
#include <TFT_eSPI.h>

TFT_eSPI tft = TFT_eSPI();

void setup() {
    tft.init();
    tft.setRotation(3);            // 0–3: ориентация
    tft.fillScreen(TFT_BLACK);
    tft.setTextColor(TFT_WHITE, TFT_BLACK);
    tft.drawString("Hello, ESP32!", 10, 10, 4);

    // Рисуем круг
    tft.fillCircle(120, 160, 50, TFT_BLUE);
}

void loop() {
    // Показываем данные с датчиков
    static int counter = 0;
    tft.fillRect(10, 50, 200, 30, TFT_BLACK);
    tft.drawNumber(counter++, 10, 50, 2);
    delay(500);
}
```

## 💻 Пример для MicroPython

Драйвер ST7789 для MicroPython доступен через `mip`:

```python
import network
import time

# Установка библиотеки (однократно)
# import mip
# mip.install("github:peterhinch/micropython-nano-gui")

from machine import Pin, SPI
import st7789

spi = SPI(2, baudrate=40000000, sck=Pin(36), mosi=Pin(35))
tft = st7789.ST7789(
    spi,
    240, 320,
    reset=Pin(37, Pin.OUT),
    dc=Pin(38, Pin.OUT),
    cs=Pin(39, Pin.OUT),
    backlight=Pin(40, Pin.OUT),
    rotation=3,
)

tft.init()
tft.fill(st7789.BLACK)
tft.text("Hello, ESP32!", 10, 10, st7789.WHITE)
tft.fill_circle(120, 160, 50, st7789.BLUE)
```

## 📚 Библиотеки

| Библиотека | Ссылка | Особенности |
|------------|--------|-------------|
| **TFT_eSPI** | [GitHub — Bodmer/TFT_eSPI](https://github.com/Bodmer/TFT_eSPI) | Самая быстрая, оптимизирована под ESP32, SPI DMA |
| **Adafruit GFX + ST7789** | [GitHub — adafruit](https://github.com/adafruit/Adafruit-ST7735-Library) | Универсальная, много примеров |
| **LVGL** | [lvgl.io](https://lvgl.io) | GUI-фреймворк с кнопками, полями, анимациями |
| **MicroPython st7789** | [PyPI / micropython-st7789](https://github.com/russhughes/st7789_mpy) | Для MicroPython, быстро |

## 💡 Советы

- **Яркость подсветки**: используйте PWM на пине BL (`ledcSetup` / `ledcWrite` для ESP32)
- **Энергосбережение**: отключайте подсветку в режиме ожидания — это главный потребитель
- **SPI частота**: для ESP32-S3 можно ставить 40–80 MHz с DMA
- **5V системы**: обязательно используйте **level shifter** (преобразователь уровней 3.3↔5В)

---

*Добавлено из Obsidian: `2.Areas/Electronic/2inch TFT LCD.md`*

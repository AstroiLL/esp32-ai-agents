# MAX98357A — I2S Audio Amplifier Module

![MAX98357A](./MAX98357A.png)

## 📋 Характеристики

| Параметр | Значение |
|----------|----------|
| **Чип** | MAX98357A |
| **Интерфейс** | I2S (PCM / Left-Justified) |
| **Каналы** | Mono |
| **Выходная мощность** | 3 Вт (на 4Ω / 8Ω) |
| **Нагрузка** | 4–8 Ом |
| **Напряжение питания** | 2.5 – 5.5 В |
| **Усиление** | 9 dB (фиксированное) |
| **DAC** | Встроенный 16/24/32-бит |

## 🔌 Распиновка

| Пин | Описание | Куда на ESP32-S3 |
|-----|----------|-----------------|
| **VIN** | Питание 2.5–5.5 В | 3.3 В или 5 В |
| **GND** | Земля | GND |
| **BCLK** | I2S Bit Clock | GPIO 12 (I2S_BCLK) |
| **LRC** | Left/Right Clock (WS) | GPIO 13 (I2S_WS) |
| **DIN** | I2S Data In | GPIO 11 (I2S_DOUT) |
| **GAIN** | Усиление (опционально) | GND = 9dB, VIN = 15dB |

> ⚡ MAX98357A питается от **3.3 В** (логика) и может работать от **5 В** (для большей громкости на нагрузке 4Ω).

## 🔌 Подключение к ESP32-S3 (I2S)

```
ESP32-S3           MAX98357A
─────────          ─────────
GPIO 12  ──────►   BCLK
GPIO 13  ──────►   LRC (WS)
GPIO 11  ──────►   DIN
3.3V     ──────►   VIN
GND      ──────►   GND
```

Динамик (4Ω / 8Ω) — на OUT+ / OUT- на плате (обычно разъём 2-pin или клеммник).

## 💻 Пример кода

### Arduino (ESP32-S3, I2S)

```cpp
#include <driver/i2s.h>
#include <esp_log.h>

#define I2S_BCLK  12
#define I2S_WS    13
#define I2S_DOUT  11
#define SAMPLE_RATE 16000

#define I2S_PORT I2S_NUM_0

void setup() {
    Serial.begin(115200);

    i2s_config_t i2s_config = {
        .mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX),
        .sample_rate = SAMPLE_RATE,
        .bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT,
        .channel_format = I2S_CHANNEL_FMT_ONLY_LEFT,
        .communication_format = I2S_COMM_FORMAT_STAND_I2S,
        .intr_alloc_flags = ESP_INTR_FLAG_LEVEL1,
        .dma_buf_count = 8,
        .dma_buf_len = 256,
    };

    i2s_pin_config_t pin_config = {
        .bck_io_num = I2S_BCLK,
        .ws_io_num = I2S_WS,
        .data_out_num = I2S_DOUT,
        .data_in_num = I2S_PIN_NO_CHANGE,
    };

    i2s_driver_install(I2S_PORT, &i2s_config, 0, NULL);
    i2s_set_pin(I2S_PORT, &pin_config);

    Serial.println("I2S MAX98357A готов!");
}

void loop() {
    // Генерация синусоиды 440 Гц
    int16_t samples[256];
    static float phase = 0;
    for (int i = 0; i < 256; i++) {
        samples[i] = (int16_t)(sin(phase) * 20000);
        phase += 2 * M_PI * 440.0 / SAMPLE_RATE;
        if (phase > 2 * M_PI) phase -= 2 * M_PI;
    }

    size_t bytes_written;
    i2s_write(I2S_PORT, samples, sizeof(samples), &bytes_written, portMAX_DELAY);

    delay(10);
}
```

### MicroPython (ESP32-S3)

```python
from machine import Pin, I2S
import math
import time

# Настройка I2S (выход на MAX98357A)
audio = I2S(
    0,
    sck=Pin(12),    # BCLK
    ws=Pin(13),     # LRC/WS
    sd=Pin(11),     # DIN
    mode=I2S.TX,
    bits=16,
    format=I2S.MONO,
    rate=16000,
    ibuf=4096,
)

# Генерация синусоиды 440 Гц
buf = bytearray(256)
for i in range(128):
    val = int(math.sin(2 * math.pi * 440 * i / 16000) * 20000)
    buf[i * 2] = val & 0xFF
    buf[i * 2 + 1] = (val >> 8) & 0xFF

while True:
    audio.write(buf)
    time.sleep(0.01)
```

## 📚 Источники

- [MAX98357A Datasheet (Analog Devices)](https://www.analog.com/en/products/max98357a.html)
- [ESP-IDF I2S Driver Documentation](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/i2s.html)
- [MicroPython I2S Class](https://docs.micropython.org/en/latest/library/machine.I2S.html)

---

*Добавлено из Obsidian: `2.Areas/Electronic/Amplifier I2S.md`*

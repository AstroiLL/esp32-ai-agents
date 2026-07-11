# INMP441 — I2S MEMS Microphone Module

![INMP441 Mic](./Mic.png)

## 📋 Характеристики

| Параметр | Значение |
|----------|----------|
| **Чип** | INMP441 (MEMS, omnidirectional, bottom port) |
| **Интерфейс** | I2S (24-bit, stereo / mono) |
| **Сигнал/шум (SNR)** | 61 дБА |
| **Чувствительность** | –26 dBFS (1 kHz, 94 dB SPL) |
| **Частотный диапазон** | 60 Гц – 15 кГц |
| **Потребление** | 1.4 мА (тип.) |
| **PSR (Power Supply Rejection)** | –75 dBFS |
| **Напряжение питания** | 1.8 – 3.3 В |
| **Формат данных** | 24-bit I2S |

## 🔌 Распиновка

| Пин | Описание | Куда на ESP32-S3 |
|-----|----------|-----------------|
| **SCK** | I2S Bit Clock (BCLK) | GPIO 14 |
| **SD** | I2S Data Out (DOUT) | GPIO 32 |
| **WS** | I2S Word Select (LRC) | GPIO 15 |
| **L/R** | Левый/Правый канал | **GND** — левый канал / **VDD** — правый |
| **VDD** | Питание 1.8–3.3 В | 3.3 В |
| **GND** | Земля | GND |

> ⚠ **L/R пин**: Если притянуть к GND — микрофон передаёт звук на **левый** канал I2S-фрейма. Если к VDD — на **правый**. Обычно ставят GND.

## 🔌 Подключение к ESP32-S3 (I2S)

```
ESP32-S3           INMP441
─────────          ────────
GPIO 14   ──────►  SCK (BCLK)
GPIO 15   ──────►  WS (LRC)
GPIO 32   ◄──────  SD (DOUT)
3.3V      ──────►  VDD
GND       ──────►  GND
GND       ──────►  L/R (левый канал)
```

## 💻 Пример кода

### Arduino (ESP32-S3, I2S — запись с микрофона)

```cpp
#include <driver/i2s.h>
#include <esp_log.h>

#define I2S_BCLK  14
#define I2S_WS    15
#define I2S_DIN   32    // Data IN от микрофона
#define SAMPLE_RATE 16000
#define I2S_PORT I2S_NUM_0

void setup() {
    Serial.begin(115200);

    i2s_config_t i2s_config = {
        .mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_RX),
        .sample_rate = SAMPLE_RATE,
        .bits_per_sample = I2S_BITS_PER_SAMPLE_24BIT,
        .channel_format = I2S_CHANNEL_FMT_ONLY_LEFT,
        .communication_format = I2S_COMM_FORMAT_STAND_I2S,
        .intr_alloc_flags = ESP_INTR_FLAG_LEVEL1,
        .dma_buf_count = 8,
        .dma_buf_len = 256,
    };

    i2s_pin_config_t pin_config = {
        .bck_io_num = I2S_BCLK,
        .ws_io_num = I2S_WS,
        .data_out_num = I2S_PIN_NO_CHANGE,
        .data_in_num = I2S_DIN,
    };

    i2s_driver_install(I2S_PORT, &i2s_config, 0, NULL);
    i2s_set_pin(I2S_PORT, &pin_config);

    Serial.println("I2S INMP441 готов!");
}

void loop() {
    int32_t samples[64];
    size_t bytes_read;

    i2s_read(I2S_PORT, samples, sizeof(samples), &bytes_read, portMAX_DELAY);

    int samples_count = bytes_read / sizeof(int32_t);
    int32_t avg = 0;
    for (int i = 0; i < samples_count; i++) {
        avg += abs(samples[i]);
    }
    avg /= samples_count;

    // Вывод уровня громкости
    for (int i = 0; i < avg / 100000; i++) {
        Serial.print("█");
    }
    Serial.printf("  %d\n", avg);
    delay(50);
}
```

### MicroPython (ESP32-S3)

```python
from machine import Pin, I2S
import time

# Настройка I2S (вход с микрофона)
mic = I2S(
    0,
    sck=Pin(14),     # BCLK
    ws=Pin(15),      # LRC/WS
    sd=Pin(32),      # SD (Data In от микрофона)
    mode=I2S.RX,
    bits=24,
    format=I2S.MONO,
    rate=16000,
    ibuf=4096,
)

buf = bytearray(1024)

while True:
    n = mic.readinto(buf)
    if n > 0:
        # Простейший индикатор громкости
        vol = sum(abs(buf[i] - 128) for i in range(n)) // n
        print("█" * (vol // 10) + f"  {vol}")
    time.sleep(0.05)
```

## 🔗 Совместное использование с MAX98357A (I2S Loopback)

INMP441 и MAX98357A можно подключить к одному I2S-порту для audio loopback:

| Пин | INMP441 | MAX98357A |
|-----|---------|-----------|
| BCLK | SCK (GPIO 14) | BCLK (GPIO 12) |
| LRC | WS (GPIO 15) | LRC (GPIO 13) |
| DATA | SD → GPIO 32 | DIN ← GPIO 11 |

В этом случае ESP32 может читать аудио с INMP441 и выводить его на MAX98357A.

## 📚 Источники

- [INMP441 Datasheet (TDK InvenSense)](https://invensense.tdk.com/products/inmp441/)
- [ESP-IDF I2S Driver](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/i2s.html)
- [MicroPython I2S Class](https://docs.micropython.org/en/latest/library/machine.I2S.html)

---

*Добавлено из Obsidian: `2.Areas/Electronic/Mic I2S.md`*

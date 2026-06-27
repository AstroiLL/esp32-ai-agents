# K230 — Kendryte RISC-V AI Camera SoC

## Обзор

K230 — новейший SoC от Canaan (NASDAQ: CAN), серия Kendryte® AIoT чипов.
Мульти-гетерогенная архитектура с двумя RISC-V ядрами C908 + KPU (нейропроцессор).
Предназначен для edge-AI камер: умные замки, камеры безопасности, дроны,
роботы, smart home, 3D-структурированный свет.

Главное преимущество перед ESP32-S3: **встроенный NPU (KPU)** для инференса нейросетей
на борту + аппаратное видео H.264/H.265 + полноценный Linux + CanMV (MicroPython).

## Спецификации

### CPU
| Ядро | Архитектура | Частота | Назначение |
|------|-------------|---------|------------|
| CPU 1 | 64-bit RISC-V C908 | 1.6 GHz | RTOS (real-time), Vector 1.0, FPU |
| CPU 0 | 64-bit RISC-V C908 | 800 MHz | Linux, 64GCB |

### KPU (Neural Processor)
- **TOPS:** ~1 TOPS @ INT8 (официально)
- INT8 / INT16 точность
- Weight sparse compression
- **Производительность типовых сетей (INT8):**
  - ResNet-50: ≥85 fps
  - MobileNet-v2: ≥670 fps
  - YOLOv5s: ≥38 fps
- Поддержка фреймворков: **TVM / TensorFlow / PyTorch / ONNX / PaddlePaddle**
- 100+ ONNX операторов (Conv, BatchNorm, Pooling, LSTM, MatMul, Resize, Transpose, Softmax и др.)
- Квантование с потерями <1%
- Инструменты: nncase + AI Cube (квантование + профилирование)

### Память
- DRAM: DDR3L / LPDDR3 / LPDDR4, 16/32-bit
- Частота: DDR3L@1600 / LPDDR3@2133 / LPDDR4@2667 Mbps
- **Максимум: до 2 GB**
- SIP: **128MB 16-bit LPDDR4@3200Mbps** (встроена в корпус на некоторых версиях)
- SRAM: 2MB + 2MB (по умолчанию для KPU)

### Камера / Video Input
- **3 × MIPI CSI**
- Конфигурации: (1×4-lane + 1×2-lane) или 3×2-lane
- ISP: до **8 MP @30fps**
- Функции ISP: 3A, 2DNR, 3DNR, WDR, HDR, Local Tone Mapping
- Sharpen, BLS, LSC, Dewarping
- RGB-IR 4×4 pattern

### Video Codec
| Операция | Формат | Макс. производительность |
|----------|--------|-------------------------|
| **Encode** | H.264 BP/MP/HP, H.265 MP, JPEG/MJPEG | **8MP @20fps** |
| **Decode** | H.264 BP/MP/HP, H.265 MP, JPEG/MJPEG | **8MP @40fps** |
- CBR / VBR / CQP / ROI encoding

### Video Output
- 1 × MIPI DSI, 1×4-lane или 1×2-lane
- Разрешение: до 2MP @60fps

### GPU
- 2.5D GPU с Tessellation Engine
- VGlite драйвер для векторной графики
- Rotation, scaling, translation, format conversion
- Blending, compression

### DPU (Depth Processing)
- 3D structured light depth calculation
- Операторы: Img_check, LCN, SAD, Post_proc, Align, Disptodepth
- Макс. разрешение: 1920×1080 (landscape), 1080×1440 (portrait)
- Производительность: 1280×800@30fps

### Периферия
**Низкоскоростные:**
- 5 × UART, 5 × I2C, 6 × PWM
- GPIO: 64 + 8 PMU GPIO (обычная версия) / 50 + 6 PMU GPIO (SIP)
- WDT, RTC, Timer

**Высокоскоростные:**
- 2 × USB 2.0 OTG
- 2 × SDxC: SD 3.01, eMMC 5.0
- 3 × SPI: 1 × OSPI + 2 × QSPI

### Аудио
- 2 × DAC: 8-192 kHz
- 2 × ADC: 8-192 kHz
- ALC (Automatic Level Control)
- До 8 × PDM DMIC inputs
- I2S: 2×2 expansion

### Безопасность
- PUF (Physical Unclonable Function)
- OTP, TRNG
- AES, SHA, RSA, SM2/3/4, ECC

### PMU / Питание
- Deep sleep: **≤20 μW** (ультранизкое потребление)
- RTC на 32 kHz
- Детекция длинного/короткого нажатия
- IO edge/level detection for interrupts
- 512-bit system log при выключении

### Прочее
- Деcompression: ≥400 MB/s, GZIP
- 4096-point FFT/IFFT
- Fastboot: **первый кадр ≤400 ms**
- Рабочая температура: -40 ~ +85°C
- Корпус: BGA, 0.65mm pitch
  - 13×13mm (обычный)
  - 11×11mm (SIP 128MB LPDDR4)

## Доступные платы

### K230 DEMO BOARD (Canaan)
- Полноценная плата для разработки от Canaan
- Чип: K230-USIP (SIP, 128MB LPDDR4 встроена)
- Внешняя LPDDR3: 4Gbit, 32-bit
- eMMC: 4GB Samsung KLM4G1FETE-B041
- OSPI NOR flash: 256Mbit GD25LX256E
- Камера в комплекте: **IMX335 (5MP, MIPI CSI)**
- Экран: MIPI DSI touch
- WiFi sub-card (опционально)
- USB Type-C × 2 (питание + OTG/данные)
- Ethernet через Type-C адаптер
- Аудио: наушники 3.5mm + микрофон
- Boot: DIP-переключатель (4 режима: NOR flash / SD / eMMC / SPI NAND)
- Питание: DC 5V 2A

### CanMV K230 (MuseLab / Canaan)
- Готовая dev-плата для CanMV MicroPython
- Доступна на Aliexpress, Taobao
- Цена: ~$20-35 (в зависимости от комплектации)

### K230D-Zero
- Ультрабюджетная плата
- Цена: ~$10-15

### Сторонние платы
- **Banana Pi BPI-K230** — полноценная плата с Ethernet, WiFi, HDMI
- **LILYGO T-K230** — компактная плата с камерой (аналог ESP32-CAM)

## Питание

## Софт / SDK

### CanMV (MicroPython + OpenMV)
- **Рекомендуемый способ** для быстрого старта
- MicroPython с биндингами для камеры, KPU, GPIO, I2C, SPI и т.д.
- OpenMV-совместимый API для камеры
- Загрузка: запись образа на SD-карту
- Ссылка: https://github.com/kendryte/canmv_k230

### K230 SDK (Linux + RTOS)
- Основной SDK: https://github.com/kendryte/k230_sdk
- Linux + RT-Smart dual-OS
- Полный набор tools/bsp/drivers

### K230 Linux SDK
- Чистый Linux образ: https://github.com/kendryte/k230_linux_sdk
- Buildroot-based

### nncase
- Компилятор нейросетей для Kendryte NPU
- https://github.com/kendryte/nncase
- ★891 звезда
- Поддержка: TVM / TensorFlow / PyTorch / ONNX → KPU

## Сравнение с ESP32-S3

| Характеристика | ESP32-S3 | K230 |
|---------------|----------|------|
| CPU | 2× Xtensa LX7 @240MHz | 2× RISC-V C908 @1.6GHz + 800MHz |
| NPU | Нет (только CPU) | **KPU INT8/INT16** |
| AI производительность | — | ResNet-50: 85fps, YOLOv5s: 38fps |
| Camera interface | 1× MIPI CSI (8-bit DVP) | **3× MIPI CSI** (4-lane) |
| ISP | Нет (только raw capture) | **Полноценный ISP** (3A, WDR, HDR, DNR) |
| Video encode | Через CPU (медленно) | **H.264/H.265/JPEG HW** 8MP@20fps |
| Video decode | Через CPU | **H.264/H.265/JPEG HW** 8MP@40fps |
| GPU | Нет | **2.5D GPU** |
| PSRAM | 8MB (Octal) | **до 2GB DDR/LPDDR** |
| OS | MicroPython / Arduino | **Linux + RTOS + CanMV MicroPython** |
| USB | 1× USB OTG | **2× USB 2.0 OTG** |
| Ethernet | Нет | Через адаптер Type-C |
| WiFi | Встроенный | Внешний модуль |
| Цена | ~$5-10 | ~$10-20+ |
| Edge AI | ❌ | ✅ Нативное |

**Вывод:** K230 — APU (Application Processor Unit) уровня Raspberry Pi + NPU,
а ESP32-S3 — microcontroller с WiFi. Для задач камеры + AI (face detection,
object detection, tracking) K230 на **2-3 порядка мощнее**.

## Ресурсы

- GitHub: https://github.com/kendryte
- K230 SDK: https://github.com/kendryte/k230_sdk
- K230 Docs: https://github.com/kendryte/k230_docs
- CanMV K230: https://github.com/kendryte/canmv_k230
- nncase: https://github.com/kendryte/nncase
- Canaan: https://www.kendryte.com
- Canaan ресурсы (прошивки): https://www.kendryte.com/resource

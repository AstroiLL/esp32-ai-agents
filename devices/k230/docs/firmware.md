# Firmware — K230

## Варианты прошивок

### 1. CanMV (MicroPython + OpenMV) ✅ **Рекомендуется**
- Микропитон с биндингами камеры, KPU, GPIO
- OpenMV-совместимый API (sensor, image, etc.)
- Загрузка: запись .img.gz на SD-карту (dd / balenaEtcher)
- Загрузка с SD (не требует внутренней прошивки)

### 2. K230 SDK (Linux + RT-Smart)
- Полноценный Linux на CPU0 + RTOS на CPU1
- Больше возможностей, сложнее настройка
- Для продакшена / сложных сценариев

### 3. RTOS-only
- Только RTOS (без Linux)
- Меньше возможностей, быстрее загрузка

## Установка CanMV MicroPython

1. Скачать образ: кendryte.com/resource → K230 → Images → `*_micropython_*.img.gz`
2. Распаковать: `gunzip *.img.gz`
3. Записать на SD-карту: `sudo dd if=<image>.img of=/dev/sdX bs=4M status=progress`
4. Вставить SD-карту в плату
5. Поставить DIP-переключатели в режим загрузки с SD
6. Подать питание

## Прошивка (альтернатива)

Инструменты:
- [k230_burning_tool](https://github.com/kendryte/k230_burning_tool) — GUI
- [k230_flash](https://github.com/kendryte/k230_flash) — CLI

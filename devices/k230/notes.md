# k230

**Тип:** k230 (Kendryte K230 RISC-V AI SoC)
**Чип:** Canaan Kendryte K230 (dual C908 + KPU)
**Создан:** 2026-06-27
**Статус:** исследование, плата не получена

## Спецификация (кратко)

- 2× RISC-V C908: 1.6 GHz (RTOS) + 800 MHz (Linux)
- KPU: INT8/INT16, ResNet50 ≥85fps, YOLOv5s ≥38fps
- 3× MIPI CSI, ISP до 8MP@30fps
- H.264/H.265 encode 8MP@20fps, decode 8MP@40fps
- До 2GB DDR3L/LPDDR4
- CanMV MicroPython / Linux / RTOS
- Deep sleep ≤20μW

## Ключевые репозитории

- canmv_k230 — MicroPython + OpenMV (★98)
- k230_sdk — Linux + RTOS SDK (★266)
- k230_docs — документация (★135)
- nncase — нейросетевой компилятор (★891)

## Плата

- Модель: K230 DEMO BOARD / CanMV K230
- Камера в комплекте: IMX335 (5MP, MIPI CSI)
- Память: 128MB SIP LPDDR4 + внешняя LPDDR3 4Gbit + eMMC 4GB
- Питание: 5V DC
- Загрузка: SD-карта / NOR flash / eMMC (выбор DIP-переключателем)

## TODO

- [ ] Получить плату
- [ ] Записать CanMV MicroPython образ на SD
- [ ] Подключить UART/USB, проверить REPL
- [ ] Заполнить pinout.md
- [ ] Протестировать камеру (IMX335 / другая)
- [ ] Настроить MQTT / связь с сервером

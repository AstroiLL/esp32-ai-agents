"""
skills/rgb.py — управление встроенным RGB LED (WS2812, GPIO 48)
"""

from machine import Pin
import neopixel
import uasyncio as asyncio
import config

# GPIO 48 — встроенный RGB LED на ESP32-S3 DevKitC-1
NP = neopixel.NeoPixel(Pin(48), 1)

# Флаг работы анимации
_rainbow_running = False


def set_led_color(args):
    """Установить цвет RGB LED."""
    r = args.get("r", 0)
    g = args.get("g", 0)
    b = args.get("b", 0)

    if not all(0 <= v <= 255 for v in (r, g, b)):
        return {"ok": False, "error": "r, g, b must be 0-255"}

    NP[0] = (r, g, b)
    NP.write()
    return {"ok": True, "result": {"r": r, "g": g, "b": b}}


def get_led_color(args):
    """Получить текущий цвет."""
    r, g, b = NP[0]
    return {"ok": True, "result": {"r": r, "g": g, "b": b}}


def led_off(args):
    """Выключить LED."""
    NP[0] = (0, 0, 0)
    NP.write()
    return {"ok": True, "result": {"off": True}}


def stop_rainbow(args):
    """Остановить анимацию радуги."""
    global _rainbow_running
    _rainbow_running = False
    return {"ok": True, "result": {"rainbow": "stopped"}}


async def _rainbow_task(duration_s=10, brightness=0.3):
    """
    Плавный перебор цветов: красный → радуга → синий → радуга → красный.
    Полный цикл: 10 сек туда + 10 сек обратно = 20 сек.
    """
    global _rainbow_running
    _rainbow_running = True

    # HSV → RGB
    def hsv_to_rgb(h, s, v):
        # h: 0-360, s: 0-1, v: 0-1
        c = v * s
        x = c * (1 - abs((h / 60.0) % 2 - 1))
        m = v - c
        if h < 60:
            r, g, b = c, x, 0
        elif h < 120:
            r, g, b = x, c, 0
        elif h < 180:
            r, g, b = 0, c, x
        elif h < 240:
            r, g, b = 0, x, c
        elif h < 300:
            r, g, b = x, 0, c
        else:
            r, g, b = c, 0, x
        return int((r + m) * 255), int((g + m) * 255), int((b + m) * 255)

    # Красный = hue 0, Синий = hue 240
    # Туда: 0 → 240 за 30 сек (через оранжевый, жёлтый, зелёный, голубой)
    # Обратно: 240 → 0 за 30 сек (через фиолетовый, пурпурный, розовый)
    # Плавность: 60 шагов на каждые 30 сек = шаг каждые 500мс

    steps = 120  # шагов на каждый полуцикл
    delay = duration_s * 1000 // steps  # мс на шаг

    while _rainbow_running:
        # Туда: 0 → 240
        for i in range(steps + 1):
            if not _rainbow_running:
                break
            hue = int(i * 240 / steps)
            r, g, b = hsv_to_rgb(hue, 1.0, brightness)
            NP[0] = (r, g, b)
            NP.write()
            await asyncio.sleep_ms(delay)

        # Обратно: 240 → 0 (через 360 → 300 → 240... нет, просто реверс)
        for i in range(steps + 1):
            if not _rainbow_running:
                break
            hue = int(240 - i * 240 / steps)
            r, g, b = hsv_to_rgb(hue, 1.0, brightness)
            NP[0] = (r, g, b)
            NP.write()
            await asyncio.sleep_ms(delay)


def rainbow(args):
    """Запустить анимацию радуги. Красный→синий за 30с, синий→красный за 30с."""
    duration = args.get("duration", 30)  # секунд на каждый полуцикл
    brightness = args.get("brightness", 0.3)  # 0.0-1.0, не слепить глаза

    if _rainbow_running:
        return {"ok": False, "error": "Rainbow already running. Send stop_rainbow first."}

    loop = asyncio.get_event_loop()
    loop.create_task(_rainbow_task(duration, brightness))
    return {"ok": True, "result": {"rainbow": "started", "duration_s": duration, "brightness": brightness}}

"""
skills/gpio.py — скиллы работы с GPIO
"""

from machine import Pin, ADC
import config

_pin_cache = {}


def _get_pin(num, mode):
    """Получить Pin из кэша или создать."""
    key = (num, mode)
    if key not in _pin_cache:
        p = Pin(num, mode)
        _pin_cache[key] = p
    return _pin_cache[key]


def pin_set(args):
    """Установить GPIO в 0 или 1."""
    pin = args.get("pin")
    value = args.get("value")

    if pin is None or value is None:
        return {"ok": False, "error": "Missing 'pin' or 'value'"}
    if pin not in config.ALLOWED_OUTPUT_PINS:
        return {"ok": False, "error": f"Pin {pin} not in allowed output pins"}
    if value not in (0, 1):
        return {"ok": False, "error": "Value must be 0 or 1"}

    p = _get_pin(pin, Pin.OUT)
    p.value(value)
    return {"ok": True, "result": {"pin": pin, "value": value}}


def pin_get(args):
    """Считать GPIO."""
    pin = args.get("pin")

    if pin is None:
        return {"ok": False, "error": "Missing 'pin'"}
    if pin not in config.ALLOWED_INPUT_PINS:
        return {"ok": False, "error": f"Pin {pin} not in allowed input pins"}

    p = _get_pin(pin, Pin.IN)
    val = p.value()
    return {"ok": True, "result": {"pin": pin, "value": val}}


def adc_read(args):
    """Прочитать ADC (милливольты)."""
    pin = args.get("pin")

    if pin is None:
        return {"ok": False, "error": "Missing 'pin'"}
    if pin not in config.ALLOWED_ADC_PINS:
        return {"ok": False, "error": f"Pin {pin} not in allowed ADC pins"}

    # ADC always needs Pin object on ESP32-S3
    from machine import Pin as _Pin
    adc = ADC(_Pin(pin))
    adc.atten(ADC.ATTN_11DB)  # 0-3.3V

    # read_uv may not exist on older firmware; fallback to read()
    try:
        mv = adc.read_uv() // 1000  # микровольты → милливольты
    except AttributeError:
        raw = adc.read()  # 0-4095
        mv = raw * 3300 // 4095  # approx millivolts

    return {"ok": True, "result": {"pin": pin, "mv": mv}}

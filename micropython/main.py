"""
main.py — точка входа ESP32 Edge Agent
Загружается автоматически при старте MicroPython.
"""

import agent
import uasyncio
from skills import rgb

async def _start_rainbow():
    """Запуск радуги через 3 сек после старта агента."""
    await uasyncio.sleep(3)
    rgb.rainbow({"duration": 10, "brightness": 0.3})

if __name__ == "__main__":
    # Запускаем радугу после старта агента
    loop = uasyncio.get_event_loop()
    loop.create_task(_start_rainbow())
    agent.run()

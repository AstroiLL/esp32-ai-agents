# boot.py — выполняется при каждой загрузке
# Запускает WebREPL для WiFi-доступа (OTA обновления без USB)

import config
webrepl_pass = getattr(config, 'WEBREPL_PASS', 'esp32')

import webrepl
webrepl.start(password=webrepl_pass)

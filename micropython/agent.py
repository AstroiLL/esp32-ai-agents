"""
agent.py — основной цикл ESP32 Edge Agent

Подключается к WiFi → MQTT → слушает команды → выполняет скиллы → отвечает.
Запускается из main.py.
"""

import uasyncio as asyncio
import json
import time
import gc
import network
from machine import reset

import config
from skills import SKILLS

# --- MQTT-клиент (встроенный umqtt.simple, обёрнутый в async) ---

class SimpleMQTTClient:
    """Минимальный async MQTT-обёртка над umqtt.simple."""

    def __init__(self, client_id, host, port=1883, user=None, password=None):
        from umqtt.simple import MQTTClient
        self._client = MQTTClient(
            client_id, host, port,
            user=user, password=password,
            keepalive=60,
        )
        self._connected = False

    async def connect(self):
        """Подключиться к брокеру."""
        # umqtt не async, но быстрый
        try:
            self._client.set_callback(self._on_msg)
            self._client.set_last_will(
                config.TOPIC_OFFLINE,
                json.dumps({"device": config.DEVICE_NAME, "status": "offline"}),
                True  # retained
            )
            self._client.connect()
            self._client.subscribe(config.TOPIC_CMD)
            self._connected = True
            # Публикуем online
            self._client.publish(
                config.TOPIC_ONLINE,
                json.dumps({"device": config.DEVICE_NAME, "status": "online"}),
                retain=True
            )
            # Отправляем регистрацию
            try:
                import skills.registry as reg
                info = reg.get_device_info()
                self._client.publish(
                    config.TOPIC_REGISTER,
                    json.dumps(info),
                    retain=True
                )
                print(f"[MQTT] Registered as {config.DEVICE_NAME}")
            except Exception as e:
                print(f"[MQTT] Register failed: {e}")
            print(f"[MQTT] Connected to {config.MQTT_HOST}, subscribed {config.TOPIC_CMD}")
        except Exception as e:
            print(f"[MQTT] Connect failed: {e}")
            self._connected = False
            raise

    def _on_msg(self, topic, msg):
        """Callback входящего сообщения."""
        topic_str = topic.decode() if isinstance(topic, bytes) else topic
        msg_str = msg.decode() if isinstance(msg, bytes) else msg
        print(f"[MQTT] ← {topic_str}: {msg_str}")
        # Ставим в очередь
        _msg_queue.append((topic_str, msg_str))

    async def _check_msgs(self):
        """Неблокирующая проверка входящих (umqtt.simple needs wait_msg)."""
        if self._connected:
            try:
                self._client.check_msg()
            except Exception as e:
                print(f"[MQTT] check_msg error: {e}")
                self._connected = False

    async def publish(self, topic, payload, retain=False):
        """Публикация."""
        if not self._connected:
            return
        try:
            data = payload if isinstance(payload, str) else json.dumps(payload)
            self._client.publish(topic, data, retain=retain)
            print(f"[MQTT] → {topic}: {data[:100]}")
        except Exception as e:
            print(f"[MQTT] Publish error: {e}")
            self._connected = False

    @property
    def connected(self):
        return self._connected


_msg_queue = []


# --- WiFi ---

async def connect_wifi():
    """Подключение к WiFi."""
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print(f"[WiFi] Connecting to {config.WIFI_SSID}...")
        wlan.connect(config.WIFI_SSID, config.WIFI_PASS)
        for _ in range(config.WIFI_TIMEOUT * 10):
            if wlan.isconnected():
                break
            await asyncio.sleep_ms(100)

    if wlan.isconnected():
        ip = wlan.ifconfig()[0]
        rssi = wlan.status("rssi")
        print(f"[WiFi] Connected! IP: {ip}, RSSI: {rssi} dBm")
        return wlan
    else:
        print("[WiFi] Failed to connect!")
        return None


# --- Выполнение скиллов ---

async def execute_skill(msg_str):
    """Парсинг команды, вызов скилла, отправка ответа."""
    try:
        cmd = json.loads(msg_str)
    except ValueError:
        await mqtt.publish(config.TOPIC_RESULT, {
            "id": None, "ok": False, "error": "Invalid JSON"
        })
        return

    req_id = cmd.get("id")
    skill_name = cmd.get("skill")
    args = cmd.get("args", {})

    print(f"[SKILL] Executing: {skill_name}({args})")

    if skill_name not in SKILLS:
        result = {"id": req_id, "ok": False, "error": f"Unknown skill: {skill_name}"}
    else:
        try:
            # Выполняем скилл (синхронные функции оборачиваем)
            result = SKILLS[skill_name](args)
            result["id"] = req_id
        except Exception as e:
            result = {"id": req_id, "ok": False, "error": f"Skill error: {e}"}

    await mqtt.publish(config.TOPIC_RESULT, result)
    gc.collect()


# --- Телеметрия ---

async def telemetry_loop():
    """Периодическая отправка телеметрии."""
    while True:
        await asyncio.sleep(config.TELEMETRY_INTERVAL)
        if not mqtt.connected:
            continue

        wlan = network.WLAN(network.STA_IF)
        rssi = wlan.status("rssi") if wlan.isconnected() else 0

        payload = {
            "ts": time.time(),
            "device": config.DEVICE_NAME,
            "uptime": time.ticks_ms() // 1000,
            "wifi_rssi": rssi,
            "free_mem": gc.mem_free(),
        }
        await mqtt.publish(config.TOPIC_TELEMETRY, payload)
        gc.collect()


# --- Главный цикл ---

async def main_loop():
    """Основной цикл: проверка сообщений + reconenct."""
    global mqtt

    while True:
        # Подключаем WiFi если не подключён
        wlan = network.WLAN(network.STA_IF)
        if not wlan.isconnected():
            await connect_wifi()
            if not wlan.isconnected():
                await asyncio.sleep(5)
                continue

        # Подключаем MQTT если не подключён
        if not mqtt.connected:
            try:
                await mqtt.connect()
            except Exception as e:
                print(f"[MAIN] MQTT reconnect in 5s: {e}")
                await asyncio.sleep(5)
                continue

        # Проверяем входящие
        await mqtt._check_msgs()

        # Обрабатываем очередь
        while _msg_queue:
            topic, msg = _msg_queue.pop(0)
            await execute_skill(msg)

        await asyncio.sleep_ms(50)  # не грузим CPU


# --- Точка входа ---

mqtt = None

def run():
    """Запуск агента."""
    global mqtt
    print(f"\n{'='*40}")
    print(f"ESP32 Edge Agent: {config.DEVICE_NAME}")
    print(f"{'='*40}\n")

    mqtt = SimpleMQTTClient(
        config.MQTT_CLIENT_ID,
        config.MQTT_HOST,
        config.MQTT_PORT,
        config.MQTT_USER,
        config.MQTT_PASS,
    )

    loop = asyncio.get_event_loop()
    loop.create_task(main_loop())
    loop.create_task(telemetry_loop())
    loop.run_forever()

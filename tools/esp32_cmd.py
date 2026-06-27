#!/usr/bin/env python3
"""
esp32_cmd.py — отправка команд на ESP32 устройство через MQTT.

Использование:
  python3 esp32_cmd.py <device> <skill> [args_json]

Примеры:
  python3 esp32_cmd.py esp-s3-01 ping
  python3 esp32_cmd.py esp-s3-01 pin_set '{"pin":2,"value":1}'
  python3 esp32_cmd.py esp-s3-01 rainbow '{"duration":10,"brightness":0.3}'
  python3 esp32_cmd.py esp-s3-01 device_info
"""

import sys
import os
import json
import time
import uuid
import paho.mqtt.client as mqtt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from secrets import MQTT_HOST, MQTT_PORT, MQTT_USER, MQTT_PASS

TIMEOUT = 5  # секунд


def send_cmd(device, skill, args=None):
    """Отправить команду и получить ответ."""
    req_id = f"cli-{uuid.uuid4().hex[:8]}"
    cmd = json.dumps({"id": req_id, "skill": skill, "args": args or {}})
    topic_cmd = f"esp32/{device}/cmd/incoming"
    topic_result = f"esp32/{device}/status/result"
    response = {"received": False, "data": None}

    def on_connect(client, userdata, flags, rc, *a):
        client.subscribe(topic_result)

    def on_message(client, userdata, msg):
        try:
            data = json.loads(msg.payload)
            if data.get("id") == req_id:
                response["received"] = True
                response["data"] = data
                client.disconnect()
        except json.JSONDecodeError:
            pass

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"cli-{req_id}")
    client.username_pw_set(MQTT_USER, MQTT_PASS)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(MQTT_HOST, MQTT_PORT, 60)
    client.loop_start()
    time.sleep(0.5)
    client.publish(topic_cmd, cmd, qos=1)
    print(f"→ {topic_cmd}: {cmd}", file=sys.stderr)

    start = time.time()
    while time.time() - start < TIMEOUT:
        if response["received"]:
            break
        time.sleep(0.1)

    client.loop_stop()
    client.disconnect()
    return response["data"]


def main():
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} <device> <skill> [args_json]")
        print(f"  e.g: {sys.argv[0]} esp-s3-01 pin_set '{{\"pin\":2,\"value\":1}}'")
        sys.exit(1)

    device = sys.argv[1]
    skill = sys.argv[2]
    args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}

    result = send_cmd(device, skill, args)

    if result:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        sys.exit(0 if result.get("ok") else 1)
    else:
        print(json.dumps({"ok": False, "error": f"Timeout ({TIMEOUT}s). Device '{device}' may be offline."}, indent=2), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()

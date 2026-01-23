# emulators/knob_emulator.py
from __future__ import annotations

import time

from common.mqtt_client import MqttClient
from common.config import TOPIC_TARGETS, DEFAULT_TARGET_TEMP, DEFAULT_TARGET_HUM
from common.utils import now_iso, json_dumps


def main() -> None:
    client = MqttClient(client_id="GH_KNOB")
    client.connect()
    client.wait_connected()

    target_temp = DEFAULT_TARGET_TEMP
    target_hum = DEFAULT_TARGET_HUM

    print("Knob emulator started.")
    print("Publishing targets to:", TOPIC_TARGETS)
    print("Every 10s it publishes the same targets (edit values in code if you want).")

    while True:
        payload = {
            "ts": now_iso(),
            "target_temp": float(target_temp),
            "target_hum": float(target_hum),
        }
        client.publish(TOPIC_TARGETS, json_dumps(payload))
        print("Published targets:", payload)
        time.sleep(10)


if __name__ == "__main__":
    main()

# emulators/dht_emulator.py
from __future__ import annotations

import random
import time

from common.mqtt_client import MqttClient
from common.config import TOPIC_DHT
from common.utils import now_iso, json_dumps


def main() -> None:
    client = MqttClient(client_id="GH_DHT")
    client.connect()
    client.wait_connected()

    # Start somewhere reasonable
    temp = 26.0
    hum = 55.0

    print("DHT emulator started. Publishing to:", TOPIC_DHT)

    while True:
        # Smooth drift
        temp += random.uniform(-0.4, 0.4)
        hum += random.uniform(-1.2, 1.2)

        # Clamp to realistic ranges
        temp = max(15.0, min(40.0, temp))
        hum = max(20.0, min(90.0, hum))

        payload = {
            "ts": now_iso(),
            "temp": round(temp, 2),
            "hum": round(hum, 2),
        }

        client.publish(TOPIC_DHT, json_dumps(payload))
        print("Published:", payload)

        time.sleep(10)


if __name__ == "__main__":
    main()

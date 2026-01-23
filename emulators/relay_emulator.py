# emulators/relay_emulator.py
from __future__ import annotations

import sys

from common.mqtt_client import MqttClient
from common.utils import json_loads, json_dumps, now_iso
from common.config import TOPIC_PUMP_CMD, TOPIC_FAN_CMD, TOPIC_PUMP_STATE, TOPIC_FAN_STATE


class RelayEmulator:
    def __init__(self, device: str) -> None:
        self.device = device.lower()
        self.state = "OFF"

        if self.device == "pump":
            self.cmd_topic = TOPIC_PUMP_CMD
            self.state_topic = TOPIC_PUMP_STATE
        elif self.device == "fan":
            self.cmd_topic = TOPIC_FAN_CMD
            self.state_topic = TOPIC_FAN_STATE
        else:
            raise ValueError("device must be 'pump' or 'fan'")

        self.client = MqttClient(client_id=f"GH_RELAY_{self.device.upper()}", on_message=self.on_message)

    def start(self) -> None:
        self.client.connect()
        self.client.wait_connected()
        self.client.subscribe(self.cmd_topic)

        # publish initial state
        self.publish_state()

        print(f"Relay emulator '{self.device}' started.")
        print("Listening:", self.cmd_topic)
        print("Publishing state:", self.state_topic)

        # keep alive
        while True:
            pass

    def publish_state(self) -> None:
        payload = {"ts": now_iso(), "state": self.state}
        self.client.publish(self.state_topic, json_dumps(payload))

    def on_message(self, topic: str, payload_str: str) -> None:
        if topic != self.cmd_topic:
            return

        try:
            data = json_loads(payload_str)
        except Exception:
            print("Bad JSON:", payload_str)
            return

        cmd = str(data.get("cmd", "")).upper()
        if cmd not in ("ON", "OFF"):
            return

        if cmd != self.state:
            self.state = cmd
            print(f"{self.device.upper()} -> {self.state}")
            self.publish_state()


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python relay_emulator.py pump|fan")
        raise SystemExit(2)

    device = sys.argv[1].strip().lower()
    RelayEmulator(device).start()


if __name__ == "__main__":
    main()

# manager/data_manager.py
from __future__ import annotations

import time
from typing import Optional

from common.mqtt_client import MqttClient
from common.utils import json_loads, json_dumps, now_iso
from common.config import (
    TOPIC_DHT,
    TOPIC_TARGETS,
    TOPIC_PUMP_CMD,
    TOPIC_FAN_CMD,
    TOPIC_ALERTS,
    DEFAULT_TARGET_TEMP,
    DEFAULT_TARGET_HUM,
)
from db.greenhouse_db import GreenhouseDB


class DataManager:
    def __init__(self) -> None:
        self.db = GreenhouseDB("greenhouse.db")

        self.target_temp = DEFAULT_TARGET_TEMP
        self.target_hum = DEFAULT_TARGET_HUM

        self.last_temp: Optional[float] = None
        self.last_hum: Optional[float] = None

        self.pump_state = "OFF"
        self.fan_state = "OFF"

        self.client = MqttClient(
            client_id="GH_MANAGER", on_message=self.on_message)

    def start(self) -> None:
        self.client.connect()
        self.client.wait_connected()

        self.client.subscribe(TOPIC_DHT)
        self.client.subscribe(TOPIC_TARGETS)

        print("Data Manager started.")
        print("Sub:", TOPIC_DHT)
        print("Sub:", TOPIC_TARGETS)

        while True:
            time.sleep(1)

    def publish_alert(self, level: str, msg: str) -> None:
        payload = {"ts": now_iso(), "level": level, "msg": msg}
        self.client.publish(TOPIC_ALERTS, json_dumps(payload))
        self.db.insert_alert(payload["ts"], level, msg)
        print("ALERT:", payload)

    def publish_cmd(self, topic: str, cmd: str) -> None:
        payload = {"ts": now_iso(), "cmd": cmd}
        self.client.publish(topic, json_dumps(payload))

    def apply_rules(self) -> None:
        """
        WARNING-only logic (no ALARM).
        - Pump ON when humidity < target_hum - 8
        - Fan ON when temperature > target_temp + 2
        - When stable, turn both OFF and publish INFO
        """
        if self.last_temp is None or self.last_hum is None:
            return

        temp = self.last_temp
        hum = self.last_hum

        warning = False
        warn_msgs: list[str] = []

        # Pump rule
        if hum < (self.target_hum - 8.0):
            warning = True
            warn_msgs.append(f"Humidity low ({hum:.1f}%)")
            if self.pump_state != "ON":
                self.pump_state = "ON"
                self.publish_cmd(TOPIC_PUMP_CMD, "ON")

        # Fan rule
        if temp > (self.target_temp + 5.0):
            warning = True
            warn_msgs.append(f"Temperature high ({temp:.1f}C)")
            if self.fan_state != "ON":
                self.fan_state = "ON"
                self.publish_cmd(TOPIC_FAN_CMD, "ON")

        if warning:
            self.publish_alert("WARNING", " | ".join(warn_msgs))
            return

        # Stable -> turn off devices
        if self.pump_state != "OFF":
            self.pump_state = "OFF"
            self.publish_cmd(TOPIC_PUMP_CMD, "OFF")

        if self.fan_state != "OFF":
            self.fan_state = "OFF"
            self.publish_cmd(TOPIC_FAN_CMD, "OFF")

        self.publish_alert("INFO", f"Stable: temp={temp:.1f}C hum={hum:.1f}%")

    def on_message(self, topic: str, payload_str: str) -> None:
        try:
            data = json_loads(payload_str)
        except Exception:
            return

        if topic == TOPIC_DHT:
            ts = str(data.get("ts", now_iso()))
            temp = float(data.get("temp"))
            hum = float(data.get("hum"))

            self.last_temp = temp
            self.last_hum = hum

            self.db.insert_reading(ts, temp, hum)
            self.apply_rules()
            return

        if topic == TOPIC_TARGETS:
            ts = str(data.get("ts", now_iso()))
            self.target_temp = float(data.get("target_temp", self.target_temp))
            self.target_hum = float(data.get("target_hum", self.target_hum))

            self.db.insert_targets(ts, self.target_temp, self.target_hum)
            self.publish_alert(
                "INFO",
                f"Targets updated: T={self.target_temp:.1f}C H={self.target_hum:.1f}%",
            )
            return


def main() -> None:
    DataManager().start()


if __name__ == "__main__":
    main()

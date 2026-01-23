# common/mqtt_client.py
from __future__ import annotations

import threading
from typing import Callable, Optional

import paho.mqtt.client as mqtt

from common.config import MQTT_HOST, MQTT_PORT, MQTT_KEEPALIVE


OnMessageFn = Callable[[str, str], None]


class MqttClient:
    def __init__(
        self,
        client_id: str,
        on_message: Optional[OnMessageFn] = None,
    ) -> None:
        self._client = mqtt.Client(client_id=client_id, clean_session=True)
        self._on_message_fn = on_message

        self._client.on_connect = self._on_connect
        self._client.on_message = self._on_message

        self._connected = threading.Event()

    def connect(self) -> None:
        self._client.connect(MQTT_HOST, MQTT_PORT, MQTT_KEEPALIVE)
        self._client.loop_start()

    def wait_connected(self, timeout_sec: float = 5.0) -> bool:
        return self._connected.wait(timeout=timeout_sec)

    def disconnect(self) -> None:
        try:
            self._client.loop_stop()
        finally:
            self._client.disconnect()

    def subscribe(self, topic: str) -> None:
        self._client.subscribe(topic)

    def publish(self, topic: str, payload: str) -> None:
        self._client.publish(topic, payload)

    # ----------------- callbacks -----------------

    def _on_connect(self, client, userdata, flags, rc) -> None:
        # rc == 0 means success
        if rc == 0:
            self._connected.set()

    def _on_message(self, client, userdata, msg) -> None:
        if not self._on_message_fn:
            return

        topic = msg.topic
        try:
            payload = msg.payload.decode("utf-8", errors="replace")
        except Exception:
            payload = str(msg.payload)

        self._on_message_fn(topic, payload)

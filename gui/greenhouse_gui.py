# gui/greenhouse_gui.py
from __future__ import annotations

import sys

from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QDoubleSpinBox,
    QGroupBox,
    QTableWidget,
    QTableWidgetItem,
)

from common.mqtt_client import MqttClient
from common.utils import json_loads
from common.config import (
    TOPIC_PUMP_CMD,
    TOPIC_FAN_CMD,
    TOPIC_PUMP_STATE,
    TOPIC_FAN_STATE,
    DEFAULT_TARGET_TEMP,
    DEFAULT_TARGET_HUM,
)
from db.greenhouse_db import GreenhouseDB


class GreenhouseGUI(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Smart Greenhouse - Main GUI")

        self.db = GreenhouseDB("greenhouse.db")

        # Latest known relay states (updated via MQTT state topics)
        self.pump_state = "OFF"
        self.fan_state = "OFF"

        # MQTT: publish commands + subscribe to relay state
        self.mqtt = MqttClient(
            client_id="GH_GUI", on_message=self.on_mqtt_message)
        self.mqtt.connect()
        self.mqtt.wait_connected()
        self.mqtt.subscribe(TOPIC_PUMP_STATE)
        self.mqtt.subscribe(TOPIC_FAN_STATE)

        self._build_ui()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(1000)

        self.refresh()

    # ---------------- UI helpers ----------------

    def set_toggle_button_state(self, button: QPushButton, device_name: str, is_on: bool) -> None:
        """
        Red = OFF, Green = ON. Text updates accordingly.
        """
        if is_on:
            button.setText(f"{device_name} ON")
            button.setStyleSheet(
                "background-color: #2ecc71; color: black; font-weight: bold;")
        else:
            button.setText(f"{device_name} OFF")
            button.setStyleSheet(
                "background-color: #e74c3c; color: white; font-weight: bold;")

    def send_cmd(self, topic: str, cmd: str) -> None:
        payload = {"cmd": cmd}
        # keep payload minimal; timestamps are already stored by manager/DB
        self.mqtt.publish(topic, __import__("json").dumps(payload))

    # ---------------- MQTT handling ----------------

    def on_mqtt_message(self, topic: str, payload_str: str) -> None:
        """
        Runs in MQTT thread: only update simple variables here.
        GUI updates happen in refresh() timer (main Qt thread).
        """
        try:
            data = json_loads(payload_str)
        except Exception:
            return

        state = str(data.get("state", "")).upper()
        if state not in ("ON", "OFF"):
            return

        if topic == TOPIC_PUMP_STATE:
            self.pump_state = state
        elif topic == TOPIC_FAN_STATE:
            self.fan_state = state

    # ---------------- Button actions ----------------

    def toggle_pump(self) -> None:
        next_state = "OFF" if self.pump_state == "ON" else "ON"
        self.send_cmd(TOPIC_PUMP_CMD, next_state)

    def toggle_fan(self) -> None:
        next_state = "OFF" if self.fan_state == "ON" else "ON"
        self.send_cmd(TOPIC_FAN_CMD, next_state)

    # ---------------- UI layout ----------------

    def _build_ui(self) -> None:
        layout = QVBoxLayout()

        # Live panel
        live_box = QGroupBox("Live Sensor Data")
        live_layout = QHBoxLayout()
        self.temp_label = QLabel("Temp: --")
        self.hum_label = QLabel("Hum: --")
        live_layout.addWidget(self.temp_label)
        live_layout.addWidget(self.hum_label)
        live_box.setLayout(live_layout)

        # Targets + controls
        ctrl_box = QGroupBox("Controls & Targets")
        ctrl_layout = QVBoxLayout()

        targets_row = QHBoxLayout()
        targets_row.addWidget(QLabel("Target Temp (C):"))
        self.target_temp = QDoubleSpinBox()
        self.target_temp.setRange(10.0, 40.0)
        self.target_temp.setSingleStep(0.5)
        self.target_temp.setValue(DEFAULT_TARGET_TEMP)
        self.target_temp.setReadOnly(True)
        self.target_temp.setButtonSymbols(QDoubleSpinBox.NoButtons)
        targets_row.addWidget(self.target_temp)

        targets_row.addWidget(QLabel("Target Hum (%):"))
        self.target_hum = QDoubleSpinBox()
        self.target_hum.setRange(20.0, 90.0)
        self.target_hum.setSingleStep(1.0)
        self.target_hum.setValue(DEFAULT_TARGET_HUM)
        self.target_hum.setReadOnly(True)
        self.target_hum.setButtonSymbols(QDoubleSpinBox.NoButtons)
        targets_row.addWidget(self.target_hum)

        note = QLabel("Targets are set by the KNOB emulator")
        targets_row.addWidget(note)

        ctrl_layout.addLayout(targets_row)

        # Toggle buttons row (ONE per device)
        toggle_row = QHBoxLayout()

        self.pump_toggle = QPushButton()
        self.pump_toggle.clicked.connect(self.toggle_pump)
        toggle_row.addWidget(self.pump_toggle)

        self.fan_toggle = QPushButton()
        self.fan_toggle.clicked.connect(self.toggle_fan)
        toggle_row.addWidget(self.fan_toggle)

        ctrl_layout.addLayout(toggle_row)
        ctrl_box.setLayout(ctrl_layout)

        # Alerts table
        alerts_box = QGroupBox("Alerts (Latest 20)")
        alerts_layout = QVBoxLayout()
        self.alerts_table = QTableWidget(0, 3)
        self.alerts_table.setHorizontalHeaderLabels(
            ["Time", "Level", "Message"])
        alerts_layout.addWidget(self.alerts_table)
        alerts_box.setLayout(alerts_layout)

        layout.addWidget(live_box)
        layout.addWidget(ctrl_box)
        layout.addWidget(alerts_box)

        self.setLayout(layout)

        # Initial colors/text
        self.set_toggle_button_state(self.pump_toggle, "PUMP", False)
        self.set_toggle_button_state(self.fan_toggle, "FAN", False)

    # ---------------- Refresh (main thread) ----------------

    def refresh(self) -> None:
        # Update live readings from DB
        last = self.db.fetch_last_reading()
        if last:
            ts, temp, hum = last
            self.temp_label.setText(f"Temp: {temp:.2f} C")
            self.hum_label.setText(f"Hum: {hum:.2f} %")

        # Update targets from DB (source of truth: knob -> manager -> DB)
        last_targets = self.db.fetch_last_targets()
        if last_targets:
            _, t_temp, t_hum = last_targets
            # block signals just in case (safe)
            self.target_temp.blockSignals(True)
            self.target_hum.blockSignals(True)
            self.target_temp.setValue(float(t_temp))
            self.target_hum.setValue(float(t_hum))
            self.target_temp.blockSignals(False)
            self.target_hum.blockSignals(False)

        # Update alerts table from DB
        alerts = list(reversed(self.db.fetch_recent_alerts(limit=20)))
        self.alerts_table.setRowCount(len(alerts))
        for i, (ts, level, msg) in enumerate(alerts):
            self.alerts_table.setItem(i, 0, QTableWidgetItem(ts))
            self.alerts_table.setItem(i, 1, QTableWidgetItem(level))
            self.alerts_table.setItem(i, 2, QTableWidgetItem(msg))

        # Update toggle button colors/text based on latest relay states
        self.set_toggle_button_state(
            self.pump_toggle, "PUMP", self.pump_state == "ON")
        self.set_toggle_button_state(
            self.fan_toggle, "FAN", self.fan_state == "ON")


def main() -> None:
    app = QApplication(sys.argv)
    w = GreenhouseGUI()
    w.resize(1000, 600)
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

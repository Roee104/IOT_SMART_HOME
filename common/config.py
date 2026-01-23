# common/config.py

MQTT_HOST = "localhost"
MQTT_PORT = 1883
MQTT_KEEPALIVE = 60

TOPIC_BASE = "greenhouse"

TOPIC_DHT = f"{TOPIC_BASE}/sensor/dht"
TOPIC_TARGETS = f"{TOPIC_BASE}/control/targets"

TOPIC_PUMP_CMD = f"{TOPIC_BASE}/control/pump"
TOPIC_FAN_CMD = f"{TOPIC_BASE}/control/fan"

TOPIC_PUMP_STATE = f"{TOPIC_BASE}/state/pump"
TOPIC_FAN_STATE = f"{TOPIC_BASE}/state/fan"

TOPIC_ALERTS = f"{TOPIC_BASE}/alerts"

# Defaults (can be overridden by knob/gui)
DEFAULT_TARGET_TEMP = 27.0
DEFAULT_TARGET_HUM = 55.0

# Safety hard limits
ALARM_TEMP_HIGH = 32.0
ALARM_HUM_LOW = 35.0

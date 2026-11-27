import json
import paho.mqtt.client as mqtt

from influxdb_client import InfluxDBClient
from influxdb_client import Point
from influxdb_client.client.write_api import SYNCHRONOUS

# ==========================================
# InfluxDB Configuration
# ==========================================

INFLUX_URL = "http://localhost:8086"

INFLUX_TOKEN = "PASTE_YOUR_TOKEN_HERE"

INFLUX_ORG = "TPC2"

INFLUX_BUCKET = "TPC2"

# ==========================================
# Connect to InfluxDB
# ==========================================

client_db = InfluxDBClient(
    url=INFLUX_URL,
    token=INFLUX_TOKEN,
    org=INFLUX_ORG
)

write_api = client_db.write_api(
    write_options=SYNCHRONOUS
)

print("Connected to InfluxDB")

# ==========================================
# MQTT Callback
# ==========================================

def on_message(client, userdata, msg):

    payload = json.loads(
        msg.payload.decode()
    )

    point = Point("machine_data") \
        .tag(
            "machine",
            payload["machine_name"]
        ) \
        .field(
            "temperature",
            float(payload["temperature"])
        ) \
        .field(
            "pressure",
            float(payload["pressure"])
        ) \
        .field(
            "current",
            float(payload["current"])
        ) \
        .field(
            "flow_rate",
            float(payload["flow_rate"])
        ) \
        .field(
            "cycle_time",
            float(payload["cycle_time"])
        ) \
        .field(
            "counter",
            int(payload["counter"])
        )

    write_api.write(
        bucket=INFLUX_BUCKET,
        org=INFLUX_ORG,
        record=point
    )

    print("Saved:", payload)

# ==========================================
# MQTT Client
# ==========================================

mqtt_client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2
)

mqtt_client.on_message = on_message

mqtt_client.connect(
    "localhost",
    1883
)

mqtt_client.subscribe(
    "machine/slider01"
)

print("Listening for MQTT data...")

mqtt_client.loop_forever()

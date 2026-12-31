import json
import os
from collections import defaultdict

import psycopg2
import requests
from dotenv import load_dotenv
from kafka import KafkaConsumer

from alert_rules import AlertTracker

# On your PC the defaults are used; Docker Compose sets its own addresses
API_URL = os.getenv("API_URL", "http://localhost:8000/predict")
KAFKA_SERVER = os.getenv("KAFKA_SERVER", "localhost:9092")
FIELDS = ["machine_id", "temperature", "vibration", "pressure"]

load_dotenv()  # reads .env

db = psycopg2.connect(
    host=os.getenv("DB_HOST", "localhost"),
    port=os.getenv("DB_PORT", "5434"),
    dbname="maintenance",
    user="postgres",
    password=os.getenv("POSTGRES_PASSWORD"),
)
db.autocommit = True  # save each row immediately
cursor = db.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS readings (
        time TIMESTAMP,
        machine_id TEXT,
        temperature REAL,
        vibration REAL,
        pressure REAL
    )
""")

# Finds the latest readings of one machine quickly
cursor.execute(
    "CREATE INDEX IF NOT EXISTS readings_by_machine ON readings (machine_id, time DESC)"
)

cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        time TIMESTAMP,
        machine_id TEXT,
        probability REAL,
        temperature REAL,
        vibration REAL,
        pressure REAL
    )
""")


def predict(reading):
    """Ask the API about one reading. Returns None if it does not answer."""
    try:
        response = requests.post(
            API_URL, json={f: reading[f] for f in FIELDS}, timeout=2
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return None


trackers = defaultdict(AlertTracker)  # one per machine

consumer = KafkaConsumer(
    "sensors",
    bootstrap_servers=KAFKA_SERVER,
    group_id="db-writer",
    auto_offset_reset="earliest",
    enable_auto_commit=False,  # we confirm each message ourselves, once saved
    value_deserializer=lambda m: json.loads(m.decode("utf-8")),
)

print("Waiting for readings...")
try:
    for message in consumer:
        r = message.value
        cursor.execute(
            "INSERT INTO readings VALUES (%s, %s, %s, %s, %s)",
            (r["time"], r["machine_id"], r["temperature"], r["vibration"], r["pressure"]),
        )
        print("Saved", r["time"])
        consumer.commit()  # tell Kafka that this message is done

        prediction = predict(r)
        if prediction is None:
            print("API unreachable: reading saved, but not checked")
        elif trackers[r["machine_id"]].is_new(prediction["alert"]):
            cursor.execute(
                "INSERT INTO alerts VALUES (%s, %s, %s, %s, %s, %s)",
                (r["time"], r["machine_id"], prediction["failure_probability"],
                 r["temperature"], r["vibration"], r["pressure"]),
            )
            print("ALERT", r["machine_id"])
finally:
    consumer.close()  # lets the next consumer take over without waiting

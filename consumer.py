import json
import os

import psycopg2
from dotenv import load_dotenv
from kafka import KafkaConsumer

load_dotenv()  # reads .env

db = psycopg2.connect(
    host="localhost",
    port=5434,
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

consumer = KafkaConsumer(
    "sensors",
    bootstrap_servers="localhost:9092",
    group_id="db-writer",
    auto_offset_reset="earliest",
    value_deserializer=lambda m: json.loads(m.decode("utf-8")),
)

print("Waiting for readings...")
for message in consumer:
    r = message.value
    cursor.execute(
        "INSERT INTO readings VALUES (%s, %s, %s, %s, %s)",
        (r["time"], r["machine_id"], r["temperature"], r["vibration"], r["pressure"]),
    )
    print("Saved", r["time"])
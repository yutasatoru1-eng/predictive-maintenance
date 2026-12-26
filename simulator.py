import json
from kafka import KafkaProducer
import random
import time
from datetime import datetime


producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda r: json.dumps(r).encode("utf-8"),
)

wear = 0.0  # 0 = new machine, 1 = broken

while wear < 1:
    wear += random.uniform(0, 0.03)

    reading = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "machine_id": "M1",
        "temperature": round(60 + 30 * wear + random.gauss(0, 1), 1),
        "vibration": round(2 + 5 * wear**2 + random.gauss(0, 0.2), 2),
        "pressure": round(8 - 3 * wear + random.gauss(0, 0.1), 2),
    }
    print(reading)
    producer.send("sensors", reading)
    time.sleep(1)

print("Machine M1 failed")
producer.flush()
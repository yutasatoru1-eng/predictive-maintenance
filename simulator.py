import json
from kafka import KafkaProducer
import random
import sys
import time
from datetime import datetime


producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda r: json.dumps(r).encode("utf-8"),
)

# "python simulator.py --drift" imitates a sensor that reads 5 degrees too high
temperature_error = 5 if "--drift" in sys.argv else 0

# "python simulator.py --heavy-load" imitates a machine that really works harder
heavy_load = "--heavy-load" in sys.argv
extra_heat = 5 if heavy_load else 0
extra_vibration = 2 if heavy_load else 0

wear = 0.0  # 0 = new machine, 1 = broken

while wear < 1:
    wear += random.uniform(0, 0.03)

    reading = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "machine_id": "M1",
        "temperature": round(
            60 + 30 * wear + extra_heat + temperature_error + random.gauss(0, 1), 1
        ),
        "vibration": round(
            2 + 5 * wear**2 + extra_vibration + random.gauss(0, 0.2), 2
        ),
        "pressure": round(8 - 3 * wear + random.gauss(0, 0.1), 2),
    }
    print(reading)
    producer.send("sensors", reading)
    time.sleep(1)

print("Machine M1 failed")
producer.flush()
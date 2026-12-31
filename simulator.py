import json
import random
import sys
import time
from datetime import datetime

from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda r: json.dumps(r).encode("utf-8"),
)

# "python simulator.py --drift": the temperature sensor of M1 reads 5 degrees too high
sensor_error = {"M1": 5} if "--drift" in sys.argv else {}

# "python simulator.py --heavy-load": all machines really work harder
heavy_load = "--heavy-load" in sys.argv
extra_heat = 5 if heavy_load else 0
extra_vibration = 2 if heavy_load else 0

# Each machine has its own wear (0 = new, 1 = broken) and wears at its own speed
wear = {"M1": 0.0, "M2": 0.0, "M3": 0.0}
speed = {machine: random.uniform(0.02, 0.035) for machine in wear}

while wear:
    for machine in list(wear):
        wear[machine] += random.uniform(0, speed[machine])
        w = wear[machine]

        reading = {
            "time": datetime.now().isoformat(timespec="seconds"),
            "machine_id": machine,
            "temperature": round(
                60 + 30 * w + extra_heat + sensor_error.get(machine, 0)
                + random.gauss(0, 1), 1
            ),
            "vibration": round(
                2 + 5 * w**2 + extra_vibration + random.gauss(0, 0.2), 2
            ),
            "pressure": round(8 - 3 * w + random.gauss(0, 0.1), 2),
        }
        print(reading)
        producer.send("sensors", reading)

        if w >= 1:
            print(f"Machine {machine} failed")
            del wear[machine]
    time.sleep(1)

producer.flush()

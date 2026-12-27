import csv
import random
import sys

# "python generate_data.py --heavy-load" imitates machines that now work harder:
# they really run hotter and vibrate more
heavy_load = "--heavy-load" in sys.argv
extra_heat = 5 if heavy_load else 0
extra_vibration = 2 if heavy_load else 0

rows = []

for machine in range(500):
    wear = 0.0
    speed = random.uniform(0.01, 0.05)  # each machine differs
    life = []

    while wear < 1:
        wear += random.uniform(0, speed)
        life.append([
            machine,
            len(life) + 1,  # running time
            round(60 + 30 * wear + extra_heat + random.gauss(0, 1), 1),
            round(2 + 5 * wear**2 + extra_vibration + random.gauss(0, 0.2), 2),
            round(8 - 3 * wear + random.gauss(0, 0.1), 2),
        ])

    for row in life:
        remaining = len(life) - row[1]
        fails_soon = 1 if remaining <= 10 else 0
        rows.append(row + [fails_soon])

with open("training_data.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["machine_id", "running_time", "temperature",
                     "vibration", "pressure", "fails_soon"])
    writer.writerows(rows)

print(len(rows), "rows saved")
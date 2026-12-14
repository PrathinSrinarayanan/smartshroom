"""Upload 14 days of fake readings to Firebase, for testing the dashboard
without sensors. Delete them afterwards with: python3 mock_data.py --delete"""
import math, random, sys
from datetime import datetime, timedelta

from firebase_client import readings

DAYS = 14
STEP_MIN = 5
CHUNK = 500  # readings per upload request

ref = readings()

if "--delete" in sys.argv:
    mock = ref.order_by_child("source").equal_to("mock").get() or {}
    keys = list(mock)
    for i in range(0, len(keys), CHUNK):
        ref.update({k: None for k in keys[i:i + CHUNK]})
    print(f"Deleted {len(keys)} mock readings.")
    sys.exit()

now = datetime.now()
start = now - timedelta(days=DAYS)
t = start
batch = {}
n = 0

while t <= now:
    hours = (t - start).total_seconds() / 3600
    day_cycle = math.sin(2 * math.pi * (t.hour + t.minute / 60) / 24)

    batch[str(int(t.timestamp() * 1000))] = {
        "temperature_c": round(22 + 2 * day_cycle + random.uniform(-0.3, 0.3), 2),
        "humidity_pct": round(75 - 5 * day_cycle + random.uniform(-1.5, 1.5), 1),
        "pressure_hpa": round(1015 + 3 * math.sin(hours / 40) + random.uniform(-0.5, 0.5), 1),
        "co2_ppm": round(450 + hours * 0.8 + 60 * max(day_cycle, 0) + random.uniform(-15, 15), 1),
        "source": "mock",
    }
    n += 1
    if len(batch) >= CHUNK:
        ref.update(batch)
        batch = {}
    t += timedelta(minutes=STEP_MIN)

if batch:
    ref.update(batch)
print(f"Uploaded {n} mock readings.")

"""One-off: copy readings from the old SQLite database (sensors.db) to Firebase.

Rows from the temperature, atmosphere and co2 tables that share a timestamp
become one Firebase reading. Safe to run more than once: the same timestamp
always maps to the same key, so it overwrites rather than duplicates.

    python3 migrate_sqlite.py [path/to/sensors.db]
"""
import os, sqlite3, sys
from datetime import datetime

from firebase_client import readings

CHUNK = 500
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "sensors.db")
if not os.path.exists(path):
    sys.exit(f"No database at {path}")

conn = sqlite3.connect(path)
merged = {}


def add(sql, fields):
    for ts, *values in conn.execute(sql):
        key = str(int(datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").timestamp() * 1000))
        rec = merged.setdefault(key, {})
        rec.update({f: v for f, v in zip(fields, values) if v is not None})


add("SELECT timestamp, value_c FROM temperature", ["temperature_c"])
add("SELECT timestamp, humidity_pct, pressure_hpa FROM atmosphere", ["humidity_pct", "pressure_hpa"])
add("SELECT timestamp, value_ppm FROM co2", ["co2_ppm"])
conn.close()

ref = readings()
keys = sorted(merged)
for i in range(0, len(keys), CHUNK):
    ref.update({k: merged[k] for k in keys[i:i + CHUNK]})
print(f"Uploaded {len(keys)} readings from {path}.")

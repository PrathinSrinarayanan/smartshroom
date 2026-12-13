import os, sqlite3, math, random
from datetime import datetime, timedelta

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sensors.db")
DAYS = 14
STEP_MIN = 5

conn = sqlite3.connect(DB)
now = datetime.now()
start = now - timedelta(days=DAYS)
t = start
n = 0

while t <= now:
    ts = t.strftime("%Y-%m-%d %H:%M:%S")
    hours = (t - start).total_seconds() / 3600
    day_cycle = math.sin(2 * math.pi * (t.hour + t.minute / 60) / 24)

    temp = 22 + 2 * day_cycle + random.uniform(-0.3, 0.3)
    hum = 75 - 5 * day_cycle + random.uniform(-1.5, 1.5)
    pres = 1015 + 3 * math.sin(hours / 40) + random.uniform(-0.5, 0.5)
    co2 = 450 + hours * 0.8 + 60 * max(day_cycle, 0) + random.uniform(-15, 15)

    conn.execute("INSERT INTO temperature (timestamp, sensor_id, value_c) VALUES (?,?,?)",
                 (ts, "mock", round(temp, 2)))
    conn.execute("INSERT INTO co2 (timestamp, sensor_id, value_ppm) VALUES (?,?,?)",
                 (ts, "mock", round(co2, 1)))
    conn.execute("INSERT INTO atmosphere (timestamp, sensor_id, humidity_pct, pressure_hpa) VALUES (?,?,?,?)",
                 (ts, "mock", round(hum, 1), round(pres, 1)))

    t += timedelta(minutes=STEP_MIN)
    n += 1

conn.commit()
conn.close()
print(f"Inserted {n} mock readings per table.")
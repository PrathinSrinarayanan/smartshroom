import os, sqlite3

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sensors.db")

conn = sqlite3.connect(DB)

conn.execute("""CREATE TABLE IF NOT EXISTS temperature (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT    NOT NULL,
    sensor_id TEXT,
    value_c   REAL    NOT NULL
)""")

conn.execute("""CREATE TABLE IF NOT EXISTS co2 (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT    NOT NULL,
    sensor_id TEXT,
    value_ppm REAL    NOT NULL
)""")

conn.execute("""CREATE TABLE IF NOT EXISTS atmosphere (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp    TEXT NOT NULL,
    sensor_id    TEXT,
    humidity_pct REAL,
    pressure_hpa REAL
)""")

conn.commit()
conn.close()
print("Done! sensors.db created.")
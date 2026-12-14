import time

import board
import adafruit_dht
import adafruit_ccs811

from firebase_client import readings

INTERVAL_S = 10
MAX_PENDING = 8640  # about one day of readings kept in memory while offline

dht = adafruit_dht.DHT11(board.D17)
ccs = adafruit_ccs811.CCS811(board.I2C())
ref = readings()
pending = {}  # readings not yet uploaded, keyed by epoch milliseconds

while True:
    key = str(int(time.time() * 1000))
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    record = {}

    try:
        temp = dht.temperature
        hum = dht.humidity
        if temp is not None and hum is not None:
            record["temperature_c"] = temp
            record["humidity_pct"] = hum
            ccs.set_environmental_data(int(hum), temp)
            print(f"{ts}  temp={temp}C  humidity={hum}%")
    except RuntimeError as e:
        print("DHT11 read error (normal, will retry):", e)

    try:
        if ccs.data_ready and ccs.eco2 >= 400:  # CCS811 reports 0 while starting up
            record["co2_ppm"] = ccs.eco2
            record["tvoc_ppb"] = ccs.tvoc
            print(f"{ts}  co2={record['co2_ppm']} ppm  tvoc={record['tvoc_ppb']} ppb")
    except Exception as e:
        print("CCS811 read error:", e)

    if record:
        pending[key] = record
    if pending:
        try:
            ref.update(pending)  # one request uploads this reading and any backlog
            if len(pending) > 1:
                print(f"Uploaded {len(pending)} buffered readings")
            pending.clear()
        except Exception as e:
            print(f"Firebase upload failed, {len(pending)} reading(s) buffered:", e)
            while len(pending) > MAX_PENDING:
                pending.pop(next(iter(pending)))

    time.sleep(INTERVAL_S)

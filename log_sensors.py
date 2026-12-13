import os, sqlite3, time
import board
import adafruit_dht
import adafruit_ccs811

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sensors.db")

dht = adafruit_dht.DHT11(board.D17)
ccs = adafruit_ccs811.CCS811(board.I2C())

def save(sql, values):
    conn = sqlite3.connect(DB)
    conn.execute(sql, values)
    conn.commit()
    conn.close()

while True:
    ts = time.strftime("%Y-%m-%d %H:%M:%S")

    try:
        temp = dht.temperature
        hum = dht.humidity
        if temp is not None and hum is not None:
            save("INSERT INTO temperature (timestamp, sensor_id, value_c) VALUES (?,?,?)",
                 (ts, "dht11", temp))
            save("INSERT INTO atmosphere (timestamp, sensor_id, humidity_pct) VALUES (?,?,?)",
                 (ts, "dht11", hum))
            ccs.set_environmental_data(int(hum), temp)
            print(f"{ts}  temp={temp}C  humidity={hum}%")
    except RuntimeError as e:
        print("DHT11 read error (normal, will retry):", e)

    try:
        if ccs.data_ready and ccs.eco2 >= 400:  # CCS811 reports 0 while starting up
            co2 = ccs.eco2
            save("INSERT INTO co2 (timestamp, sensor_id, value_ppm) VALUES (?,?,?)",
                 (ts, "ccs811", co2))
            print(f"{ts}  co2={co2} ppm  tvoc={ccs.tvoc} ppb")
    except Exception as e:
        print("CCS811 read error:", e)

    time.sleep(10)
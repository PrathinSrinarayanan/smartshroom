# SmartShroom

Raspberry Pi monitor for a mushroom grow space. It reads temperature, humidity
and CO2 every 10 seconds, uploads them to a Firebase Realtime Database, and
shows them on a web dashboard.

Because the readings are in Firebase, you can see them from anywhere: in the
Firebase console, through the Firebase REST API, or with your own app. The
dashboard itself runs on the Pi.

## Hardware

| Sensor | Measures | Connection |
|---|---|---|
| DHT11 | Temperature, humidity | Data → GPIO17 (pin 11), 3.3V, GND |
| CCS811 | eCO2, TVOC | I2C: SDA → pin 3, SCL → pin 5, 3.3V, GND (address 0x5a) |

Enable I2C first: `sudo raspi-config` → Interface Options → I2C.
Check that the CCS811 is found with `i2cdetect -y 1` (look for `5a`).

## Firebase setup

1. Go to the [Firebase console](https://console.firebase.google.com) and create a project.
2. **Build → Realtime Database → Create database**. Pick a location and start in
   **locked mode**. Copy the database URL shown at the top of the page
   (like `https://your-project-id-default-rtdb.firebaseio.com`).
3. In the **Rules** tab, paste the contents of [`database.rules.json`](database.rules.json)
   and publish. These rules block all public access; the Pi uses an admin key, which
   is not affected by them.
4. **Project settings (gear icon) → Service accounts → Generate new private key**.
   Save the downloaded file in this folder as `firebase-key.json`.
   This key gives full access to your project: **never commit or share it**
   (`.gitignore` already excludes it).
5. Create your settings file and fill in the URL from step 2:

   ```bash
   cp .env.example .env
   nano .env
   ```

## Install

```bash
git clone https://github.com/PrathinSrinarayanan/smartshroom.git ~/smartshroom
cd ~/smartshroom
pip install -r requirements.txt --break-system-packages
```

Then do the Firebase setup above. If you have readings from the older SQLite
version of this project, copy them to Firebase once:

```bash
python3 migrate_sqlite.py      # reads sensors.db
```

## Run at boot

```bash
./install_services.sh
```

This installs two systemd user services that start at boot and restart if
they crash:

- `smartshroom-logger`: reads the sensors and uploads to Firebase. If the
  network is down it keeps up to a day of readings in memory and uploads them
  when the connection returns.
- `smartshroom-app`: the dashboard at `http://<pi-address>:5000`

Useful commands:

```bash
systemctl --user status smartshroom-logger smartshroom-app
systemctl --user restart smartshroom-logger
systemctl --user stop smartshroom-app
journalctl --user -u smartshroom-logger -f   # live sensor output
```

After changing the code, restart the services to pick it up.

## Run by hand

```bash
python3 log_sensors.py   # logger
python3 app.py           # dashboard; FLASK_DEBUG=1 for debug mode, PORT=... to change port
```

`python3 mock_data.py` uploads 14 days of fake readings for testing the
dashboard without sensors; `python3 mock_data.py --delete` removes them again.

## Data format

Each reading is stored under `/readings`, keyed by its time in milliseconds
since 1970 (UTC):

```json
"readings": {
  "1765720067000": {
    "temperature_c": 22.1,
    "humidity_pct": 81.0,
    "co2_ppm": 612,
    "tvoc_ppb": 31
  }
}
```

A field is missing when its sensor gave no reading that cycle.

## Files

- `log_sensors.py`: sensor logger
- `app.py`, `templates/index.html`: Flask dashboard and JSON API (`/api/temperature`, `/api/co2`, `/api/atmosphere`, each with `?hours=N`, up to 336)
- `firebase_client.py`: Firebase connection shared by the scripts
- `database.rules.json`: Realtime Database security rules
- `migrate_sqlite.py`: one-off copy of old SQLite data to Firebase
- `mock_data.py`: fake readings for testing
- `systemd/`, `install_services.sh`: boot-time services

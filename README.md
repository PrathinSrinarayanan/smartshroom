# SmartShroom

Raspberry Pi monitor for a mushroom grow space. It logs temperature, humidity
and CO2 to a local SQLite database every 10 seconds and shows the readings on
a web dashboard.

## Hardware

| Sensor | Measures | Connection |
|---|---|---|
| DHT11 | Temperature, humidity | Data → GPIO17 (pin 11), 3.3V, GND |
| CCS811 | eCO2, TVOC | I2C: SDA → pin 3, SCL → pin 5, 3.3V, GND (address 0x5a) |

Enable I2C first: `sudo raspi-config` → Interface Options → I2C.
Check that the CCS811 is found with `i2cdetect -y 1` (look for `5a`).

## Setup

```bash
git clone <this repo> ~/smartshroom
cd ~/smartshroom
pip install -r requirements.txt --break-system-packages
python3 setup_db.py
```

## Run at boot

```bash
./install_services.sh
```

This installs two systemd user services that start at boot and restart if
they crash:

- `smartshroom-logger`: reads the sensors and writes to `sensors.db`
- `smartshroom-app`: the dashboard at `http://<pi-address>:5000`

Useful commands:

```bash
systemctl --user status smartshroom-logger smartshroom-app
systemctl --user restart smartshroom-logger
systemctl --user stop smartshroom-app
journalctl --user -u smartshroom-logger -f   # live sensor output
```

## Run by hand

```bash
python3 log_sensors.py   # logger
python3 app.py           # dashboard; FLASK_DEBUG=1 for debug mode, PORT=... to change port
```

`mock_data.py` fills the database with 14 days of fake readings for testing
the dashboard without sensors.

## Files

- `log_sensors.py`: sensor logger
- `app.py`, `templates/index.html`: Flask dashboard and JSON API (`/api/temperature`, `/api/co2`, `/api/atmosphere`, each with `?hours=N`)
- `setup_db.py`: creates the database tables
- `systemd/`, `install_services.sh`: boot-time services

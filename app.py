import os, threading, time
from datetime import datetime

from flask import Flask, jsonify, render_template, request

from firebase_client import readings

app = Flask(__name__)

MAX_HOURS = 14 * 24     # longest range the dashboard offers
REFRESH_MIN_S = 5       # don't ask Firebase more often than this
STALE_S = 60            # the logger uploads every 10 s; older than this means stopped

# Each API table maps to the reading fields it returns (first one is required).
TABLES = {
    "temperature": {"value_c": "temperature_c"},
    "co2": {"value_ppm": "co2_ppm"},
    "atmosphere": {"humidity_pct": "humidity_pct", "pressure_hpa": "pressure_hpa"},
}

# Recent readings kept in memory, so each refresh only downloads what is new.
cache = {}  # epoch-ms key (str) -> record, oldest first
last_refresh = 0.0
lock = threading.Lock()


def refresh():
    global last_refresh
    with lock:
        if time.time() - last_refresh < REFRESH_MIN_S:
            return
        cutoff = str(int((time.time() - MAX_HOURS * 3600) * 1000))
        start = next(reversed(cache)) if cache else cutoff
        new = readings().order_by_key().start_at(start).get() or {}
        cache.update(new)
        for key in [k for k in cache if k < cutoff]:
            del cache[key]
        last_refresh = time.time()


@app.after_request
def allow_other_sites(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/status")
def status():
    refresh()
    with lock:
        newest = next(reversed(cache), None)
    if newest is None:
        return jsonify(running=False, last_reading=None)
    ts = int(newest) / 1000
    return jsonify(running=time.time() - ts < STALE_S,
                   last_reading=datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S"))


@app.route("/api/<table>")
def api(table):
    if table not in TABLES:
        return jsonify(error="unknown table"), 404
    hours = min(request.args.get("hours", 24, type=int), MAX_HOURS)
    refresh()
    since = str(int((time.time() - hours * 3600) * 1000))
    fields = TABLES[table]
    required = next(iter(fields.values()))
    rows = []
    with lock:
        for key, rec in cache.items():
            if key >= since and isinstance(rec, dict) and required in rec:
                row = {"timestamp": datetime.fromtimestamp(int(key) / 1000).strftime("%Y-%m-%d %H:%M:%S")}
                row.update({out: rec.get(src) for out, src in fields.items()})
                rows.append(row)
    return jsonify(rows)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)),
            debug=os.environ.get("FLASK_DEBUG") == "1")

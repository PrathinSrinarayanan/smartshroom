import os, sqlite3
from flask import Flask, jsonify, render_template, request

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "sensors.db")
app = Flask(__name__)

QUERIES = {
    "temperature": "SELECT timestamp, value_c FROM temperature",
    "co2": "SELECT timestamp, value_ppm FROM co2",
    "atmosphere": "SELECT timestamp, humidity_pct, pressure_hpa FROM atmosphere",
}

@app.after_request
def allow_other_sites(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/<table>")
def api(table):
    if table not in QUERIES:
        return jsonify(error="unknown table"), 404
    hours = request.args.get("hours", 24, type=int)
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        QUERIES[table] + " WHERE timestamp >= datetime('now','localtime', ?) ORDER BY timestamp",
        (f"-{hours} hours",),
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)),
            debug=os.environ.get("FLASK_DEBUG") == "1")

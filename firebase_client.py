"""Shared Firebase Realtime Database connection for SmartShroom.

Settings come from environment variables, or from a .env file next to this
script (see .env.example):

  FIREBASE_CREDENTIALS  path to the service-account JSON key
  FIREBASE_DB_URL       e.g. https://your-project-default-rtdb.firebaseio.com

Readings are stored at /readings/<epoch milliseconds>, one record per logger
cycle, for example:

  "1765720067000": {"temperature_c": 22.1, "humidity_pct": 81.0, "co2_ppm": 612}
"""
import os

import firebase_admin
from firebase_admin import credentials, db

BASE = os.path.dirname(os.path.abspath(__file__))
READINGS = "readings"


def _load_dotenv(path=os.path.join(BASE, ".env")):
    if not os.path.exists(path):
        return
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def readings():
    """Return a reference to /readings, connecting to Firebase on first use."""
    if not firebase_admin._apps:
        _load_dotenv()
        cred_path = os.environ.get("FIREBASE_CREDENTIALS", "firebase-key.json")
        db_url = os.environ.get("FIREBASE_DB_URL")
        if not db_url:
            raise SystemExit("FIREBASE_DB_URL is not set. Copy .env.example to .env and fill it in.")
        if not os.path.isabs(cred_path):
            cred_path = os.path.join(BASE, cred_path)
        if not os.path.exists(cred_path):
            raise SystemExit(f"Firebase key not found at {cred_path}. See README.md, 'Firebase setup'.")
        firebase_admin.initialize_app(credentials.Certificate(cred_path), {"databaseURL": db_url})
    return db.reference(READINGS)

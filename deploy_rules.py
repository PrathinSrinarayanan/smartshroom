"""Publish database.rules.json to the Firebase Realtime Database.

    python3 deploy_rules.py
"""
import json, os, urllib.request

import firebase_admin
from firebase_client import BASE, readings

readings()  # connects using .env and the service-account key
app = firebase_admin.get_app()
token = app.credential.get_access_token().access_token
with open(os.path.join(BASE, "database.rules.json")) as f:
    rules = f.read()
json.loads(rules)  # fail early on a typo

req = urllib.request.Request(
    app.options.get("databaseURL").rstrip("/") + "/.settings/rules.json",
    data=rules.encode(), method="PUT",
    headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
)
with urllib.request.urlopen(req) as resp:
    print("Rules published:", resp.status, resp.read().decode())

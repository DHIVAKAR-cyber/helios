import json
import uuid
import sqlite3
import os
from datetime import datetime, timezone

STATION_ID = os.environ.get("HELIOS_STATION_ID", "").strip()

DB_PATH = os.environ.get(
    "HELIOS_STATION_DB_PATH",
    "telemetry.db"
)

if not STATION_ID:
    raise SystemExit(
        "ERROR: HELIOS_STATION_ID is required"
    )

if not DB_PATH.strip():
    raise SystemExit(
        "ERROR: HELIOS_STATION_DB_PATH cannot be empty"
    )

connection = sqlite3.connect(DB_PATH)

with connection:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS telemetry (
            event_id TEXT PRIMARY KEY,
            payload TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending'
        )
    """)

for sequence in range(1, 4):
    reading = {
        "event_id": str(uuid.uuid4()),
        "station_id": STATION_ID,
        "sequence": sequence,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature_c": 21.5,
    }

    with connection:
        connection.execute(
            "INSERT INTO telemetry (event_id, payload) VALUES (?, ?)",
            (reading["event_id"], json.dumps(reading))
        )

    print(json.dumps(reading))

connection.close()

import json
import uuid
import sqlite3
from datetime import datetime, timezone

connection = sqlite3.connect("telemetry.db")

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
        "station_id": "station-01",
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

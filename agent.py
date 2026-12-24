import sqlite3
import urllib.request
import urllib.error
import time
import os
from contextlib import closing

SERVER_URL = os.environ.get(
    "HELIOS_SERVER_URL",
    "http://127.0.0.1:8081/telemetry"
)
MAX_ATTEMPTS = 5

DB_PATH = os.environ.get(
    "HELIOS_STATION_DB_PATH",
    "telemetry.db"
)

if not DB_PATH.strip():
    raise SystemExit(
        "ERROR: HELIOS_STATION_DB_PATH cannot be empty"
    )

def deliver(request):
    for attempt in range(1, MAX_ATTEMPTS + 1):

        try:
            with urllib.request.urlopen(
                request, timeout=3
            ) as response:

                return response.status in (200, 201)

        except urllib.error.HTTPError as error:
            print(f"HTTP error: {error.code}")

            if error.code not in (408, 429) and not (
                500 <= error.code < 600
            ):
                return False

        except (urllib.error.URLError, TimeoutError) as error:
            print(f"Connection failed: {error}")

        if attempt < MAX_ATTEMPTS:
            delay = 2 ** attempt

            print(
                f"Attempt {attempt} failed. "
                f"Retrying in {delay} seconds."
            )

            time.sleep(delay)

    return False


with closing(sqlite3.connect(DB_PATH)) as connection:

    events = connection.execute("""
        SELECT event_id, payload
        FROM telemetry
        WHERE status = 'pending'
        ORDER BY rowid
    """).fetchall()

    print(f"Pending events: {len(events)}")

    for event_id, payload in events:

        request = urllib.request.Request(
            SERVER_URL,
            data=payload.encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        if not deliver(request):
            print("Delivery unsuccessful. Event preserved.")
            raise SystemExit(1)

        with connection:
            connection.execute("""
                UPDATE telemetry
                SET status = 'delivered'
                WHERE event_id = ?
            """, (event_id,))

        print(f"Delivered: {event_id}")

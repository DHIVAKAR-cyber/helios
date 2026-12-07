import sqlite3
import urllib.request
import urllib.error
from contextlib import closing

SERVER_URL = "http://127.0.0.1:8081/telemetry"

with closing(sqlite3.connect("telemetry.db")) as connection:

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

        try:
            with urllib.request.urlopen(
                request, timeout=3
            ) as response:

                status = response.status

        except urllib.error.HTTPError as error:
            print(f"Server rejected event: HTTP {error.code}")
            break

        except (urllib.error.URLError, TimeoutError) as error:
            print(f"Delivery failed: {error}")
            break

        if status in (200, 201):

            with connection:
                connection.execute("""
                    UPDATE telemetry
                    SET status = 'delivered'
                    WHERE event_id = ?
                """, (event_id,))

            print(f"Delivered: {event_id}")

        else:
            print(f"Unexpected response: {status}")
            break

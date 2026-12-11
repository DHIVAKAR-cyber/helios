import json
import sqlite3
import os
import urllib.request
from contextlib import closing

BASE_URL = "http://127.0.0.1:8081"

# Test 1: Server health
with urllib.request.urlopen(
    BASE_URL + "/health", timeout=3
) as response:
    assert response.status == 200

    body = response.read().decode("utf-8").strip()
    assert body == "HELIOS is healthy"

print("PASS: Health check")


# Prepare test telemetry
reading = {
    "event_id": "550e8400-e29b-41d4-a716-446655440001",
    "station_id": "test-station",
    "temperature_c": 25.5
}

payload = json.dumps(reading).encode("utf-8")


def send_telemetry():
    request = urllib.request.Request(
        BASE_URL + "/telemetry",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=3) as response:
        return response.status


# Test 2: Store a new event
assert send_telemetry() == 201

print("PASS: Telemetry ingestion")


# Test 3: Prevent duplicate storage
assert send_telemetry() == 200

print("PASS: Duplicate prevention")


# Test 4: Verify database contents
with closing(sqlite3.connect(os.getenv("HELIOS_DB_PATH", "/tmp/helios-test.db"))) as conn:

    count = conn.execute(
        "SELECT COUNT(*) FROM telemetry"
    ).fetchone()[0]

    assert count == 1

print("PASS: Database verification")

print("All HELIOS tests passed!")

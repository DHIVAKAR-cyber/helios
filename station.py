import json

for sequence in range(1, 4):
    reading = {
        "station_id": "station-01",
        "sequence": sequence,
        "temperature_c": 21.5,
    }
    print(json.dumps(reading))

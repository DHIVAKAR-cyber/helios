import os
import json
import sqlite3
from contextlib import closing
from http.server import HTTPServer, BaseHTTPRequestHandler


# Application configuration
HOST = os.environ.get("HELIOS_HOST", "127.0.0.1")
PORT = 8081
DB_PATH = os.environ.get("HELIOS_DB_PATH", "central.db")


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):

        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"HELIOS is unhealthy\n")

        else:
            self.send_error(404)

    def do_POST(self):

        if self.path != "/telemetry":
            self.send_error(404)
            return

        try:
            content_length = int(
                self.headers.get("Content-Length", 0)
            )

            if not 0 < content_length <= 65536:
                self.send_error(400, "Invalid request size")
                return

            body = self.rfile.read(content_length)
            reading = json.loads(body)

            if not isinstance(reading, dict):
                self.send_error(400, "Expected JSON object")
                return

            event_id = reading.get("event_id")

            if not isinstance(event_id, str) or not event_id:
                self.send_error(400, "Missing event_id")
                return

            payload = json.dumps(reading, sort_keys=True)

        except (ValueError, UnicodeError):
            self.send_error(400, "Invalid JSON")
            return

        try:
            with closing(sqlite3.connect(DB_PATH)) as conn:

                with conn:

                    conn.execute("""
                        CREATE TABLE IF NOT EXISTS telemetry (
                            event_id TEXT PRIMARY KEY,
                            payload TEXT NOT NULL
                        )
                    """)

                    cursor = conn.execute("""
                        INSERT INTO telemetry (event_id, payload)
                        VALUES (?, ?)
                        ON CONFLICT(event_id) DO NOTHING
                    """, (event_id, payload))

                    inserted = cursor.rowcount == 1

                    stored = conn.execute(
                        "SELECT payload FROM telemetry WHERE event_id = ?",
                        (event_id,)
                    ).fetchone()[0]

        except sqlite3.Error as error:
            print(f"Database error: {error}")
            self.send_error(503, "Database unavailable")
            return

        if stored != payload:
            self.send_error(409, "Conflicting event identity")
            return

        self.send_response(201 if inserted else 200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()

        if inserted:
            self.wfile.write(b"Telemetry stored\n")
        else:
            self.wfile.write(b"Telemetry already stored\n")


server = HTTPServer((HOST, PORT), Handler)

print(f"HELIOS server listening on {HOST}:{PORT}")
print(f"Database path: {DB_PATH}")

server.serve_forever()

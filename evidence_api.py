"""Read-only local API for the assessment snapshot."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

DATABASE = (Path(__file__).resolve().parent / "results" / "assessment.sqlite").as_uri() + "?mode=ro"
QUERIES = {"/models": "SELECT * FROM models ORDER BY model", "/scenarios": "SELECT * FROM scenarios ORDER BY scenario"}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in QUERIES:
            self.send_error(404)
            return
        with closing(sqlite3.connect(DATABASE, uri=True)) as db:
            db.row_factory = sqlite3.Row
            body = json.dumps([dict(row) for row in db.execute(QUERIES[self.path])]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    print("Evidence available at http://127.0.0.1:8765/models and /scenarios", flush=True)
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()

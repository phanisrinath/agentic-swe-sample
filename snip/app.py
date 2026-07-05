"""HTTP handler, routing, and server assembly (SPEC §6.4).

Session 0.1: GET /health and POST /shorten.
(GET /{code} redirect arrives in Session 0.2.)
"""

import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import codec, store

_MAX_CODE_ATTEMPTS = 5


class SnipHandler(BaseHTTPRequestHandler):
    # Silence the default one-line-per-request stderr logging.
    def log_message(self, *args):
        pass

    # --- config pulled from the server instance (set in make_server) ---
    @property
    def _db(self):
        return self.server.snip_db

    @property
    def _base_url(self):
        return self.server.snip_base_url

    # --- response helpers ---
    def _json(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _error(self, status, message):
        self._json(status, {"error": message})

    def _redirect(self, location):
        self.send_response(302)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.end_headers()

    # --- routes ---
    def do_GET(self):
        try:
            if self.path == "/health":
                self._json(200, {"status": "ok"})
                return
            # Any other path is treated as a short code to redirect (SPEC §5).
            code = self.path.lstrip("/")
            url = store.lookup_url(self._db, code) if code else None
            if url is None:
                self._error(404, "not found")
                return
            self._redirect(url)
        except Exception:  # noqa: BLE001 — never leak a traceback to the client
            self._error(500, "internal error")

    def do_POST(self):
        try:
            if self.path != "/shorten":
                self._error(404, "not found")
                return

            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                self._error(400, "body must be valid JSON")
                return

            url = data.get("url") if isinstance(data, dict) else None
            if not isinstance(url, str) or not url.strip():
                self._error(400, "field 'url' is required")
                return
            url = url.strip()

            code = self._insert_with_retry(url)
            self._json(
                201,
                {"code": code, "short_url": f"{self._base_url}/{code}", "url": url},
            )
        except Exception:  # noqa: BLE001
            self._error(500, "internal error")

    def _insert_with_retry(self, url):
        """Generate a code and insert; retry on the rare PK collision (TD-001)."""
        for _ in range(_MAX_CODE_ATTEMPTS):
            code = codec.new_code()
            try:
                store.insert_url(self._db, code, url)
                return code
            except sqlite3.IntegrityError:
                continue
        raise RuntimeError("could not generate a unique code")


def make_server(settings):
    """Build a ThreadingHTTPServer wired to the DB and a resolved base URL."""
    store.init_db(settings.db_path)
    server = ThreadingHTTPServer((settings.host, settings.port), SnipHandler)
    server.snip_db = settings.db_path
    actual_port = server.server_address[1]
    server.snip_base_url = settings.base_url or f"http://{settings.host}:{actual_port}"
    return server

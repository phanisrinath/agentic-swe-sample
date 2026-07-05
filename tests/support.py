"""Test support: boot a real snip server on an ephemeral port over a temp DB.

Tests hit the running server with urllib — no mocking of the HTTP layer
(SPEC §9).
"""

import json
import os
import tempfile
import threading
import urllib.error
import urllib.request

from snip.app import make_server
from snip.config import Settings


class RunningServer:
    """A snip server on 127.0.0.1:0 backed by a throwaway SQLite file."""

    def __init__(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        settings = Settings(db_path=self.db_path, host="127.0.0.1", port=0)
        self.server = make_server(settings)
        self.base = self.server.snip_base_url
        self.db_path = settings.db_path
        self._thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self._thread.start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self._thread.join(timeout=2)
        try:
            os.remove(self.db_path)
        except OSError:
            pass


def _read(resp):
    body = resp.read()
    ctype = resp.headers.get("Content-Type", "")
    return json.loads(body) if "application/json" in ctype else body


def get(base, path):
    """GET base+path; return (status, parsed_body). Follows redirects."""
    try:
        with urllib.request.urlopen(base + path) as resp:
            return resp.status, _read(resp)
    except urllib.error.HTTPError as exc:
        return exc.code, _read(exc)


def post_json(base, path, obj):
    """POST JSON to base+path; return (status, parsed_body)."""
    data = json.dumps(obj).encode()
    req = urllib.request.Request(base + path, data=data, method="POST")
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, _read(resp)
    except urllib.error.HTTPError as exc:
        return exc.code, _read(exc)

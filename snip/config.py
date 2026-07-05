"""Settings — the one place that reads the environment (SPEC §6.1).

All env access is confined here so tests can inject a temp DB path and an
ephemeral port without monkeypatching internals.
"""

import os


class Settings:
    def __init__(self, db_path=None, host=None, port=None, base_url=None):
        self.db_path = db_path if db_path is not None else os.environ.get("SNIP_DB", "snip.db")
        self.host = host if host is not None else os.environ.get("SNIP_HOST", "127.0.0.1")
        self.port = port if port is not None else int(os.environ.get("SNIP_PORT", "8080"))
        # Left None when unset so make_server() can fill it from the actually
        # bound port (important when port=0 in tests).
        self.base_url = base_url if base_url is not None else os.environ.get("SNIP_BASE_URL")

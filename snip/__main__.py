"""Entrypoint: `python -m snip` (SPEC §8)."""

from .app import make_server
from .config import Settings


def main():
    settings = Settings()
    server = make_server(settings)
    print(f"snip listening on {server.snip_base_url} (db: {settings.db_path})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nshutting down")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()

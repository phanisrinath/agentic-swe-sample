# snip — Claude Code working notes

This file is auto-loaded every session. It's the **map of what exists** — how to
start a session, the conventions you must not break, and a per-file inventory
whose status glyphs get flipped as code lands. Kept current by `/finalize`.

## How to start a build session (READ THIS FIRST)

1. Read the progress tracker — [docs/DEV-CHECKLIST.md](docs/DEV-CHECKLIST.md).
   It's the source of truth for **which session we're on**: the first section
   with unchecked `[ ]` boxes is where we are.
2. Skim the spec section(s) the session cites (`§N`, `TD-###`) —
   [docs/SPEC.md](docs/SPEC.md).
3. Open **only** the modules the session touches (use the inventory below) plus
   their direct collaborators. Don't read the whole codebase.
4. Build the slice, then run the session's **Verify** block by hand.
5. When Verify passes, run `/finalize` to get the suite green, sync the
   checklist + README + SPEC + this file, and commit.

## Conventions

- **Stack:** Python 3.11+, **standard library only** — `http.server`, `sqlite3`,
  `unittest`. No third-party packages, ever (spec §1, §3). If you reach for
  `pip install`, stop — it violates the zero-dependency principle.
- **State:** one SQLite file, one `urls` table (spec §7). No migration tool.
- **Config:** all env access lives in `snip/config.py` (spec §6.1). Nothing else
  reads `os.environ`.
- **Behavior over layers:** each session ships an observable HTTP behavior you can
  `curl`, not an isolated internal layer (spec §1).
- **Run tests:** `python -m unittest discover -v` from the repo root. Tests boot
  a real server on port 0 against a temp DB (spec §9).
- **Run the app:** `python -m snip` (reads `SNIP_*` env vars; defaults to
  `127.0.0.1:8080`, DB `snip.db`).
- **Scope guard:** stay inside V1 (spec §2). Auth, analytics, aliases, and expiry
  are out — don't build them ahead of the checklist.
- **Commit style:** `feat: Session <P.N> — <summary>` on the current branch.

## Module inventory
Status: ✅ built · 🔩 stub/partial · ⬜ not started. Updated via `/finalize`.

### snip/ — the service
- `__init__.py` ✅ — package marker + version (Session 0.1)
- `__main__.py` ✅ — `python -m snip` entrypoint; prints bound URL (Session 0.1)
- `config.py` ✅ — env-driven `Settings`; `base_url` resolved from bound port (§6.1, Session 0.1)
- `codec.py` ✅ — `new_code()` random URL-safe code via `secrets` (§6.2, Session 0.1)
- `store.py` ✅ — `init_db` / `insert_url` / `lookup_url`; connection-per-call (§6.3, §7, Session 0.1)
- `app.py` ✅ — `/health` + `/shorten` with insert-and-retry (§6.4, Session 0.1); `/{code}` 302 redirect + 404 (§5, Session 0.2)

### tests/ — end-to-end over real HTTP
- `support.py` ✅ — `RunningServer` fixture + `get`/`get_no_redirect`/`post_json` helpers (Session 0.1–0.2)
- `test_health.py` ✅ — `GET /health` (Session 0.1)
- `test_shorten.py` ✅ — `POST /shorten` persists + returns a code; rejects missing url (Session 0.1)
- `test_redirect.py` ✅ — `GET /{code}` 302 redirects; 404 unknown (Session 0.2)

## Build status snapshot

**Phase 0 complete.** `python -m snip` serves the full round-trip: `POST /shorten`
stores a URL and returns a code + short URL; `GET /{code}` 302-redirects to the
original (404 on unknown); `GET /health` for liveness. 5 tests green.
**Next: Session 1.1 — URL validation (resolves TD-002).**

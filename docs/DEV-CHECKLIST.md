# snip — Development Checklist
## Phase-wise, session-by-session build plan for Claude Code

**How to use this file.** Work **one session per sitting**. At the start of a
session, give Claude Code the [SPEC](SPEC.md) and this checklist and run
`/session <P.N>`. Each session ships one **testable vertical slice** and ends
with a **Verify** step you run by hand. **Do not advance to the next session
until Verify passes.** When it does, run `/finalize` — it gets the full test
suite green, ticks the boxes below, syncs the docs, and commits.

---

## Phase 0 — Walking skeleton
**Goal:** the full round-trip works end-to-end — shorten a URL, then follow the
short code and land on the original.

### Session 0.1 — Health check + shorten-and-store
- [x] Scaffold the `snip/` package: `__init__.py`, `__main__.py` (`python -m snip`) — per spec §8.
- [x] `snip/config.py` — env-driven `Settings` (`SNIP_DB`/`SNIP_HOST`/`SNIP_PORT`/`SNIP_BASE_URL`) — per spec §6.1.
- [x] `snip/codec.py` — `new_code(n=6)` random URL-safe code — per spec §6.2 (TD-001).
- [x] `snip/store.py` — `init_db` / `insert_url` / `lookup_url` over SQLite — per spec §6.3, §7.
- [x] `snip/app.py` — handler with `GET /health` (200 ok) and `POST /shorten` (validate → generate → insert → 201) + `make_server` — per spec §6.4.
- [x] Write tests: `tests/test_health.py`, `tests/test_shorten.py` — boot the server on port 0 against a temp DB, assert 200 on health and a persisted row + returned code on shorten.

**Verify:**
```bash
# start it (writes ./snip.db)
python -m snip &
curl -s http://127.0.0.1:8080/health
# => {"status": "ok"}
curl -s -X POST http://127.0.0.1:8080/shorten -d '{"url":"https://anthropic.com"}'
# => {"code":"<6 chars>","short_url":"http://127.0.0.1:8080/<code>","url":"https://anthropic.com"}
python -c "import sqlite3;print(sqlite3.connect('snip.db').execute('select code,url from urls').fetchall())"
# => [('<code>', 'https://anthropic.com')]
```

### Session 0.2 — Redirect
- [ ] `snip/app.py` — extend `do_GET`: treat a non-`/health` path as a code → `lookup_url` → `302` with `Location`, or `404` if unknown — per spec §5, §6.4.
- [ ] Write test: `tests/test_redirect.py` — shorten a URL, then GET the code and assert `302` + correct `Location`; assert `404` for an unknown code.

**Verify:**
```bash
python -m snip &
CODE=$(curl -s -X POST http://127.0.0.1:8080/shorten -d '{"url":"https://anthropic.com"}' | python -c "import sys,json;print(json.load(sys.stdin)['code'])")
curl -s -i "http://127.0.0.1:8080/$CODE" | grep -i "^location:"
# => Location: https://anthropic.com
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8080/nope99
# => 404
```

**Phase 0 Checkpoint:** you can shorten a URL over HTTP and follow the returned
short code to a 302 redirect back to the original. The service is a complete,
useful round-trip. Everything after this thickens it.

---

## Phase 1 — Hardening *(planned — not started)*
**Goal:** the happy path is robust to bad input and redundant work.

### Session 1.1 — URL validation (resolves TD-002)
- [ ] `snip/app.py` — validate that `url` parses as `http`/`https` with a host; `400` otherwise — per spec §6.4, TD-002.
- [ ] Write test: `tests/test_validation.py` — assert `400` on empty, non-string, and non-HTTP URLs.

**Verify:**
```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://127.0.0.1:8080/shorten -d '{"url":"not-a-url"}'
# => 400
```

### Session 1.2 — Dedupe identical URLs
- [ ] `snip/store.py` — add a lookup-by-URL; `POST /shorten` returns the existing code for a URL already stored — per spec §10.
- [ ] Write test: `tests/test_dedupe.py` — shortening the same URL twice returns the same code.

**Verify:**
```bash
# two POSTs of the same URL return the same code
```

**Phase 1 Checkpoint:** bad input is rejected cleanly and identical URLs collapse
to one code.

---

## Quick reference — what to run per session

```
/session 0.1        # implement the slice, run its Verify, then stop
# (you confirm Verify passed)
/finalize           # full suite green → tick boxes → sync docs → commit
```

## Session dependency map

```
0.1 health + shorten-and-store
      │
      ▼
0.2 redirect ......... Phase 0 done: full round-trip
      │
      ▼
1.1 URL validation (TD-002)
      │
      ▼
1.2 dedupe identical URLs
```

**Sizing:** 4 sessions across 2 phases; ~2 sittings to a working service, another
~2 to harden. Phase 0 (0.1–0.2) is the demo; Phase 1 is the roadmap.

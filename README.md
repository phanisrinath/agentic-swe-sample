# snip

A tiny URL shortener HTTP API — **Python standard library only**, no
dependencies. POST a long URL, get a short code; follow the code, get redirected.

Built as a live demonstration of a spec-driven, session-by-session build loop
(`/spec-and-checklist` → `/session` → `/finalize`). See
[WALKTHROUGH.md](WALKTHROUGH.md) for how it was made, and
[docs/SPEC.md](docs/SPEC.md) / [docs/DEV-CHECKLIST.md](docs/DEV-CHECKLIST.md) for
the design and build plan.

## Requirements

Python 3.11+. That's it — no `pip install`.

## Run

```bash
python -m snip
# snip listening on http://127.0.0.1:8080 (db: snip.db)
```

Configure via environment variables: `SNIP_DB`, `SNIP_HOST`, `SNIP_PORT`,
`SNIP_BASE_URL`.

## Use

```bash
# shorten
curl -s -X POST http://127.0.0.1:8080/shorten -d '{"url":"https://anthropic.com"}'
# => {"code":"aB3x-9","short_url":"http://127.0.0.1:8080/aB3x-9","url":"https://anthropic.com"}

# follow the code (302 redirect) — once Session 0.2 lands
curl -s -i http://127.0.0.1:8080/aB3x-9

# liveness
curl -s http://127.0.0.1:8080/health   # => {"status": "ok"}
```

## Test

```bash
python -m unittest discover -v
```

Tests boot a real server on an ephemeral port against a temp SQLite file and
exercise it over HTTP — no mocking.

## Status

Phase 0, Session 0.1 complete: `/health` and `/shorten`. Redirect (`/{code}`)
arrives in Session 0.2. See the [checklist](docs/DEV-CHECKLIST.md) for the plan.

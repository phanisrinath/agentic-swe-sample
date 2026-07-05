# snip — URL Shortener API — Technical Specification

**One-liner:** A tiny HTTP service that turns a long URL into a short code and redirects the code back to the original.
**Status:** Final for development · **Version:** 1.0 · **Date:** 2026-07-06

## Table of contents

1. [Purpose & Design Principles](#1-purpose--design-principles)
2. [Scope](#2-scope)
3. [Technology Stack](#3-technology-stack)
4. [API Design](#4-api-design)
5. [Data Flow](#5-data-flow)
6. [Component Design](#6-component-design)
7. [Data Model](#7-data-model)
8. [Project Structure](#8-project-structure)
9. [Cross-cutting Concerns](#9-cross-cutting-concerns)
10. [Future Roadmap](#10-future-roadmap)
11. [Technical Debt](#11-technical-debt)

## 1. Purpose & Design Principles

`snip` exists to demonstrate a complete, useful backend service at the smallest honest size: you POST a URL, you get a short code, you follow the code, you land on the URL. Nothing more.

Principles (the tie-breakers for every downstream decision):

- **Zero dependencies.** Python standard library only — `http.server`, `sqlite3`, `unittest`. Anyone with Python 3.11+ can clone and run it with no `pip install`, no Docker, no services. Reproducibility beats framework ergonomics here.
- **One process, one file.** State lives in a single SQLite file. No external datastore, no migrations engine. If it can't be a stdlib call, it doesn't belong in V1.
- **Behavior over layers.** Every unit of work is an observable HTTP behavior a human can `curl`, not an internal layer built in isolation.
- **Small and honest.** Defer everything that isn't the core round-trip (auth, analytics, custom aliases) to the roadmap explicitly, rather than half-building it.

## 2. Scope

**In scope (V1):**
- `POST /shorten` — accept a URL, persist it under a generated code, return the short URL.
- `GET /{code}` — 302-redirect to the original URL; 404 if unknown.
- `GET /health` — liveness probe.
- SQLite persistence in a single file.
- Collision-safe short-code generation.

**Explicitly out of scope (V1):**
- Authentication / API keys.
- Custom / vanity aliases.
- Click analytics or counters.
- Link expiry or deletion.
- Rate limiting.
- A web UI.
- Multi-instance / horizontal scaling.

## 3. Technology Stack

| Concern | Choice | License | Notes / Rationale |
|---|---|---|---|
| Language | Python 3.11+ | PSF | Ubiquitous; stdlib is rich enough to need nothing else. |
| HTTP server | `http.server.ThreadingHTTPServer` + `BaseHTTPRequestHandler` | PSF (stdlib) | Real, threaded HTTP with zero deps. Not for high load — fine for V1 (TD-003). |
| Storage | `sqlite3` | PSF (stdlib) | Single-file, transactional, zero-config. |
| Tests | `unittest` + `urllib.request` | PSF (stdlib) | End-to-end: boot the server on an ephemeral port, hit it over real HTTP. |
| Config | environment variables | — | `SNIP_DB`, `SNIP_HOST`, `SNIP_PORT`, `SNIP_BASE_URL`. |

**Why stdlib over FastAPI/Flask?** A framework would make the routing prettier but adds a dependency and an install step, which breaks Principle 1 (zero deps / clone-and-run). At this size the hand-rolled router is ~40 lines and fully in view.

## 4. API Design

| Method | Path | Purpose | Request body | Success response |
|---|---|---|---|---|
| `GET` | `/health` | Liveness | — | `200` `{"status":"ok"}` |
| `POST` | `/shorten` | Create a short code | `{"url":"https://example.com/x"}` | `201` `{"code":"aB3x-9","short_url":"http://host/aB3x-9","url":"..."}` |
| `GET` | `/{code}` | Redirect to original | — | `302` with `Location: <original url>` |

**Error responses** (JSON `{"error": "..."}`):

| Case | Status |
|---|---|
| Body isn't valid JSON, or `url` missing/empty | `400` |
| Unknown code on `GET /{code}` | `404` |
| Any unmapped path/method | `404` |

## 5. Data Flow

**Shorten:**
1. `POST /shorten` with `{"url": "..."}`.
2. Parse+validate body → reject with `400` if malformed (§6.4).
3. Generate a unique 6-char code, retrying on the rare collision (§6.2, TD-001).
4. `INSERT` `(code, url, created_at)` into `urls` (§7).
5. Return `201` with `code` and the assembled `short_url` (§6.3).

**Redirect:**
1. `GET /{code}`.
2. `SELECT url FROM urls WHERE code = ?`.
3. Hit → `302` with `Location: url`. Miss → `404`.

## 6. Component Design

### 6.1 `config.py` — settings
Reads env vars once into a small `Settings` object: `db_path` (`SNIP_DB`, default `snip.db`), `host` (`SNIP_HOST`, default `127.0.0.1`), `port` (`SNIP_PORT`, default `8080`), `base_url` (`SNIP_BASE_URL`, default `http://{host}:{port}`). Centralizing this keeps tests able to point at a temp DB and an ephemeral port.

### 6.2 `codec.py` — code generation
`new_code(n=6)` returns a random string over a URL-safe alphabet (`A–Z a–z 0–9 - _`, 64 symbols). Randomly generated, not counter-derived, so codes are unguessable and the module is stateless. Uniqueness is enforced by the caller's insert-and-retry loop against the primary key (§6.5, TD-001).

### 6.3 `store.py` — persistence
Thin wrapper over `sqlite3`:
- `init_db(path)` — create the `urls` table if absent (§7).
- `insert_url(conn, code, url)` — insert one row, stamping `created_at` in UTC ISO-8601. Raises on PK collision so the caller can retry.
- `lookup_url(conn, code)` — return the URL string or `None`.

### 6.4 request handling — `app.py`
A single `BaseHTTPRequestHandler` subclass routes on `(method, path)`:
- `do_GET`: `/health` → status JSON; otherwise treat the path as a code → redirect or 404.
- `do_POST`: `/shorten` → read+parse body, validate (`url` present, non-empty, string), generate code, insert (retry on collision), return 201.
Validation lives here as guard clauses; the response helpers (`_json`, `_redirect`, `_error`) keep each branch to a few lines. `make_server(settings)` wires a `ThreadingHTTPServer` to a handler bound to an open DB connection.

### 6.5 collision handling
Insert-and-retry: generate a code, attempt insert, and on the SQLite integrity error from a duplicate primary key, regenerate and retry (bounded to a few attempts). With a 64⁶ space this effectively never triggers at V1 scale (TD-001).

## 7. Data Model

Single table, single SQLite file:

```sql
CREATE TABLE IF NOT EXISTS urls (
    code       TEXT PRIMARY KEY,   -- the short code, e.g. "aB3x-9"
    url        TEXT NOT NULL,      -- the original long URL
    created_at TEXT NOT NULL       -- ISO-8601 UTC timestamp
);
```

The primary key on `code` is what makes collision detection a free side-effect of `INSERT`.

## 8. Project Structure

```
snip/
  __init__.py       — package marker
  config.py         — env-driven Settings (§6.1)
  codec.py          — new_code(): random URL-safe code (§6.2)
  store.py          — init_db / insert_url / lookup_url (§6.3, §7)
  app.py            — request handler + routing + make_server (§6.4)
  __main__.py       — `python -m snip` entrypoint
tests/
  test_health.py    — GET /health
  test_shorten.py   — POST /shorten persists + returns a code
  test_redirect.py  — GET /{code} redirects; 404 on unknown
docs/
  SPEC.md           — this file
  DEV-CHECKLIST.md  — the build plan
```

## 9. Cross-cutting Concerns

- **Error handling.** Every handler branch returns a definite status; unexpected exceptions become a `500` with a JSON error, never a stack trace to the client.
- **Config isolation.** All environment access is confined to `config.py`, so tests inject a temp DB path and port without monkeypatching internals.
- **Concurrency.** `ThreadingHTTPServer` handles requests on threads; each opens its work against one SQLite connection guarded by SQLite's own locking. Adequate for V1's low concurrency (TD-003).
- **Testing.** Tests boot a real server on port 0 (ephemeral) against a temp-file DB and exercise it over `urllib` — no mocking of the HTTP layer.

## 10. Future Roadmap

- URL validation hardening and normalization (Phase 1).
- Dedupe: identical URLs return the same code (Phase 1).
- Click counts and a stats endpoint.
- Custom aliases and link expiry.
- Swap `http.server` for ASGI + a real server if load ever justifies it.

## 11. Technical Debt

### TD-001 — Random-retry code generation, not counter-based
**Component:** `codec.py`, `app.py` insert loop
**Status:** ACCEPTED FOR V1
**Description:** Codes are random 6-char strings; uniqueness relies on the PK insert failing and the caller retrying, rather than a monotonic counter.
**Impact / Risk:** Negligible collision probability at V1 scale; a pathologically full table would raise retry counts.
**Resolution trigger:** If the table approaches a meaningful fraction of the 64⁶ space, switch to counter-derived base62 codes.

### TD-002 — Minimal URL validation
**Component:** `app.py` (`do_POST`)
**Status:** ACCEPTED FOR V1 (hardened in Phase 1)
**Description:** V1 checks only that `url` is a present, non-empty string. It does not verify scheme, host, or reachability.
**Impact / Risk:** A caller can store a non-HTTP string; the redirect would emit it verbatim as a `Location`.
**Resolution trigger:** Phase 1, Session 1.1 adds scheme/format validation.

### TD-003 — Single-process stdlib server
**Component:** `app.py` (`make_server`)
**Status:** ACCEPTED FOR V1
**Description:** `ThreadingHTTPServer` + single SQLite file is one process on one host.
**Impact / Risk:** No horizontal scale; SQLite write contention under high concurrency.
**Resolution trigger:** If sustained throughput exceeds a single process, move to ASGI + a networked DB.

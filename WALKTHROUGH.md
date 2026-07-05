# How I build personal projects with Claude Code

This repo is a worked example of the loop I use for every project. It's a tiny
URL shortener (`snip`), but the point isn't the app — it's the **loop** that
built it. This document walks through that loop end to end so you can copy it
into your own repos.

## The idea in one picture

Three documents and three commands, forming a loop:

```
              ┌─────────────────────────────────────────────┐
              │                                             │
   design  ───┴──▶  /spec-and-checklist                     │
   chat            │                                         │
                   ├─▶ docs/SPEC.md        (what & why)      │
                   ├─▶ docs/DEV-CHECKLIST.md (build plan)    │
                   └─▶ CLAUDE.md           (what exists now)  │
                            │                                 │
                            ▼                                 │
   for each session:   /session <P.N>   ── build one slice ──┤
                            │            run its Verify        │
                            ▼                                 │
                       /finalize   ── tests green, sync docs, │
                                      commit ─────────────────┘
```

- **`/spec-and-checklist`** turns a design conversation into three coupled
  documents.
- **`/session <P.N>`** implements exactly one checklist session — a thin,
  testable, end-to-end slice — then runs its Verify and stops.
- **`/finalize`** gates on the full test suite, updates the living docs to match
  what was actually built, and commits.

You repeat `/session` → `/finalize` once per slice until the app is done. The
`git log` of this repo is the loop's fossil record.

## The three documents (and why three)

| Document | Answers | How often it changes |
|---|---|---|
| [`docs/SPEC.md`](docs/SPEC.md) | *What is true* — the design, and the **why** behind every non-obvious decision. | Rarely — only when the design changes. |
| [`docs/DEV-CHECKLIST.md`](docs/DEV-CHECKLIST.md) | *What to build next, and how to prove it works.* Phases → sessions, each a testable slice with a **Verify** step. | Consumed top-to-bottom; boxes get ticked. |
| [`CLAUDE.md`](CLAUDE.md) | *What exists right now* — a per-file map with status glyphs, auto-loaded every session. | Every session, as code lands. |

The magic is that they stay stitched: the checklist cites spec sections (`§6.4`,
`TD-002`), and `CLAUDE.md` lets Claude open *only* the files a session touches
instead of re-reading the whole codebase. `/finalize` is what keeps `CLAUDE.md`
and the checklist honest — without it they'd rot.

## The two rules that make it work

1. **Every session is a vertical slice with a Verify step.** Not "build all the
   models" (a horizontal layer) but "POST a URL and see a row in the DB" (a slice
   you can `curl`). If you can't write a concrete Verify command, the session is
   scoped wrong.
2. **`/session` builds and verifies; `/finalize` gates and commits.** Keeping them
   separate means you eyeball the behavior before anything is committed, and the
   commit is always backed by a green full suite.

---

## The worked example, step by step

Here's exactly what I typed to build this repo, and what each step produced.

### 0. Set up the loop (once per repo)

The three commands live in the repo so they travel with it:

```
.claude/
  commands/
    session.md      # the /session command
    finalize.md     # the /finalize command
  skills/
    spec-and-checklist/   # the /spec-and-checklist skill
```

Read them — they're short, plain-English instructions to Claude. Copy this
`.claude/` directory into any repo and you have the loop.

### 1. Design, then `/spec-and-checklist`

I had a short design chat with Claude: *"a URL shortener, Python standard library
only so it's zero-install, SQLite for storage, POST to shorten and GET to
redirect."* Then:

```
/spec-and-checklist
```

That produced [`docs/SPEC.md`](docs/SPEC.md),
[`docs/DEV-CHECKLIST.md`](docs/DEV-CHECKLIST.md), and [`CLAUDE.md`](CLAUDE.md).
At this point **no code exists** — `CLAUDE.md`'s inventory is all `⬜`
(not-started), each line keyed to the session that will build it. The plan
exists before the code, which is what lets even the first session "open only what
you need."

The checklist broke the build into:

- **Phase 0 — walking skeleton:** Session 0.1 (health + shorten-and-store),
  Session 0.2 (redirect).
- **Phase 1 — hardening:** validation, dedupe. *(Planned, still unchecked — it's
  the roadmap.)*

### 2. `/session 0.1` — the walking skeleton

```
/session 0.1
```

Claude read the checklist, skimmed the spec sections Session 0.1 cited, and built
*exactly* that slice — the `snip/` package, `GET /health`, `POST /shorten` (which
persists a row and returns a code), and two tests. Then it ran the session's
**Verify**:

```bash
curl -s http://127.0.0.1:8080/health
# => {"status": "ok"}
curl -s -X POST http://127.0.0.1:8080/shorten -d '{"url":"https://anthropic.com"}'
# => {"code":"QAWQRo","short_url":"http://127.0.0.1:8080/QAWQRo","url":"..."}
# row present in snip.db
```

…and **stopped**. No commit yet — I get to confirm the behavior first.

### 3. `/finalize` — gate, sync, commit

```
/finalize
```

Claude ran the full test suite (`python -m unittest discover -v`) until green,
then updated the three docs to match reality: ticked Session 0.1's boxes in the
checklist, flipped the built files from `⬜` to `✅` in `CLAUDE.md`, created the
`README.md`, and left the SPEC unchanged (the implementation matched the design).
Then it committed:

```
feat: Session 0.1 — health check + shorten-and-store
```

> Notice `app.py` became `🔩` (partial) not `✅` — the redirect route was still
> owed to Session 0.2. That honesty in `CLAUDE.md` is the point.

### 4. Repeat: `/session 0.2` → `/finalize`

The same loop, one more turn:

```
/session 0.2        # add GET /{code} redirect + its test, run Verify
/finalize           # suite green, tick boxes, flip glyphs, commit
```

Verify showed the redirect working:

```bash
curl -s -i http://127.0.0.1:8080/<code>
# HTTP/1.0 302 Found
# Location: https://anthropic.com
```

`/finalize` marked **Phase 0 complete** in `CLAUDE.md` and committed
`feat: Session 0.2 — redirect`. The app now does the full round-trip.

> Real builds are messy, and that's fine: during 0.2's Verify a stale server from
> the previous run was still bound to the port and served the old behavior. The
> Verify step is exactly what surfaced it — I killed the stale process and
> re-ran. That's the loop working, not failing.

### The result: a git history that tells the story

```
feat: Session 0.2 — redirect
feat: Session 0.1 — health check + shorten-and-store
docs: capture snip URL-shortener SPEC, DEV-CHECKLIST, CLAUDE.md
chore: set up the build loop (spec-and-checklist skill, /session, /finalize)
```

Each commit is one green, verified slice. You can read the project's growth top
to bottom.

---

## Try it yourself

1. Copy the `.claude/` directory from this repo into a fresh repo.
2. Have a design chat with Claude about what you want to build, then run
   `/spec-and-checklist`.
3. Run `/session 0.1`, watch its Verify, then `/finalize`.
4. Repeat `/session` → `/finalize` down the checklist.

The whole discipline is: **design once, build in thin verifiable slices, and let
the finalize step keep the docs honest.** The three documents mean you (and
Claude) never lose the plot on a long project.

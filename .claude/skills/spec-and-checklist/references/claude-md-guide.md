# Writing the CLAUDE.md

The CLAUDE.md is the **live map of what exists** for a service — the file Claude Code
auto-loads into context every session so it can jump straight to the relevant files instead
of re-reading the whole codebase. It is the third member of the set, and the one that keeps
the other two honest during the build.

## How the three documents tie together

They are a loop, not three separate artifacts:

| Document | Answers | Volatility |
|---|---|---|
| **SPEC** | *What is true* — the design and every "why". | Stable; changes only when the design changes. |
| **DEV-CHECKLIST** | *What to build next, and how to prove it.* | Consumed top-to-bottom; boxes get ticked. |
| **CLAUDE.md** | *What exists right now* — the map of built code + conventions. | Updated every session as code lands. |

The build loop: read the **CHECKLIST** to see which session we're on → skim the **SPEC**
sections it cites → open only the files the **CLAUDE.md** inventory points at → build the
slice → run its Verify → run the **session-finalize command** (`/finalize` in the KaaraCode
convention; a project may name it otherwise) which gets tests green, ticks the checklist,
syncs the spec if the design drifted, and **flips this file's inventory glyphs and appends
the new detail**. The CLAUDE.md is what makes "open only what you need" possible, and the
finalize command is what stops it from going stale.

So when you first generate the CLAUDE.md it is mostly a **scaffold of what *will* exist** —
every planned module listed as not-started, keyed to the session and spec section that
builds it. As sessions complete, it fills in.

## Document structure

```
# <Product> <Layer> — Claude Code working notes

<one paragraph: this file is auto-loaded every session; it's the map of what exists;
 kept current by /finalize (or the project's finalize command).>

## How to start a build session (READ THIS FIRST)
1. Read the progress tracker — <link to DEV-CHECKLIST>; it's the source of truth for
   which session we're on. The first section with unchecked [ ] boxes is where we are.
2. Skim the spec section(s) the session cites (§N, TD-###) — <link to SPEC>.
3. Open ONLY the modules the session touches (use the inventory below) + their direct
   collaborators. Don't read the whole codebase.
4. <project default toggles while building — e.g. FAKE_LLM=true, local fixtures,
   storage_backend=local — flip to real only in a Verify step.>
5. When the session passes its Verify, run /finalize to get the suite green, sync the
   checklist + README + SPEC + this file, and commit/push.

## Conventions
<the load-bearing rules a builder must not violate — see below>

## Module inventory
Status: ✅ built · 🔩 stub/partial · ⬜ not started. Update via /finalize.
<directory-grouped list; one line per file: path, glyph, one-line purpose, (§ref / Session)>

## Build status snapshot
<plain-language "you are here": which phases are done, what works end-to-end today,
 anything deferred, and the Next session.>
```

### Header + "How to start a build session"

Four to six numbered steps, in this exact spirit: **checklist is source of truth →
spec for detail → inventory to scope reading → project build-mode defaults → finalize on
green.** Step 1 must name the checklist as the source of truth for *which session we're on*.
The last step must name the finalize command and what it keeps in sync. Link the SPEC and
CHECKLIST with real relative paths.

### Conventions

The 5–10 rules a builder must not violate — the ones that, if broken, produce code that
passes tests but is wrong for this system. Pull them from the spec's Design Principles,
Cross-cutting concerns, and Technical Debt. Good conventions are specific and enforceable:

- **Stack in one line** — the languages/frameworks/datastores, and what arrives later.
- **Runtime shape** — e.g. "two roles from one image: `api` and `worker`"; where logic
  belongs vs. where it's merely wrapped (activities/consumers/handlers).
- **How to run tests** — the *exact* command, and where it runs (e.g. "inside the
  container: `docker-compose exec -T <svc> pytest -q`; never against the host").
- **Invariants** — append-only ledgers, guarded state transitions, idempotency keys,
  tenant-scoping rules — whatever the spec makes load-bearing.
- **Scope guard** — e.g. "MVP is standalone (TD-002); don't touch other services."
- **Commit style** — the exact prefix, e.g. `feat(<service>): Session X.Y – <summary>`.

State them as rules, not prose. Each should be checkable.

### Module inventory

The heart of the file: a directory-grouped list so a builder finds the right file without
opening ten. One line per file — **path · status glyph · one-line purpose · (§spec-ref /
Session that builds it)**. Group by top-level dir (`api/`, `core/`, `db/`, `pipeline/`,
`tests/`, …), matching the spec's Project Structure section exactly so the two never diverge.

```
### core/ — domain + clients
- `config.py` ⬜ — pydantic-settings (database_url, temporal_*, storage_backend) (Session 0.1)
- `parser.py` ⬜ — frontmatter split → ParsedSkill (§6.1, Session 1.1)
- `storage.py` ⬜ — ObjectStore ABC + LocalFileStore + S3ObjectStore (§6.5)
```

Glyph legend, always present: **✅ built · 🔩 stub/partial · ⬜ not started.** At generation
time (before any code) nearly everything is ⬜ — that's correct; the inventory is a
forward-looking map keyed to the sessions that will fill it. As `/finalize` runs each
session, it flips glyphs and enriches the one-liners with what actually shipped (like a
sibling service's CLAUDE.md accretes "(Session 5.1)" notes on the lines it touched).

### Build status snapshot

A short plain-language "you are here" at the bottom: which phases/sessions are complete,
what works end-to-end today, anything deferred out of order, and — always — the **Next**
session. This is the fastest orientation for a returning builder and the first thing
`/finalize` updates.

## Generating the initial CLAUDE.md from the spec

Derive it mechanically from the spec + checklist you just wrote, so the three stay stitched:

1. **Header + start-session steps** — fill the links and the project's build-mode defaults.
2. **Conventions** — distill from Design Principles, Cross-cutting concerns, Technical Debt.
   Include the exact test command and commit prefix; the builder shouldn't have to guess.
3. **Inventory** — transcribe the spec's Project Structure tree into the grouped list, every
   entry ⬜, each annotated with the `(§ref / Session)` that builds it. This is the payoff:
   the map exists before the code, so even Session 0.1 is "open only what you need."
4. **Snapshot** — "Phase 0 not started. Scaffolded from SPEC + checklist; no code yet.
   Next: Session 0.1 — <name>."

Save it at the service root as `CLAUDE.md` (sibling to the `documents/` folder holding the
SPEC and checklist), matching where sibling services keep theirs.

## Style notes

- Terse. Every line earns its place; this file is read in full, every session.
- One line per module — if a file needs a paragraph, that belongs in the spec, not here.
- Link, don't duplicate. Point at spec sections (`§6.4`) and checklist sessions rather than
  restating design or tasks — the CLAUDE.md is an index, not a third copy.
- Keep glyphs and `(Session X.Y)` tags consistent; they're what `/finalize` mechanically
  updates, so a stable format keeps those edits clean.

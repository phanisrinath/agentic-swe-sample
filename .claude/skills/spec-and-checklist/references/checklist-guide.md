# Deriving the DEV-CHECKLIST

The checklist turns the spec into an ordered build plan for Claude Code. Its organizing unit is
the **session**: one Claude Code sitting that ships one **testable vertical slice** and ends
with a **Verify** step. The reader works one session per sitting and doesn't advance until
Verify passes. Everything below serves that loop.

## Table of contents

- [The unit that matters: a session](#the-unit-that-matters-a-session)
- [Document structure](#document-structure)
- [How to decompose a spec into phases and sessions](#how-to-decompose-a-spec-into-phases-and-sessions)
- [Writing Verify steps](#writing-verify-steps)
- [Session anatomy (template)](#session-anatomy-template)
- [Cross-referencing the spec](#cross-referencing-the-spec)

## The unit that matters: a session

A well-formed session passes all of these tests. If one fails, re-scope it.

- **Vertical, not horizontal.** It delivers behavior that cuts through whatever layers it needs
  (route → logic → storage), not a single layer in isolation. "Upload a file and see it land in
  the object store and a DB row" is a slice. "Write all the SQLAlchemy models" is a layer —
  fold it into the first slice that needs those models.
- **Independently verifiable.** There is a concrete thing a human can run at the end and watch
  succeed. If you can't write that command, the session isn't a slice yet.
- **One sitting.** Small enough to finish, verify, and commit in a single focused Claude Code
  session. If it sprawls across many unrelated files and concerns, split it.
- **Forward-dependent.** It builds on earlier sessions and is built on by later ones. Order so
  dependencies only ever point backward.

The very first sessions are the **walking skeleton**: the thinnest end-to-end path that runs
(project scaffold + health check, then one route that persists one row and reads it back).
Prove the plumbing before adding intelligence.

## Document structure

```
# <System> – Development Checklist
## <one-line: phase-wise build plan for Claude Code>

<How-to-use preamble: one session per sitting; give Claude Code the SPEC + this checklist;
 every session ends with Verify; don't advance until it passes.>

## Phase 0 – <name>
**Goal:** <what works end-to-end when this phase is done>

### Session 0.1 – <name>
- [ ] task referencing spec (§N) and naming files to create
- [ ] ...
**Verify:**
```<lang>
<concrete commands + expected result>
```

### Session 0.2 – ...

**Phase 0 Checkpoint:** <what now works end-to-end, in plain language>

## Phase 1 – ...
...

## Quick Reference – what to tell Claude Code per session
<a template prompt the user pastes at the start of each session>

## Session Dependency Map
<ASCII graph of session ordering>
```

Close with a sizing note (~N sessions; rough calendar estimate at 1–2 sessions/day).

## How to decompose a spec into phases and sessions

1. **Trace the data-flow spine (spec §Data Flow).** The main end-to-end path is your backbone.
   Each stage along it becomes one or more sessions, in flow order.
2. **Phases group sessions into end-to-end-meaningful milestones.** A phase should end with a
   checkpoint you can state as "you can now do X end to end." Typical arc:
   - **Phase 0 – Skeleton:** scaffold, config, health check, base data model. Everything starts
     and talks to each other.
   - **Phase 1 – Thin happy path:** the simplest complete slice through the spine (e.g.
     ingest → store → basic read), no intelligence yet — "the plumbing works end-to-end."
   - **Phases 2..n – Thicken:** add one meaningful capability per phase (extraction, then
     resolution, then richer retrieval…), each phase a coherent milestone.
   - **Late phases:** connectors/integrations, admin surfaces, then testing/hardening/docs.
3. **Cut sessions so each is one verifiable slice.** Within a phase, a session is the smallest
   chunk that produces something runnable. Prefer more, smaller sessions over few large ones —
   a reader would rather verify often than debug a giant step.
4. **Sequence for forward dependencies**, and add a **continuity note** where a session needs
   setup a prior session didn't do (e.g. "Sessions 0.1–1.1 didn't add the parsing libraries;
   the first tasks here bring them in").
5. **Map deferred/hard decisions to sessions.** If the spec's Technical Debt or a tricky choice
   is resolved by a particular session, say so and reference the `TD-00x` id.

Rough sizing: most real systems land around 20–30 sessions across 5–7 phases. Don't pad, don't
compress — let the spine and the "one verifiable slice" rule set the count.

## Writing Verify steps

The Verify step is what makes the plan trustworthy. Rules:

- **Runnable and observable.** A real command (or click-path) plus the expected result. Not
  "verify it works" — show *how* and *what success looks like*.
- **Proves the slice end-to-end**, not just that code exists. Hit the actual behavior: call the
  endpoint and check the response; query the DB and check the row; run the CLI and check stdout.
- **Includes expected output** so the reader knows pass from fail at a glance.
- **Matches the project type:**
  - *API / backend:* `curl` the endpoint; `psql`/DB query to confirm persisted state; check
    worker/queue logs or a workflow UI.
  - *Frontend / mobile:* the click-path and the visible result ("click Submit → row appears in
    the list, toast shows 'Saved'"); a component or screenshot test.
  - *CLI / library:* run the command / call the function with sample input; assert on the output.
  - *Data / ML:* run the job on a sample; inspect the output artifact or metric.
- **When a session writes tests, list them.** If the spec calls for tests in a session, the
  Verify step names the test files/cases and the run command (e.g. `pytest tests/test_route.py`).

Good Verify (API session):
```bash
curl -X POST "http://localhost:8080/api/v1/$CID/upload" -F "file=@sample.pdf"
# Returns {"doc_id": "...", "status": "uploaded"}
# File exists at ./data/$CID/bronze/<doc_id>/sample.pdf
# Row exists: docker compose exec postgres psql -c "SELECT id,status FROM documents;"
```

Weak Verify (don't do this): "Run the app and make sure upload works."

## Session anatomy (template)

```markdown
### Session <P.N> – <short imperative name>

> Continuity note (only if needed): <what earlier sessions left undone that this one assumes>.

- [ ] <task> — create/modify `<path>` per spec §<N>
- [ ] <task> — ...
- [ ] Write test(s): `tests/<...>` covering <cases>   (when the spec asks for tests here)

**Verify:**
` ``<lang>
<commands>
# <expected result, explicitly>
` ``
```

## Cross-referencing the spec

The checklist and spec are a pair; keep them stitched:

- Reference spec sections by number in tasks (`per spec §18`) so the builder can jump to the
  authoritative detail instead of duplicating it here.
- Reference Technical Debt ids (`TD-001`) when a session resolves or works around one, and echo
  it in the Verify step ("verify long documents now produce intents from deep sections —
  TD-001").
- Name exact file paths from the spec's Project Structure section, so "create the router" reads
  as "create `pipeline/agents/router.py`".
- End each phase with a **Checkpoint** that restates, in plain language, the capability the phase
  unlocked — the reader's confirmation that the vertical slices have added up to something whole.

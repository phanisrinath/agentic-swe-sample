---
name: spec-and-checklist
description: >-
  Capture a system design that's been discussed into three coupled documents: a technical
  SPEC (the full architecture and design), a DEV-CHECKLIST (a phase-by-phase,
  session-by-session build plan where every session is a testable vertical slice), and a
  CLAUDE.md (the live, auto-loaded map of what exists, kept current each session). Use this
  whenever the user has been designing or discussing a system, feature, or service and wants
  to write it up, "capture this", "turn this into a spec", "make a build plan / dev checklist",
  "plan the implementation session by session", or wants a spec plus an incremental,
  Claude-Code-friendly development plan — even if they don't say the word "spec". Works for any
  software project (backend, frontend, mobile, CLI, data/ML pipelines). Produces three Markdown
  files; the checklist and the CLAUDE.md are both derived from the spec and cross-reference it.
---

# Spec & Dev-Checklist Generator

Turn a design discussion into three documents that work together:

1. **The SPEC** — the complete technical specification. What we're building and *why* every
   decision was made. The stable reference the whole build points back to.
2. **The DEV-CHECKLIST** — a build plan decomposed into **phases → sessions**, where each
   *session* is one Claude Code sitting that ships a **testable vertical slice** and ends with
   a concrete **Verify** step. It's derived from the spec and cross-references it (`§4`, `TD-001`).
3. **The CLAUDE.md** — the service's auto-loaded **map of what exists**: how to start a session,
   the load-bearing conventions, and a module inventory whose status glyphs get flipped as code
   lands. Derived from the spec's Project Structure and Principles; kept current every session by
   the finalize command (`/finalize`).

The three are one loop: the spec says *what is true*, the checklist says *what to build next and
how to prove it works*, and the CLAUDE.md says *what exists right now*. Always produce the spec
first, then derive the checklist and the CLAUDE.md from it — that ordering is what lets both
reference spec sections and keeps the build honest. See `references/claude-md-guide.md` for how
the three tie together during development.

## The core philosophy (internalize this before writing)

The whole point of the checklist is **incremental, vertically-sliced, testable** development.
Encode these ideas in everything you generate:

- **Vertical slices, not horizontal layers.** A session delivers a thin end-to-end path a human
  can exercise ("upload a file → it's stored → row appears in the DB"), not an isolated layer
  ("build all the data models"). Each slice touches whatever layers it needs and produces
  observable behavior.
- **Every session ends with a Verify step that a human can actually run** and watch succeed —
  a curl command, a psql query, a pytest run, a CLI invocation, a UI click-path. If you can't
  write a concrete Verify step for a session, the session is scoped wrong: it's not a slice yet.
- **Walking skeleton first.** The earliest sessions stand up the thinnest possible end-to-end
  path (health check, one route that persists one row). Later sessions thicken it. Never
  big-bang; never "and in the final session it all comes together."
- **Each session builds on the last.** Order sessions so dependencies flow forward, and note
  continuity where a later session needs setup an earlier one skipped.
- **Phase checkpoints.** After a group of related sessions, state plainly what now works
  end-to-end. This is the reader's "you are here" marker.

## Workflow

### 1. Gather the design from the conversation

This skill is usually invoked after a design has been discussed. Reconstruct it from the
conversation first — the problem, the chosen approach, the stack, the components, the data,
the constraints, what's explicitly out of scope. Read any files or links referenced.

Then fill the gaps. Don't interrogate — ask only the questions whose answers you genuinely
can't infer and that change the documents. High-value gaps are usually:

- **Scope boundary** — what's explicitly *out* of V1/this version? (A spec without an
  out-of-scope list invites scope creep.)
- **The hard technical decisions and their rationale** — every non-obvious tech choice needs a
  *why*, because the "why" is what makes the spec worth keeping.
- **Non-functional constraints** — scale, latency, cost, security, multi-tenancy, compliance —
  whichever apply.
- **Deferred decisions** — things knowingly punted. These become the Technical Debt section.

If the design is thin, say so and offer to flesh it out with the user before writing, rather
than inventing architecture and presenting it as decided.

### 2. Write the SPEC

Read `references/spec-guide.md` for the section-by-section structure, the writing style, and
the Technical Debt convention. The spec is stack-agnostic in *structure* but concrete in
*content* — name the actual technologies, show illustrative (not exhaustive) code/schema,
justify choices in prose, use tables for comparisons.

Ask the user where to save it (default: alongside the project, e.g.
`documents/<NAME>-SPEC.md` or a path they name). Match the project's existing doc conventions
if there are any.

### 3. Derive the DEV-CHECKLIST from the spec

Read `references/checklist-guide.md` for how to decompose the spec into phases and sessions,
size sessions, and write Verify steps that fit the project type. The checklist must trace back
to the spec: sessions reference spec sections (`§9`) and Technical Debt items (`TD-001`) so a
reader always knows which part of the design a session implements.

### 4. Derive the CLAUDE.md from the spec

Read `references/claude-md-guide.md`. Generate the service's `CLAUDE.md` at the project root
(sibling to the `documents/` folder holding the spec + checklist), so it's auto-loaded every
session. It has four parts: the *how to start a session* steps (checklist is source of truth →
spec for detail → inventory to scope reading → build-mode defaults → run the finalize command on
green), the load-bearing **conventions** (distilled from the spec's Principles, Cross-cutting
concerns, and Technical Debt — include the exact in-container test command and commit prefix),
the **module inventory** (transcribe the spec's Project Structure into a glyph-tagged list, every
entry `⬜` and keyed to the `(§ref / Session)` that builds it), and a **build status snapshot**
naming the Next session. It starts as a forward-looking scaffold; the finalize command flips
glyphs and enriches lines as sessions land. This is what makes "open only what you need" real and
keeps the spec and checklist stitched to the actual tree during development.

### 5. Hand off

Tell the user what you created and where. Point out the entry point (Phase 0, Session 0.1) and
remind them the intended usage is: feed Claude Code the SPEC + the checklist, work one session
per sitting, don't advance past a session until its Verify step passes, and run the finalize
command (`/finalize`) when it does — that gets the suite green, ticks the checklist, syncs the
spec, and updates the CLAUDE.md inventory, keeping all three documents in lockstep.

## Adapting to project type

The structure holds for any software, but the concrete bits flex:

- **Backend / API / pipeline** — Verify with curl, psql/DB queries, worker logs, Temporal-style
  workflow UIs. Data schema section is central.
- **Frontend / mobile** — Verify with click-paths, visible UI states, component/screenshot tests.
  "Data schema" becomes state shape / component tree; "API design" becomes routes + props.
- **CLI / library** — Verify by running the command / calling the API and checking output.
  "API design" becomes the command surface or public interface.
- **Data / ML** — Verify by running the job on sample data and inspecting outputs/metrics.

When a spec section doesn't apply to the project, omit it rather than padding. When the project
needs a section these guides don't name, add it — the guides are the common core, not a cage.

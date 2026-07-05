# Writing the SPEC

The SPEC is the durable technical reference for a system: what it is, what it does, how it's
built, and — critically — *why every non-obvious decision was made that way*. Someone joining
the project should be able to read it and understand the design without archaeology. Someone
building it (human or Claude Code) should find every question they hit already answered here.

## Table of contents

- [Guiding qualities](#guiding-qualities)
- [Section structure](#section-structure)
- [The Technical Debt convention](#the-technical-debt-convention)
- [Writing style](#writing-style)

## Guiding qualities

- **Decisions with rationale, not just declarations.** "We use Postgres" is weak. "We use
  Postgres (pgvector) for the claim ledger and vector store; sufficient for V1 scale of
  thousands of chunks/customer, migrate to a dedicated vector DB if scale demands" is a spec.
  The rationale is the asset — it's what stops the same debate from happening three more times.
- **Concrete, but illustrative.** Name real technologies, show real schema, show real endpoint
  shapes. But code snippets are illustrations of intent, not the implementation — show the
  interface/pattern, not every line. A reader should grasp the shape in seconds.
- **Tables for comparison and enumeration.** Tech choices, model/component matrices, endpoint
  lists, and schema all read better as tables than prose.
- **Scope is a first-class section.** An explicit out-of-scope list is as important as the
  in-scope list; it's the load-bearing wall against scope creep.
- **Numbered top-level sections + a table of contents.** The checklist references sections by
  number (`§9`), so top-level sections must be stably numbered.

## Section structure

Include the sections that apply to the project; omit those that don't; add project-specific
ones as needed. This is the common core, ordered as it typically flows. Number the top-level
sections and open with a table of contents.

1. **Title + status block** — name, one-line description, status (e.g. "Final for
   development"), date, version. Sets the document's authority.

2. **Purpose & Design Principles** — what this system is *for*, in a few sentences, then the
   3–5 principles that govern every downstream decision. Principles are the tie-breakers for
   later debates ("cost-centricity: every call uses the cheapest model that works"). Make them
   opinionated and specific to this system, not generic platitudes.

3. **Scope** — `In scope` and `Explicitly out of scope` as two lists. The out-of-scope list is
   where you record what was consciously deferred so no one assumes it's missing by accident.

4. **Technology Stack** — a table: `Concern | Choice | License | Notes/Rationale`. One row per
   major technology. The Notes column carries the *why* and any portability/abstraction
   contract. Follow the table with short subsections on the genuinely contested choices
   ("Why X over Y") — these prevent re-litigation.

5. **Interfaces / API design** — the external surface. For a service: endpoints grouped by
   concern, with method, path, purpose, and request/response shape. For a CLI: the command
   surface. For a library: the public API. For a UI: routes + key screens. Show enough shape
   that a consumer could code against it.

6. **Data Flow** — how a request/document/event moves through the system end to end. A numbered
   sequence or a diagram. This is the spine the checklist's vertical slices are cut from.

7. **Component design** — one subsection per major component (the parser, the extractor, the
   resolver, the retriever…). For each: its responsibility, its inputs/outputs, the key
   algorithm or pattern, and illustrative code/schema. This is the bulk of the spec.

8. **Data model / State** — the persistent shape of the system. DB schema (tables, columns,
   keys, indexes) for a backend; state tree/store shape for a frontend; file/format for a
   pipeline. Be precise here — ambiguity in the data model is the most expensive kind.

9. **Project structure** — the directory tree, annotated. Tells the builder where every piece
   lives, so sessions can say "create `pipeline/agents/router.py`" unambiguously.

10. **Cross-cutting concerns** — the ones that apply: multi-tenancy/isolation, security & auth,
    observability, error handling & resilience, cost model, performance budgets, evaluation.
    Each is a short subsection stating the approach and where it's enforced in code.

11. **Future roadmap** — what comes after this version. Keeps the out-of-scope items from
    looking like oversights and shows the direction of travel.

12. **Technical Debt** — see below. Always last; it's the honest ledger of what was punted.

## The Technical Debt convention

A distinctive, high-value section. It's the honest record of limitations and deferred
decisions — acceptable for now, but written down so they're addressed deliberately, not
rediscovered in production. The checklist references these by ID (`TD-001`) when a session
resolves or works around one.

Give each item a stable ID and a consistent shape:

```markdown
### TD-001 — <one-line title of the limitation>

**Component:** <files/sections affected>

**Status:** OPEN | RESOLVED (— how, if resolved) | ACCEPTED FOR V1

**Description:** What the limitation is and why it exists.

**Impact / Risk:** What breaks or degrades because of it, and for whom.

**Options for remediation:** A short table or list of candidate fixes with trade-offs.

**Resolution trigger:** The condition under which this must be addressed
(e.g. "before ingesting any customer whose data looks like X").
```

When a debt item gets resolved during the build, flip its Status to **RESOLVED** with a note on
how, and keep the original description — the history is useful. (In the reference example,
TD-001 was resolved by routing per-chunk and unioning results, and the checklist's Session 2.2
implements exactly that.)

## Writing style

- Lead with the decision, then the reasoning. Readers scan for the "what" and stay for the "why".
- Prefer tables for anything enumerable or comparable.
- Keep code illustrative — show the interface, the pattern, the schema; not the full body.
- Explain trade-offs honestly, including the cost of the chosen path. A spec that only lists
  upsides isn't trusted.
- Write for a competent engineer (or Claude Code) who wasn't in the room. Every "obviously we'd
  do X" is a landmine — spell it out.

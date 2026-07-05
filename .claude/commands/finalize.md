---
description: Finalize a session — full test suite green, then sync the checklist/README/SPEC/CLAUDE.md, then commit. Run this yourself after the session's Verify has passed.
---

Finalize the session we just worked on: prove the tests pass, bring the four
living docs in sync with what was actually built, and commit.

> **This is a pre-commit regression gate, not a replacement for Verify.** It runs
> the *full* automated suite to guard the whole tree before shipping. It assumes
> I've already run the session's **Verify** block — which often includes
> behavioral checks it can't reproduce (a `curl`, a CLI invocation, a click-path).
> Do not re-do that behavioral verification; just ensure nothing across the
> project regressed and that the tree is green before committing.

Work the steps **in order**. Do not skip ahead, and do not commit until the suite
is green.

## 0. Identify the session

1. `git status` and `git diff --stat` to see what changed this session.
2. Open `docs/DEV-CHECKLIST.md` and find the session whose tasks those changes
   implement (the first with unchecked `[ ]` boxes that match the diff).
3. State "Finalizing **Session <P.N> — <name>**" and the files you'll touch. If
   it's ambiguous which session, ask me before proceeding.

## 1. Get the suite green

Run the project's full automated test suite (the command is in `README.md` /
`CLAUDE.md`).

- **Loop until green.** On failure: read the traceback, fix the code or test, and
  re-run. Repeat until the suite exits 0.
- This is the *full* suite, not just this session's tests — it catches
  regressions in modules the session didn't touch.
- If a failure is a genuine spec gap (not a bug), note it — you'll reflect it in
  the SPEC in step 2, not paper over it.
- Do **not** advance to step 2 while any test is red. Paste the final green test
  summary into the chat.

## 2. Sync the four docs to what was built

Update only what this session changed; keep edits tight and factual.

- **DEV-CHECKLIST** (`docs/DEV-CHECKLIST.md`): tick every completed `[ ]` → `[x]`
  for this session. If the session's **Verify** block drifted from the real
  commands, correct it. Do not check boxes for work not actually done.
- **README** (`README.md` — create if missing): keep the run/use instructions and
  the test command accurate for the current state.
- **SPEC** (`docs/SPEC.md`): only if the implementation deviated from the design —
  record the deviation and resolve/annotate the relevant `TD-###`. If nothing
  deviated, say so and leave it unchanged.
- **CLAUDE.md** (repo root): flip the module inventory glyphs for files this
  session built (`⬜` → `✅`, or `🔩` for partial), enrich those one-liners with
  what actually shipped, and update the **build status snapshot** (what works
  end-to-end now + the Next session). Follow the format already in the file.

Show a short diff summary of each doc you touched.

## 3. Commit

Only after steps 1–2 are done and the suite is green.

```bash
git add -A
git status                                  # confirm what's staged
```

Commit on the **current branch** (do not switch branches) with a Conventional
Commit summarizing the session, e.g.:

```
feat: Session <P.N> — <name>

- <one line per notable change>
- tests green (<test command>)
- checklist/README/SPEC/CLAUDE.md synced

Co-Authored-By: Claude Opus 4.8 <noreply@anthropic.com>
```

If a remote is configured, `git push` (use `git push -u origin <branch>` if the
branch has no upstream) and report the pushed commit hash. If there's no remote,
say so and stop after the local commit.

## Guardrails

- Never commit with red or skipped-as-failing tests. Green means exit 0.
- Never `git commit --no-verify` or force-push unless I explicitly ask.
- Commit on the current branch; don't switch branches.

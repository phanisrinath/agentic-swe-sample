---
description: Start a dev session — implement one checklist session's vertical slice and run its Verify. Does not commit; that's /finalize.
argument-hint: <P.N>   e.g. 0.1
---

We are starting **Session $ARGUMENTS** of the build. The conventions and the
file-layout map are in `CLAUDE.md` (already loaded).

1. Read `docs/DEV-CHECKLIST.md` and locate **Session $ARGUMENTS**. If
   `$ARGUMENTS` is empty or matches no session, list the sessions that still have
   unchecked `[ ]` boxes and ask me which one — don't guess.
2. Skim the SPEC sections (`§N`) and `TD-###` ids that session cites in
   `docs/SPEC.md`. Open **only** the modules the session touches (use the
   `CLAUDE.md` inventory) plus their direct collaborators — not the whole
   codebase.
3. Implement **exactly** that session's checklist tasks: the thin vertical slice,
   nothing borrowed from a later session. Create/modify the files named in the
   tasks, at the paths the spec's Project Structure gives.
4. Honor the guardrails in `CLAUDE.md`: match the conventions already established
   in the code, and keep the slice as small as the checklist says — resist
   gold-plating.
5. Run the session's **Verify** block and show me the output so I can confirm it
   passed.

Then **stop**. Do not tick checklist boxes, do not start the next session, and do
not commit — once I've confirmed Verify passed I'll run `/finalize`, which gates
on the full test suite, syncs the docs, and commits.

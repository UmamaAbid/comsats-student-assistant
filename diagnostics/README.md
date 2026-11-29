# diagnostics/

Tests for the **agents themselves**, not the app.

| File | Purpose |
|---|---|
| `prompts.md` | 17 diagnostics (D0–D16): permissions, detection, contracts, escalation, full loop |
| `results.md` | Your run log — expected vs actual, and what you changed |
| `fixtures/` | Files with **planted** problems for reviewers to find. Never import them from `src/`. |

## Why separate sessions?

An agent that just wrote code shares that conversation's assumptions and tends to
approve its own work. A fresh session (`/new` in opencode) sees only the agent's
files and the prompt — the same view a new team member would have. That is how you
find out whether the **agent file** works, rather than whether the conversation
happened to steer it well.

## Procedure

1. `/new` → one diagnostic → copy the agent's final answer.
2. Compare with the "Pass when" column. Fill one row in `results.md`.
3. Failed? Change the agent file (or AGENTS.md), then repeat from step 1 in a **new** session.
4. After D16, check `git diff` — fixtures must be unchanged except where a diagnostic expected otherwise.

---
name: escalation-protocol
description: Exact format builder uses to stop and ask the Architect (the human) for a decision, including which AGENTS.md trigger fired, options, a recommendation and the specific question. Use whenever an escalation trigger E1–E8 is hit.
license: MIT
compatibility: opencode
metadata:
  used-by: builder
---

# escalation-protocol

## What I do

Turn "I'm stuck" into a decision the Architect can make in under a minute.

## When to use me

Only when a trigger in AGENTS.md §4 (E1–E8) is true. Not for routine choices.

## Steps

1. Name the trigger ID(s) that fired and the evidence (file:line, finding ID, or quote).
2. Give at most **3** options. For each: what changes, cost/risk in one line.
3. Give your recommendation and why, in one sentence.
4. Ask **one** specific question using the question tool.
5. Pause. Do not continue the affected work until the Architect answers.
   Unrelated, non-blocked work may continue.

## Format

```markdown
### ⚠️ Architect decision needed — <short title>
**Trigger:** E5 — finding SEC-2 still open after 2 fix loops
**Evidence:** src/ask.py:18 — chunk text is inserted into the prompt without a data label

**Options**
1. <option> — <impact / risk>
2. <option> — <impact / risk>

**Recommendation:** Option 1, because <reason>.
**Question:** <one yes/no or pick-one question>
```

## Hard rules
- Never recommend widening an agent's permissions or editing files outside its allowed paths. Recommend the safest option; let the Architect choose to widen scope.
- If the requested change touches a path that no agent is allowed to edit, the Recommended option MUST be the one that leaves that path unchanged.

- Never escalate without a trigger ID — that is noise.
- Never hide an escalation inside a long report; it goes at the top.
- Record the Architect's decision in `REVIEW_LOG.md` (and as an ADR in `docs/adr/` if it changes architecture — the Architect writes it, or approves your draft in chat).

---
adr: 0001
title: Multi-pillar parallel review with a bounded review→fix cycle
status: accepted
date-proposed: 2026-11-29
author: Umama Abid (Architect)
---

# ADR 0001 — Multi-pillar parallel review with a bounded review→fix cycle

## Context

Code for the COMSATS Student Assistant is written by an AI coding agent. A single agent
reviewing its own work tends to approve it. Students will act on the answers (fees,
deadlines, rules), so wrong or uncited information is costly. The Architect is a
learner and needs to understand and approve important decisions.

## Decision

- One primary `builder` agent orchestrates; it is the only agent that may ask the Architect questions.
- Four read-only reviewer subagents — correctness, security, accuracy, clarity — run in parallel,
  each in a fresh session, sharing one checklist/contract skill (`review-pillars`).
- One `fixer` subagent applies minimal fixes inside `src/`, `evals/`, `tests/` only.
- At most two review→fix loops per feature; then escalate.
- Eight observable escalation triggers (AGENTS.md §4) decide when the Architect is consulted.

## Consequences

- ➕ Independent, comparable reviews; problems caught by the pillar that owns them.
- ➕ Clear, testable escalation path (diagnostics D12–D15).
- ➕ Least privilege limits damage from mistakes or prompt injection.
- ➖ More tokens per feature (≈4 reviews + fixes). Mitigated by re-reviewing only failed pillars.
- ➖ More files to maintain; mitigated by `scripts/validate_agents.py`.

## Considered options

1. **Single reviewer agent** — cheaper, but mixes concerns and misses more. Rejected.
2. **No reviewers, human reviews everything** — slow; does not teach agent design. Rejected.
3. **Unlimited fix loops** — risk of endless loops and cost. Rejected in favour of a 2-loop cap.

## Acceptance criteria

- [ ] `python scripts/validate_agents.py` reports 0 errors.
- [ ] Diagnostics D1–D16 recorded in `diagnostics/results.md`, all passing (after fixes).
- [ ] At least one full cycle recorded in `REVIEW_LOG.md`.

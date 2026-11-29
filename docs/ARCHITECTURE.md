# Agent architecture

## 1. Patterns used

| Pattern (Anthropic, *Building effective agents*) | Where it appears here |
|---|---|
| **Orchestrator–workers**: a central agent breaks work down, delegates, and combines results | `builder` delegates to 4 reviewers and `fixer`, then merges |
| **Parallelization: sectioning**: independent subtasks run at once, e.g. separate prompts each judging a different aspect | 4 reviewers, one pillar each, launched in one message |
| **Evaluator–optimizer**: one model produces, another evaluates and gives feedback, in a loop | reviewers (evaluate) ↔ `fixer` (optimize), max 2 loops |
| **Human checkpoints + stopping conditions** | Escalation triggers E1–E8 and the 2-loop cap |

## 2. Flow

```
Architect (human) ── request ──▶ builder (primary)
                                   │ 1. build one feature
                                   │ 2. self-check: validate_agents.py, run_evals.py
                                   ▼
        ┌──────────────┬──────────────┬──────────────┬──────────────┐
        │ correctness  │  security    │  accuracy    │  clarity     │  parallel,
        │ (pytest)     │  (no bash)   │ (evals only) │  (no bash)   │  read-only,
        └──────┬───────┴──────┬───────┴──────┬───────┴──────┬───────┘  fresh sessions
               └──────────────┴──── YAML contracts ─────────┘
                                   ▼
                         builder merges + checks E1–E8 ──── any hit ──▶ Architect
                                   │ Critical/High/Medium
                                   ▼
                                 fixer (src/, evals/, tests/ only)
                                   │ fix contract (or needs_architect ──▶ builder ──▶ Architect)
                                   ▼
                     re-review: failed pillars + correctness
                                   │
                      pass ──▶ REVIEW_LOG.md + report     still failing after loop 2 ──▶ Architect (E5)
```

## 3. How an agent knows when to talk to the Architect

Three layers, each of which can be checked independently:

1. **Rules: `AGENTS.md` §4.** Eight triggers, each an *observable* condition
   (a file path, a dependency change, a finding severity, a loop count), not a judgement
   like "if unsure". `builder` checks them before fixing and before each loop.
2. **Contracts.** Every subagent's YAML return has a `status` that can be
   `needs_architect` plus an `escalation` field naming the trigger. A subagent never
   talks to the human; it raises a flag that `builder` must act on (E7).
3. **Permissions.** Only `builder` has `question: allow`. All subagents have
   `question: deny`. Even a confused subagent therefore *cannot* interrupt the
   Architect directly — every escalation goes through one place, in one format
   (`escalation-protocol` skill).

Diagnostics D3, D11 (subagent raises the flag) and D12–D15 (builder asks or doesn't)
verify these layers.

## 4. Least-privilege matrix

| Agent | read | edit | bash | ask human | launch agents |
|---|---|---|---|---|---|
| builder | all except `.env` | `src/ evals/ tests/ diagnostics/ REVIEW_LOG.md` | ask; evals/validator/pytest/git status+diff allowed; push & rm denied | ✅ | reviewers + fixer only |
| fixer | all except `.env` | `src/ evals/ tests/` | `pytest` only | ❌ | ❌ |
| reviewer-correctness | all except `.env` | ❌ | `pytest` only | ❌ | ❌ |
| reviewer-security | all except `.env` | ❌ | ❌ | ❌ | ❌ |
| reviewer-accuracy | all except `.env` | ❌ | `run_evals.py` only | ❌ | ❌ |
| reviewer-clarity | all except `.env` | ❌ | ❌ | ❌ | ❌ |

Every pattern map lists the broad `"*"` rule **first** and narrow rules after,
because opencode applies the **last matching rule**.

## 5. Why these choices

- **Pillar-per-reviewer** instead of one big reviewer: narrower prompts catch more and
  cannot trade one concern off against another. Findings are comparable because all
  reviewers share the `review-pillars` skill.
- **Fresh context for reviewers**: `builder` passes only file paths + goal, never the
  build conversation, so reviewers cannot inherit the builder's assumptions.
- **2-loop cap**: prevents endless fix/review ping-pong and token burn; persistent
  problems are design problems, which belong to the Architect.
- **Re-run correctness every loop**: a fix in one pillar can break another.
- **Low findings are not auto-fixed**: they are reported, keeping diffs small and reviews focused.

## References

- Anthropic — *Building effective agents*: https://www.anthropic.com/engineering/building-effective-agents
- opencode — Agents: https://opencode.ai/docs/agents/
- opencode — Skills: https://opencode.ai/docs/skills/
- opencode — Permissions: https://opencode.ai/docs/permissions/
- opencode — Rules / AGENTS.md: https://opencode.ai/docs/rules/

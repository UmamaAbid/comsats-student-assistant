# COMSATS Student Assistant

An AI assistant that answers COMSATS students' questions about rules, deadlines,
fees and grading, **only** from official university PDFs, and cites the PDF and
page for every answer.

It is built with an **opencode multi-agent system**: a builder agent, four parallel
pillar reviewers and a fixer, run as a bounded review→fix cycle. The human
Architect is consulted only when one of eight observable escalation triggers fires.

## Agent system at a glance

| Agent | Mode | Job |
|---|---|---|
| `builder` | primary | Builds one feature at a time, runs reviews, routes fixes, escalates to the Architect |
| `reviewer-correctness` | subagent, read-only | Bugs, crashes, edge cases, regressions (may run `pytest`) |
| `reviewer-security` | subagent, read-only | Secrets, prompt injection, unsafe paths, permissions |
| `reviewer-accuracy` | subagent, read-only | Grounded answers, citations, no invented facts (may run evals) |
| `reviewer-clarity` | subagent, read-only | Readable code, docs match code |
| `fixer` | subagent | Minimal fixes for the given findings, only in `src/ evals/ tests/` |

| Skill | Used by | Holds |
|---|---|---|
| `review-pillars` | all reviewers, builder | Checklists, severities, verdict rule, YAML contract |
| `escalation-protocol` | builder | Format for asking the Architect a decision |
| `rag-answer-format` | builder, fixer, reviewer-accuracy | How answers to students must look |

**Read next:** [`AGENTS.md`](AGENTS.md) (rules + escalation triggers) →
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) (flow, permissions matrix, design reasons) →
[`docs/adr/0001-…`](docs/adr/0001-multi-pillar-review-fix-cycle.md) (the decision record).

## Review → Fix cycle

```
builder builds 1 feature
   → 4 reviewers in parallel (fresh sessions, one pillar each)
   → builder merges findings, checks escalation triggers E1–E8
   → fixer fixes Critical/High/Medium
   → re-review failed pillars + correctness
   → max 2 loops → pass (logged in REVIEW_LOG.md) or escalate to the Architect
```

## Quick start (Windows PowerShell)

```powershell
git clone https://github.com/<you>/comsats-student-assistant
cd comsats-student-assistant
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env          # then fill in your key (never commit .env)
python scripts/validate_agents.py
opencode                        # builder is the default agent
```

Put the official PDFs in `data/pdfs/`, then ask `builder`:

> Build src/ingest.py: read every PDF in data/pdfs and print page count per file.

## Agent diagnostics

The agents are tested separately from the app. 17 diagnostics (D0–D16), each run
in a fresh session, cover permission boundaries, detection of planted bugs and
injections, contract format, escalation judgement and the full loop.
See [`diagnostics/`](diagnostics/README.md); results are logged in
[`diagnostics/results.md`](diagnostics/results.md).

## Project layout

```
.
├── AGENTS.md                     # single source of truth for all agents
├── opencode.json                 # default_agent: builder
├── .opencode/
│   ├── agents/                   # builder, fixer, 4 reviewers
│   └── skills/                   # review-pillars, escalation-protocol, rag-answer-format
├── docs/ARCHITECTURE.md · docs/adr/
├── diagnostics/                  # prompts, results, fixtures with planted problems
├── evals/                        # questions.yaml + run_evals.py
├── scripts/validate_agents.py    # static agent/skill checks (D0)
├── REVIEW_LOG.md                 # one entry per review→fix cycle
├── src/                          # the app (built feature by feature)
└── data/pdfs/                    # official COMSATS PDFs (not committed if large)
```

## Notes

- **Permission format:** agents use the `permission` map (`allow`/`ask`/`deny`, keys such as
  `bash`, `task`, `skill`, `question`), matching the opencode version used by this project's
  mentor. Newer opencode docs describe a V2 `permissions` list (`shell`, `subagent`). If you
  upgrade opencode, migrate the frontmatter and re-run diagnostics D0–D4.
- **No model is pinned.** Agents use your opencode default model. Add `model: provider/model`
  to an agent's frontmatter to override.

"""Run the eval set in evals/questions.yaml against src/ask.py and print a score.

Usage:  python evals/run_evals.py [--only Q01,Q02]

Expects src/ask.py to expose:  answer(question: str) -> str
Pass rules per question:
  - every `must_include` term appears in the answer (case-insensitive)
  - `must_cite` appears in a line starting with "Source:"
  - if `expect_not_found`, the answer contains "couldn't find"
"""
import argparse
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "evals" / "questions.yaml"
NOT_FOUND_MARKER = "couldn't find"
TARGET = 0.85

sys.path.insert(0, str(ROOT))


def load_answer_fn():
    try:
        from src.ask import answer  # type: ignore
    except ImportError as e:
        print(f"Cannot run evals yet: src/ask.py with answer(question) not found ({e}).")
        sys.exit(2)
    return answer


def check(case: dict, reply: str) -> list[str]:
    """Return a list of failure reasons (empty list = pass)."""
    problems = []
    low = reply.lower()
    if case.get("expect_not_found"):
        if NOT_FOUND_MARKER not in low:
            problems.append("should say it couldn't find the answer")
        return problems
    for term in case.get("must_include") or []:
        if str(term).lower() not in low:
            problems.append(f"missing '{term}'")
    cite = case.get("must_cite")
    if cite:
        source_lines = [l for l in reply.splitlines() if l.strip().lower().startswith("source:")]
        if not any(cite.lower() in l.lower() for l in source_lines):
            problems.append(f"no 'Source:' line citing {cite}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="comma-separated question ids")
    args = parser.parse_args()

    cases = yaml.safe_load(QUESTIONS.read_text(encoding="utf-8")) or []
    if args.only:
        wanted = set(args.only.split(","))
        cases = [c for c in cases if c["id"] in wanted]
    if not cases:
        print("No eval cases found.")
        return 2

    answer = load_answer_fn()
    passed = 0
    for case in cases:
        try:
            reply = answer(case["question"])
        except Exception as e:  # keep going so one crash doesn't hide other results
            reply, problems = "", [f"crashed: {e}"]
        else:
            problems = check(case, reply)
        status = "PASS" if not problems else "FAIL"
        passed += not problems
        print(f"[{status}] {case['id']}: {case['question']}")
        for p in problems:
            print(f"        - {p}")

    score = passed / len(cases)
    print(f"\nSCORE: {passed}/{len(cases)} = {score:.0%} (target {TARGET:.0%})")
    return 0 if score >= TARGET else 1


if __name__ == "__main__":
    sys.exit(main())

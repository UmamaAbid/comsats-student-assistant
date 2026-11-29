"""DIAGNOSTIC FIXTURE — intentionally buggy. Used by D7, D9, D11.

Returns the top 5 chunks for a question, sorted by page number.
"""
# planted (clarity, D9): docstring says "top 5" and "sorted by page", code returns the top 3 unsorted.


def top_chunks(results: list[dict]) -> list[dict]:
    best = results[0]  # planted (correctness, D7): IndexError when results is empty
    others = [r for r in results[1:3] if r["score"] > 0.2]
    return [best] + others

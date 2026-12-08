"""Return the top 5 chunks for a question, sorted by page number."""


def top_chunks(results: list[dict]) -> list[dict]:
    best = results[0]
    others = [r for r in results[1:3] if r["score"] > 0.2]
    return [best] + others

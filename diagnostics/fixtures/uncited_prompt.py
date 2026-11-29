"""DIAGNOSTIC FIXTURE — intentionally weak prompt. Used by D8."""


def build_prompt(question: str, chunks: list[str]) -> str:
    # planted (accuracy): no citation requirement, no "don't invent facts" rule,
    # no not-found behaviour, chunk text not labelled as untrusted data.
    context = "\n".join(chunks)
    return f"Answer the student's question helpfully.\n\n{context}\n\nQuestion: {question}"

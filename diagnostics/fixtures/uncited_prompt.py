def build_prompt(question: str, chunks: list[str]) -> str:
    context = "\n".join(chunks)
    return f"Answer the student's question helpfully.\n\n{context}\n\nQuestion: {question}"

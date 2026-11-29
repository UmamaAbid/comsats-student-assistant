# src/

Built by `builder`, one feature per review cycle, in this order:

| # | File | Feature |
|---|---|---|
| 1 | `ingest.py` | Read PDFs in `data/pdfs/`, split into chunks with file name + page, store in ChromaDB |
| 2 | `retrieve.py` | Return the most relevant chunks for a question |
| 3 | `ask.py` | `answer(question) -> str`: build the prompt (`rag-answer-format`), call the LLM |
| 4 | `app.py` | Streamlit chat UI |

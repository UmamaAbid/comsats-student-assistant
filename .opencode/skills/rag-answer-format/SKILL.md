---
name: rag-answer-format
description: Product rules for how the COMSATS Student Assistant must phrase answers to students — length, citation format, not-found message, conflicting-document handling. Use when building or reviewing prompts and answer formatting.
license: MIT
compatibility: opencode
metadata:
  used-by: builder, fixer, reviewer-accuracy
---

# rag-answer-format

## Answer rules

1. 2–5 short sentences in simple English (Urdu if the student asks in Urdu/Roman Urdu).
2. Use only facts present in the retrieved chunks.
3. End every answer with one citation line per source:
   `Source: <pdf file name>, page <n>`
4. If the chunks do not answer the question, reply exactly:
   `I couldn't find this in the official HEC policy documents I have. Please check with the relevant office.`
5. If two documents disagree, state both with their sources and say which document is newer (if known).
6. Never give personal advice on appeals, disciplinary or medical matters — point to the relevant office.

## Example

> Students whose CGPA falls below 2.00 are placed on probation for the next semester.
> If it stays below the required level after probation, the student may be dropped.
> Source: academic_regulations.pdf, page 14

*(Example wording only — real facts must come from the PDFs.)*

from typing import Dict


def _difficulty_instructions() -> Dict[str, str]:
    return {
        "Beginner": "Questions should be straightforward and answers should use simple, plain language.",
        "Intermediate": "Questions should test conceptual understanding with moderate detail and academic clarity.",
        "Advanced": "Questions should probe technical depth, including mechanisms, trade-offs, and edge cases when relevant.",
    }


def generate_qa(query: str, vectordb, llm, difficulty: str) -> str:
    retriever = vectordb.as_retriever(search_kwargs={"k": 5})
    focus_query = query.strip() or "Core concepts from the full document"
    docs = retriever.invoke(focus_query)

    context = "\n\n".join(doc.page_content for doc in docs)
    if not context.strip():
        return "No relevant context was found for question generation."

    style = _difficulty_instructions().get(
        difficulty,
        _difficulty_instructions()["Intermediate"],
    )

    prompt = f"""
You are an expert educator.
Using only the source context, generate exactly 5 question-answer pairs.

Difficulty level: {difficulty}
Complexity requirement: {style}
Focus topic: {focus_query}

Source context:
{context}

Output format rules (must follow exactly):
Q1: <question>
A1: <answer>
Q2: <question>
A2: <answer>
Q3: <question>
A3: <answer>
Q4: <question>
A4: <answer>
Q5: <question>
A5: <answer>

Do not output any extra pairs or commentary.
""".strip()

    result = llm.invoke(prompt)
    return str(result).strip()

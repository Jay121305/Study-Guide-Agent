from typing import Dict


def _difficulty_instructions() -> Dict[str, str]:
    return {
        "Beginner": "Use simple language, short sentences, and avoid jargon. Explain concepts in an intuitive way.",
        "Intermediate": "Use a standard academic tone with clear terminology and concise explanations.",
        "Advanced": "Provide technical depth, precise terminology, and nuanced details suitable for advanced learners.",
    }


def summarize(query: str, vectordb, llm, difficulty: str) -> str:
    retriever = vectordb.as_retriever(search_kwargs={"k": 5})
    focus_query = query.strip() or "Comprehensive overview of the entire document"
    docs = retriever.invoke(focus_query)

    context = "\n\n".join(doc.page_content for doc in docs)
    if not context.strip():
        return "No relevant context was found for summarization."

    style = _difficulty_instructions().get(
        difficulty,
        _difficulty_instructions()["Intermediate"],
    )

    prompt = f"""
You are an expert teaching assistant.
Create a focused study summary using only the provided source context.

Difficulty level: {difficulty}
Writing style requirement: {style}
Focus topic: {focus_query}

Source context:
{context}

Instructions:
1. Provide a clear, structured summary.
2. Emphasize core concepts, key relationships, and practical understanding.
3. Do not invent facts that are not in the source context.
""".strip()

    result = llm.invoke(prompt)
    return str(result).strip()

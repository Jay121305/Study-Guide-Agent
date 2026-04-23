from typing import Dict


def _difficulty_instructions() -> Dict[str, str]:
    return {
        "Beginner": "Keep front prompts simple and provide clear, easy-to-understand backs with minimal jargon.",
        "Intermediate": "Use concise academic wording and include key definitions or mechanisms on the back.",
        "Advanced": "Use technically rich fronts and detailed backs that include deeper reasoning where relevant.",
    }


def generate_flashcards(query: str, vectordb, llm, difficulty: str) -> str:
    retriever = vectordb.as_retriever(search_kwargs={"k": 5})
    focus_query = query.strip() or "High-value concepts for revision"
    docs = retriever.invoke(focus_query)

    context = "\n\n".join(doc.page_content for doc in docs)
    if not context.strip():
        return "No relevant context was found for flashcard generation."

    style = _difficulty_instructions().get(
        difficulty,
        _difficulty_instructions()["Intermediate"],
    )

    prompt = f"""
You are an expert study coach.
Using only the source context, generate exactly 5 flashcards.

Difficulty level: {difficulty}
Complexity requirement: {style}
Focus topic: {focus_query}

Source context:
{context}

Output format rules (must follow exactly):
CARD 1
Front: <front text>
Back: <back text>

CARD 2
Front: <front text>
Back: <back text>

CARD 3
Front: <front text>
Back: <back text>

CARD 4
Front: <front text>
Back: <back text>

CARD 5
Front: <front text>
Back: <back text>

Do not output any extra cards or commentary.
""".strip()

    result = llm.invoke(prompt)
    return str(result).strip()

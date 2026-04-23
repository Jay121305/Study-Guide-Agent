from langchain_community.llms import Ollama

from tools.flashcard import generate_flashcards
from tools.qa_generator import generate_qa
from tools.summarizer import summarize


def run_agent(vectordb, output_type: str, query: str, difficulty: str) -> str:
    llm = Ollama(model="llama3")

    if output_type == "Summary":
        return summarize(query=query, vectordb=vectordb, llm=llm, difficulty=difficulty)
    if output_type == "Q&A Pairs":
        return generate_qa(query=query, vectordb=vectordb, llm=llm, difficulty=difficulty)
    if output_type == "Flashcards":
        return generate_flashcards(query=query, vectordb=vectordb, llm=llm, difficulty=difficulty)

    raise ValueError(
        "Invalid output_type. Choose one of: Summary, Q&A Pairs, Flashcards."
    )

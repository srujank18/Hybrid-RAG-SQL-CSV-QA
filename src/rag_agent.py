from .llm_groq import chat
from .prompts import RAG_ANSWER_SYSTEM

def answer_with_context(llm_model: str, temperature: float, question: str, context_snippets: list[str]) -> str:
    system = {"role":"system", "content": RAG_ANSWER_SYSTEM}
    context = "\n---\n".join(context_snippets[:8]) if context_snippets else "(no context)"
    user = {"role":"user","content":f"Question: {question}\n\nContext:\n{context}"}
    return chat(llm_model, [system, user], temperature)

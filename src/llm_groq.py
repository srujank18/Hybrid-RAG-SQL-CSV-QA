import os
from groq import Groq

def get_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("Set GROQ_API_KEY in environment.")
    return Groq(api_key=api_key)

def chat(model: str, messages, temperature: float=0.0) -> str:
    client = get_client()
    resp = client.chat.completions.create(
        model=model, messages=messages, temperature=temperature
    )
    return resp.choices[0].message.content.strip()

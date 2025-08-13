from .llm_groq import chat
from .prompts import SQL_GEN_PROMPT, SQL_EXPLAIN_SYSTEM
from .db_utils import get_schema_string, safe_execute

def generate_sql(llm_model: str, temperature: float, schema: str, question: str) -> str:
    prompt = SQL_GEN_PROMPT.format(schema=schema, question=question)
    return chat(llm_model, [{"role":"user","content":prompt}], temperature)

def answer_from_sql(llm_model: str, temperature: float, question: str, sql: str, cols, rows) -> str:
    system = {"role":"system","content":SQL_EXPLAIN_SYSTEM}
    user = {"role":"user","content":f"Question: {question}\nSQL Query: {sql}\nSQL Result (columns then rows):\n{cols}\n{rows}"}
    return chat(llm_model, [system, user], temperature)

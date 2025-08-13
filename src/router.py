from typing import Literal, Tuple

SQL_HINTS = {"count", "sum", "avg", "average", "min", "max", "group by", "join", "select", "where", "distinct", "top", "order by", "between", "greater than", "less than"}
TEXT_HINTS = {"explain", "summarize", "describe", "overview", "what is", "who is", "notes", "policy", "documentation", "definition", "meaning"}

def route(question: str, known_tables: list[str]) -> Literal["sql","rag","hybrid"]:
    q = question.lower()
    # fast paths
    if any(h in q for h in SQL_HINTS) or any(t.lower() in q for t in known_tables):
        return "sql"
    if any(h in q for h in TEXT_HINTS):
        return "rag"
    # default try sql first, fallback rag if empty
    return "hybrid"

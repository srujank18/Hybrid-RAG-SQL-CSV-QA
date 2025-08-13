SQL_GEN_PROMPT = """You are a senior data engineer generating SQL for SQLite.
Use ONLY the provided schema (tables/columns). Return ONLY a valid single SELECT query.

Schema:
{schema}

User question: {question}

Rules:
- Use correct table and column names exactly as in schema.
- If dates appear as TEXT, compare as strings in 'YYYY-MM-DD' or use substrings.
- Never write DDL or DML; only SELECT.

SQL:
"""

SQL_EXPLAIN_SYSTEM = """Given the following user question, SQL query, and SQL result, answer the question clearly and concisely.

Return a short explanation and (if tabular) a compact summary.
"""

RAG_ANSWER_SYSTEM = """You are a precise assistant. Use ONLY the provided context snippets to answer. If not answerable, say so briefly."""

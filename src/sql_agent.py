from .llm_groq import chat
from .prompts import SQL_GEN_PROMPT, SQL_EXPLAIN_SYSTEM
from .db_utils import get_schema_string, safe_execute
import re


def _sanitize_sql(generated: str) -> str:
	"""Sanitize LLM-generated SQL by removing markdown fences and extraneous text.
	Returns a single SQL statement string suitable for execution.
	"""
	if not generated:
		return ""
	text = generated.strip()

	# If fenced code block exists, extract first fenced section
	if "```" in text:
		parts = text.split("```")
		# parts alternates outside/inside blocks; take first inside if available
		if len(parts) >= 2:
			candidate = parts[1]
			# Remove optional language tag like 'sql' on the first line
			candidate = re.sub(r"^\s*sql\s*\n", "", candidate, flags=re.IGNORECASE)
			text = candidate.strip()

	# Remove any leading 'SQL:' or similar label
	text = re.sub(r"^\s*sql\s*:\s*", "", text, flags=re.IGNORECASE)

	# If multiple lines and explanatory text present, try to start at first SQL keyword
	match = re.search(r"\b(SELECT|WITH|PRAGMA|EXPLAIN)\b", text, flags=re.IGNORECASE)
	if match:
		text = text[match.start():].strip()

	# Remove trailing stray backticks
	text = text.replace("`", "")

	# Ensure single statement without trailing fences
	text = text.strip()
	return text


def generate_sql(llm_model: str, temperature: float, schema: str, question: str) -> str:
	prompt = SQL_GEN_PROMPT.format(schema=schema, question=question)
	raw = chat(llm_model, [{"role":"user","content":prompt}], temperature)
	return _sanitize_sql(raw)


def answer_from_sql(llm_model: str, temperature: float, question: str, sql: str, cols, rows) -> str:
	system = {"role":"system","content":SQL_EXPLAIN_SYSTEM}
	user = {"role":"user","content":f"Question: {question}\nSQL Query: {sql}\nSQL Result (columns then rows):\n{cols}\n{rows}"}
	return chat(llm_model, [system, user], temperature)

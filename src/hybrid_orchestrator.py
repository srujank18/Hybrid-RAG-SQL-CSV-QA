from .db_utils import connect, get_schema_string, safe_execute
from .sql_agent import generate_sql, answer_from_sql
from .rag_store import get_client, get_or_create_collection, query
from .rag_agent import answer_with_context
from tabulate import tabulate

def run_hybrid(question: str, llm_model: str, temperature: float,
               db_path: str, chroma_path: str, collection_name: str, top_k: int=3,
               route_choice: str="hybrid"):
    # DB prep
    conn = connect(db_path)
    schema = get_schema_string(conn)
    known_tables = [line.split(":")[1].strip() for line in schema.splitlines() if line.startswith("Table:")]

    # Chroma prep
    cclient = get_client(chroma_path)
    collection = get_or_create_collection(cclient, collection_name)

    def do_sql():
        sql = generate_sql(llm_model, temperature, schema, question)
        cols, rows = safe_execute(conn, sql)
        text_table = tabulate(rows, headers=cols, tablefmt="github")
        final = answer_from_sql(llm_model, temperature, question, sql, cols, rows)
        return {"path":"sql", "sql":sql, "table":text_table, "answer":final, "rows":rows}

    def do_rag():
        docs, _ = query(collection, question, top_k)
        ans = answer_with_context(llm_model, temperature, question, docs)
        return {"path":"rag", "context_snippets":docs, "answer":ans}

    if route_choice == "sql":
        return do_sql()
    if route_choice == "rag":
        return do_rag()

    # hybrid: try SQL then enrich with RAG if helpful
    sql_res = do_sql()
    if not sql_res["rows"]:
        return do_rag()
    rag_res = do_rag()
    merged = (
        f"{sql_res['answer']}\n\n"
        f"_Data preview:_\n{sql_res['table']}\n\n"
        f"_Additional context:_\n" + ("\n".join(f"- {c[:200]}..." for c in rag_res["context_snippets"]) if rag_res["context_snippets"] else "No extra context found.")
    )
    return {"path":"hybrid", "sql":sql_res["sql"], "table":sql_res["table"], "answer":merged}

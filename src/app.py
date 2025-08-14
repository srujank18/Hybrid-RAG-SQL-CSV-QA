import os
import pandas as pd
from src.config import load_config
from src.db_utils import connect, load_folder_csvs
from src.rag_store import get_client, get_or_create_collection
from src.hybrid_orchestrator import run_hybrid
import sqlite3

def load_sqlite_db_into_conn(conn: sqlite3.Connection, sqlite_path: str):
    """Load tables from another SQLite DB into this connection"""
    attach_name = "external_db"
    conn.execute(f"ATTACH DATABASE '{sqlite_path}' AS {attach_name}")
    cur = conn.cursor()
    cur.execute(f"SELECT name FROM {attach_name}.sqlite_master WHERE type='table';")
    tables = [t[0] for t in cur.fetchall()]
    for t in tables:
        cur.execute(f"CREATE TABLE IF NOT EXISTS {t} AS SELECT * FROM {attach_name}.{t}")
    conn.execute(f"DETACH DATABASE {attach_name}")
    conn.commit()
    print(f"[bootstrap] Loaded tables from {sqlite_path}: {tables}")
    return tables

def bootstrap_data(cfg):
    # Load CSVs into SQLite + Chroma
    conn_csv = connect(cfg.directories.stored_csv_xlsx_sqldb_directory)
    loaded_csv = load_folder_csvs(conn_csv, cfg.directories.stored_csv_xlsx_directory)
    print(f"[bootstrap] Loaded tables from csv_xlsx/: {loaded_csv}")

    # Load Chinook DB tables into Chroma
    chinook_db_path = cfg.directories.chinook_db_path
    if os.path.exists(chinook_db_path):
        conn_chinook = connect(chinook_db_path)
        cur = conn_chinook.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [t[0] for t in cur.fetchall()]
        texts = []
        metas = []
        ids = []
        for table in tables:
            df = pd.read_sql_query(f"SELECT * FROM {table}", conn_chinook)
            for idx, row in df.astype(str).iterrows():
                text = f"CHINOOK={table} | " + ", ".join(f"{k}={v}" for k, v in row.items())
                texts.append(text)
                metas.append({"source": table, "row_index": idx})
                ids.append(f"{table}_{idx}")
        texts = texts[:5000]
        metas = metas[:5000]
        ids = ids[:5000]

        client = get_client(cfg.directories.persist_directory)
        col = get_or_create_collection(client, cfg.rag_config.collection_name)
        col.add(documents=texts, metadatas=metas, ids=ids)
        print(f"[bootstrap] Added {len(texts)} Chinook row-docs to Chroma")


def main():
    cfg = load_config()
    os.environ.setdefault("GROQ_API_KEY", "<PUT_YOUR_KEY_HERE>")  # use .env for safety

    all_tables = bootstrap_data(cfg)
    print(f"[bootstrap] Ready to query tables: {all_tables}")

    db_path = cfg.directories.stored_csv_xlsx_sqldb_directory
    chroma_path = cfg.directories.persist_directory
    llm_model = cfg.llm_config.engine
    temperature = cfg.llm_config.temperature
    collection_name = cfg.rag_config.collection_name
    top_k = cfg.rag_config.top_k

    print("\nHybrid Q&A ready. Type a question (or 'exit'):\n")
    while True:
        q = input("Q> ").strip()
        if not q or q.lower() in {"exit", "quit"}:
            break
        res = run_hybrid(q, llm_model, temperature, db_path, chroma_path, collection_name, top_k, route_choice="hybrid")
        print(f"\n[Route] {res['path'].upper()}")
        if "sql" in res: 
            print(f"\n[SQL]\n{res['sql']}")
        if "table" in res: 
            print(f"\n[Table]\n{res['table']}")
        print(f"\n[Answer]\n{res['answer']}\n")

if __name__ == "__main__":
    main()

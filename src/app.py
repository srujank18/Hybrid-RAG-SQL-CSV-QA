import os
from src.config import load_config
from src.db_utils import connect, load_folder_csvs
from src.rag_store import get_client, get_or_create_collection, add_texts
from src.hybrid_orchestrator import run_hybrid
import pandas as pd

def bootstrap_data(cfg):
    # 1) ensure CSV folder -> csv_xlsx_sqldb.db
    conn_csv = connect(cfg.directories.stored_csv_xlsx_sqldb_directory)
    loaded = load_folder_csvs(conn_csv, cfg.directories.stored_csv_xlsx_directory)
    print(f"[bootstrap] Loaded tables from csv_xlsx/: {loaded}")

    # 2) optionally ingest CSVs into Chroma as textual rows (simple baseline)
    client = get_client(cfg.directories.persist_directory)
    col = get_or_create_collection(client, cfg.rag_config.collection_name)

    if col.count() == 0:
        texts = []
        metas = []
        ids = []
        folder = cfg.directories.stored_csv_xlsx_directory
        for f in os.listdir(folder):
            if not f.lower().endswith(".csv"):
                continue
            path = os.path.join(folder, f)
            df = pd.read_csv(path)
            for idx, row in df.astype(str).iterrows():
                text = f"FILE={f} | " + ", ".join(f"{k}={v}" for k, v in row.items())
                texts.append(text)
                metas.append({"source": f, "row_index": idx})  # ✅ valid metadata
                ids.append(f"{f}_{idx}")  # ✅ unique id

        texts = texts[:5000]
        metas = metas[:5000]
        ids = ids[:5000]
        col.add(documents=texts, metadatas=metas, ids=ids)
        print(f"[bootstrap] Added {len(texts)} row-docs to Chroma collection '{cfg.rag_config.collection_name}'")


def main():
    cfg = load_config()
    os.environ.setdefault("GROQ_API_KEY", "<PUT_YOUR_KEY_HERE>")  # or use .env

    bootstrap_data(cfg)

    # choose which DB you want to query (csv-derived):
    db_path = cfg.directories.stored_csv_xlsx_sqldb_directory
    chroma_path = cfg.directories.persist_directory
    llm_model = cfg.llm_config.engine
    temperature = cfg.llm_config.temperature
    collection_name = cfg.rag_config.collection_name
    top_k = cfg.rag_config.top_k

    print("\nHybrid Q&A ready. Type a question (or 'exit'):\n")
    while True:
        q = input("Q> ").strip()
        if not q or q.lower() in {"exit","quit"}: break
        # naive routing: let orchestrator run hybrid (SQL then enrich)
        res = run_hybrid(q, llm_model, temperature, db_path, chroma_path, collection_name, top_k, route_choice="hybrid")
        print(f"\n[Route] {res['path'].upper()}")
        if "sql" in res: print(f"\n[SQL]\n{res['sql']}")
        if "table" in res: print(f"\n[Table]\n{res['table']}")
        print(f"\n[Answer]\n{res['answer']}\n")

if __name__ == "__main__":
    main()

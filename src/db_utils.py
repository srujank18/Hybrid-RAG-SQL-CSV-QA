import sqlite3, pandas as pd, os, re
from typing import List, Tuple
import tempfile
import shutil

def connect(db_path: str) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    return sqlite3.connect(db_path, check_same_thread=False)

def csv_to_table(conn: sqlite3.Connection, csv_path: str, table_name: str=None):
    df = pd.read_csv(csv_path)
    table = table_name or os.path.splitext(os.path.basename(csv_path))[0]
    df.to_sql(table, conn, if_exists="replace", index=False)
    return table

def load_folder_csvs(conn: sqlite3.Connection, root_folder: str) -> List[str]:
    tables = []
    for dirpath, _, filenames in os.walk(root_folder):
        for fname in filenames:
            if fname.lower().endswith(".csv"):
                csv_path = os.path.join(dirpath, fname)
                tables.append(csv_to_table(conn, csv_path))
    return tables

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
    return tables

def upload_sqlite_db(uploaded_file, temp_dir: str) -> str:
    """Save uploaded SQLite file to temp directory and return path"""
    temp_path = os.path.join(temp_dir, uploaded_file.name)
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return temp_path

def get_schema_string(conn: sqlite3.Connection) -> str:
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    tables = [t[0] for t in cur.fetchall()]
    out = []
    for t in tables:
        cur.execute(f"PRAGMA table_info({t});")
        cols = cur.fetchall()  # cid, name, type, notnull, dflt, pk
        out.append(f"Table: {t}")
        for _, name, coltype, *_ in cols:
            out.append(f" - {name} ({coltype or 'TEXT'})")
        out.append("")
    return "\n".join(out)

def get_table_preview(conn: sqlite3.Connection, table_name: str, limit: int = 5) -> Tuple[List[str], List]:
    """Get a preview of a table with column names and first few rows"""
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {table_name} LIMIT {limit}")
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description] if cur.description else []
    return cols, rows

def get_all_tables(conn: sqlite3.Connection) -> List[str]:
    """Get list of all tables in the database"""
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
    return [t[0] for t in cur.fetchall()]

# Enhanced SQL safety: allow non-destructive operations but block destructive ones
_DESTRUCTIVE_KEYWORDS = [
    "DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "ATTACH", "VACUUM", 
    "REPLACE", "TRUNCATE", "CREATE", "MODIFY", "REMOVE"
]

def safe_execute(conn: sqlite3.Connection, sql: str):
    s = sql.strip().rstrip(";")
    
    # Check for destructive operations
    sql_upper = s.upper()
    for keyword in _DESTRUCTIVE_KEYWORDS:
        if keyword in sql_upper:
            raise ValueError(f"Destructive SQL operation not allowed: {keyword}")
    
    # Allow SELECT, PRAGMA, and other read-only operations
    cur = conn.cursor()
    cur.execute(s)
    
    # Handle different types of queries
    if s.strip().upper().startswith("SELECT") or s.strip().upper().startswith("PRAGMA"):
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
        return cols, rows
    else:
        # For non-SELECT queries that aren't destructive (like CREATE VIEW, etc.)
        conn.commit()
        return [], []

def prepare_data_for_rag(conn: sqlite3.Connection, table_name: str) -> List[Tuple[str, dict, str]]:
    """Prepare table data for RAG storage"""
    df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
    texts = []
    metas = []
    ids = []
    
    for idx, row in df.astype(str).iterrows():
        text = f"TABLE={table_name} | " + ", ".join(f"{k}={v}" for k, v in row.items())
        texts.append(text)
        metas.append({"source": table_name, "row_index": idx, "table": table_name})
        ids.append(f"{table_name}_{idx}")
    
    return texts, metas, ids


import sqlite3, pandas as pd, os, re
from typing import List, Tuple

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

# very conservative SQL guard: only single SELECT allowed, no semicolons-injection, no PRAGMA, no writes
_SELECT_ONLY = re.compile(r"^\s*SELECT\b", re.IGNORECASE|re.DOTALL)
def safe_execute(conn: sqlite3.Connection, sql: str):
    s = sql.strip().rstrip(";")
    if not _SELECT_ONLY.match(s): raise ValueError("Only SELECT queries are allowed.")
    banned = [";", "DROP", "DELETE", "UPDATE", "INSERT", "ALTER", "ATTACH", "PRAGMA", "VACUUM"]
    if any(b in s.upper() for b in banned): raise ValueError("Dangerous SQL detected.")
    cur = conn.cursor()
    cur.execute(s)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description] if cur.description else []
    return cols, rows

import sqlite3

sql_file = r"data/sql/Chinook_Sqlite.sql"
db_file = r"data/sql/Chinook_Sqlite.db"

# Connect (creates the DB if not exists)
conn = sqlite3.connect(db_file)
cur = conn.cursor()

with open(sql_file, "r", encoding="utf-8") as f:
    sql_script = f.read()

cur.executescript(sql_script)
conn.commit()
conn.close()

print(f"Chinook DB created at {db_file}")

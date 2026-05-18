import sqlite3
from config import DATABASE_FILE, BASE_DIR

def init_database():
    DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    schema_path = BASE_DIR / "database_schema.sql"

    with sqlite3.connect(DATABASE_FILE) as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))

    print(f"Database initialized: {DATABASE_FILE}")

if __name__ == "__main__":
    init_database()

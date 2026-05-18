import sqlite3
import pandas as pd
from config import DATABASE_FILE

def get_connection():
    DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DATABASE_FILE)

def save_dataframe(df: pd.DataFrame, table_name: str, if_exists: str = "replace"):
    with get_connection() as conn:
        df.to_sql(table_name, conn, if_exists=if_exists, index=False)

def read_table(table_name: str) -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(f"SELECT * FROM {table_name}", conn)

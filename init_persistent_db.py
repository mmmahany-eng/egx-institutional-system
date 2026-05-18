from engines.persistent_db import init_persistent_db, seed_universe, table_names, PERSISTENT_DB_FILE

def main():
    init_persistent_db()
    seed_universe()
    print(f"Persistent DB initialized: {PERSISTENT_DB_FILE}")
    print("Tables:")
    for t in table_names():
        print(f"- {t}")

if __name__ == "__main__":
    main()

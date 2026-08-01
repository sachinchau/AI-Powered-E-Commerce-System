import sqlite3

conn = sqlite3.connect("ecommerce.db")
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print("=" * 50)
print("TABLES IN ecommerce.db")
print("=" * 50)

for (table_name,) in tables:
    print(f"\n--- {table_name} ---")
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  {col[1]:20s}  {col[2]:15s}  {'NOT NULL' if col[3] else 'NULLABLE'}")

    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f"  >> {count} row(s)")

conn.close()

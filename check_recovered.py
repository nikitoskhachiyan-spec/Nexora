import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "users_recovered_2.db"

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row

print("Проверка таблиц:")

tables = conn.execute("""
    SELECT name FROM sqlite_master
    WHERE type = 'table'
    ORDER BY name
""").fetchall()

for item in tables:
    table = item["name"]
    safe_name = table.replace('"', '""')

    count = conn.execute(
        f'SELECT COUNT(*) FROM "{safe_name}"'
    ).fetchone()[0]

    print(f"{table}: {count} записей")

if "users" in [item["name"] for item in tables]:
    print("\nПользователи:")

    users = conn.execute("""
        SELECT id, username, role
        FROM users
    """).fetchall()

    for user in users:
        print(dict(user))

else:
    print("\nТаблица users не найдена!")

conn.close()
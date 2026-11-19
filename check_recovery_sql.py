from pathlib import Path
import sqlite3

BASE = Path(__file__).resolve().parent

files = [
    "users_old_corrupt.db",
    "users_backup_2.db",
    "users_recovered_2.db",
    "recovery_2.sql"
]

print("РАЗМЕРЫ ФАЙЛОВ:")

for name in files:
    path = BASE / name

    if path.exists():
        print(f"{name}: {path.stat().st_size} байт")
    else:
        print(f"{name}: НЕ НАЙДЕН")

# Проверяем содержимое SQL восстановления
sql_file = BASE / "recovery_2.sql"

if sql_file.exists():
    print("\nПЕРВЫЕ 60 СТРОК recovery_2.sql:")

    with open(sql_file, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if i >= 60:
                break
            print(line.rstrip())

# Проверяем таблицы новой базы
db = BASE / "users_recovered_2.db"

if db.exists():
    print("\nТАБЛИЦЫ НОВОЙ БАЗЫ:")

    conn = sqlite3.connect(db)

    tables = conn.execute("""
        SELECT name, sql
        FROM sqlite_master
        WHERE type = 'table'
    """).fetchall()

    for table in tables:
        print(table)

    conn.close()
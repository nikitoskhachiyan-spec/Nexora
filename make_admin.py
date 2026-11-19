import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "users_old_corrupt.db"

# ЗАМЕНИ НА СВОЙ НИК
ADMIN_USERNAME = "nekit"

conn = None

try:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    columns = {
        row["name"]
        for row in conn.execute("PRAGMA table_info(users)")
    }

    if "role" not in columns:
        conn.execute(
            "ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'"
        )

    if "is_blocked" not in columns:
        conn.execute(
            "ALTER TABLE users ADD COLUMN is_blocked INTEGER DEFAULT 0"
        )

    cursor = conn.execute("""
        UPDATE users
        SET role = 'admin',
            is_blocked = 0
        WHERE username = ? COLLATE NOCASE
    """, (ADMIN_USERNAME,))

    conn.commit()

    if cursor.rowcount:
        print("Ты успешно назначен администратором!")
    else:
        print("Пользователь с таким ником не найден.")

except sqlite3.DatabaseError as e:
    print("Ошибка базы данных:", e)

finally:
    if conn:
        conn.close()
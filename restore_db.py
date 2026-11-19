
import sqlite3
import shutil
import subprocess
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).resolve().parent

SOURCE = BASE / "users_old_corrupt.db"
SQLITE = BASE / "sqlite-tools" / "sqlite3.exe"

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

BACKUP = BASE / f"users_backup_{stamp}.db"
RECOVERED = BASE / f"users_recovered_{stamp}.db"
SQL_FILE = BASE / f"recovery_{stamp}.sql"


def restore():
    if not SOURCE.exists():
        print("Не найден users_old_corrupt.db")
        return

    if not SQLITE.exists():
        print("Не найден sqlite3.exe")
        return

    print("Создаём резервную копию...")

    for suffix in ("", "-wal", "-shm", "-journal"):
        original = Path(str(SOURCE) + suffix)

        if original.exists():
            shutil.copy2(
                original,
                Path(str(BACKUP) + suffix)
            )

    print("Резервная копия:", BACKUP)
    print("Запускаем SQLite Recovery...")

    with open(SQL_FILE, "wb") as output:
        result = subprocess.run(
            [str(SQLITE), str(SOURCE), ".recover"],
            stdout=output,
            stderr=subprocess.PIPE
        )

    print("Размер извлечённого SQL:", SQL_FILE.stat().st_size, "байт")

    if SQL_FILE.stat().st_size == 0:
        print("Данные извлечь не удалось.")
        print(result.stderr.decode("utf-8", errors="replace"))
        return

    print("Создаём новую базу...")

    with open(SQL_FILE, "rb") as sql:
        result = subprocess.run(
            [str(SQLITE), str(RECOVERED)],
            stdin=sql,
            capture_output=True
        )

    if result.returncode != 0:
        print("Ошибка:", result.stderr.decode("utf-8", errors="replace"))
        return

    conn = sqlite3.connect(str(RECOVERED))

    print("\nПРОВЕРКА БАЗЫ:")
    print("Целостность:", conn.execute("PRAGMA integrity_check").fetchone()[0])

    tables = conn.execute("""
        SELECT name FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """).fetchall()

    for (table,) in tables:
        safe = table.replace('"', '""')
        count = conn.execute(
            f'SELECT COUNT(*) FROM "{safe}"'
        ).fetchone()[0]
        print(f"{table}: {count} записей")

    conn.close()

    print("\nГотово!")
    print("Восстановленная база:", RECOVERED)


if __name__ == "__main__":
    restore()

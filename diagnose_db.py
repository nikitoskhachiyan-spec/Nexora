
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB = BASE / "users_old_corrupt.db"
SQLITE = BASE / "sqlite-tools" / "sqlite3.exe"

print("=== ПРОВЕРКА ФАЙЛОВ ===")
print("users_old_corrupt.db существует:", DB.exists())
print("sqlite3.exe существует:", SQLITE.exists())

if not DB.exists() or not SQLITE.exists():
    print("Проверь расположение файлов.")
    raise SystemExit

print("\n=== ВЕРСИЯ SQLITE ===")

version = subprocess.run(
    [str(SQLITE), "--version"],
    capture_output=True,
    text=True
)

print(version.stdout)
print(version.stderr)

print("\n=== ПРОВЕРКА КОМАНДЫ RECOVER ===")

help_result = subprocess.run(
    [str(SQLITE), str(DB), ".help recover"],
    capture_output=True,
    text=True
)

print("Код завершения:", help_result.returncode)
print("Ответ:", help_result.stdout)
print("Ошибки:", help_result.stderr)

print("\n=== ПОВТОРНАЯ ПРОВЕРКА ВОССТАНОВЛЕНИЯ ===")

result = subprocess.run(
    [str(SQLITE), str(DB), ".recover"],
    capture_output=True,
    text=True,
    errors="replace"
)

print("Код завершения:", result.returncode)
print("Размер SQL:", len(result.stdout.encode("utf-8")), "байт")
print("Вывод SQLite:")
print(result.stdout[:3000])

print("Сообщения об ошибках:")
print(result.stderr[:3000])

print("\n=== ДОПОЛНИТЕЛЬНЫЕ ФАЙЛЫ ===")

for suffix in ("-wal", "-shm", "-journal"):
    path = Path(str(DB) + suffix)
    if path.exists():
        print(path.name, "-", path.stat().st_size, "байт")
    else:
        print(path.name, "- отсутствует")

print("\n=== ЗАГОЛОВОК БАЗЫ ===")

with open(DB, "rb") as file:
    header = file.read(100)

print("Первые 16 байт:", header[:16])
print("Размер файла:", DB.stat().st_size)

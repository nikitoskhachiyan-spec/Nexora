from pathlib import Path

DB = Path(__file__).resolve().parent / "users_old_corrupt.db"

data = DB.read_bytes()

page_size = int.from_bytes(data[16:18], "big")

if page_size == 1:
    page_size = 65536

declared_pages = int.from_bytes(data[28:32], "big")
actual_pages = len(data) // page_size

print("=== АНАЛИЗ USERS.DB ===")
print("Размер файла:", len(data), "байт")
print("Размер страницы:", page_size)
print("Страниц по размеру файла:", actual_pages)
print("Страниц по заголовку:", declared_pages)
print("Остаток байтов:", len(data) % page_size)

print("\n=== ПЕРВАЯ СТРАНИЦА ===")
print("Заголовок SQLite:", data[:16])
print("Тип B-tree страницы:", hex(data[100]) if len(data) > 100 else "Нет данных")
print("Байты страницы:", data[100:120].hex(" "))

print("\n=== ПОИСК НАЗВАНИЙ ТАБЛИЦ ===")

for word in [b"users", b"profiles", b"private_messages",
             b"reports", b"password_hash", b"username"]:
    print(word.decode(), "—", "найдено" if word in data else "не найдено")
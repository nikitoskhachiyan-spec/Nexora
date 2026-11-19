from auth import get_db

with get_db() as conn:
    users = conn.execute("""
        SELECT id, username, role
        FROM users
    """).fetchall()

    for user in users:
        print(dict(user))
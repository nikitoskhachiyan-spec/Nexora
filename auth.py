
import sqlite3
import re
from pathlib import Path

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from werkzeug.security import generate_password_hash, check_password_hash

auth = Blueprint("auth", __name__)

DB_PATH = Path(__file__).resolve().parent / "users.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn




def init_auth_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                user_id INTEGER PRIMARY KEY,
                full_name TEXT DEFAULT '',
                profession TEXT DEFAULT '',
                skills TEXT DEFAULT '',
                experience TEXT DEFAULT '',
                about TEXT DEFAULT '',
                portfolio_url TEXT DEFAULT '',
                avatar TEXT DEFAULT '',
                projects TEXT DEFAULT '',
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS private_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER NOT NULL,
                receiver_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (sender_id) REFERENCES users(id),
                FOREIGN KEY (receiver_id) REFERENCES users(id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS collaboration_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER NOT NULL,
                receiver_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                status TEXT DEFAULT 'new',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (sender_id) REFERENCES users(id),
                FOREIGN KEY (receiver_id) REFERENCES users(id)
            )
        """)

        # ПРОЕКТЫ
        conn.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                technologies TEXT DEFAULT '',
                owner_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (owner_id) REFERENCES users(id)
            )
        """)

        # УЧАСТНИКИ ПРОЕКТОВ
        conn.execute("""
            CREATE TABLE IF NOT EXISTS project_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(project_id, user_id),
                FOREIGN KEY (project_id) REFERENCES projects(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # ЗАДАЧИ ПРОЕКТОВ
        conn.execute("""
            CREATE TABLE IF NOT EXISTS project_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                is_done INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id)
            )
        """)

        # ДОСТИЖЕНИЯ ПОЛЬЗОВАТЕЛЕЙ
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                achievement_key TEXT NOT NULL,
                xp_awarded INTEGER NOT NULL,
                earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, achievement_key),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(private_messages)"
            ).fetchall()
        }

        if "is_read" not in columns:
            conn.execute("""
                ALTER TABLE private_messages
                ADD COLUMN is_read INTEGER NOT NULL DEFAULT 0
            """)


        # Добавляем projects в существующую таблицу
        columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(profiles)"
            ).fetchall()
        }

        if "projects" not in columns:
            conn.execute("""
                ALTER TABLE profiles
                ADD COLUMN projects TEXT DEFAULT ''
            """)

        # Добавляем поля администратора
        columns = {
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }

        if "role" not in columns:
            conn.execute("""
                ALTER TABLE users
                ADD COLUMN role TEXT NOT NULL DEFAULT 'user'
            """)

        if "is_blocked" not in columns:
            conn.execute("""
                ALTER TABLE users
                ADD COLUMN is_blocked INTEGER NOT NULL DEFAULT 0
            """)

        # Единственный администратор Nexora
        conn.execute("""
            UPDATE users
            SET role = CASE
                WHEN username IN ('Nikita_admine', 'nekit') THEN 'admin'
                ELSE 'user'
            END
        """)







@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if len(username) < 3 or len(username) > 30:
            flash("Имя должно содержать от 3 до 30 символов.", "error")
            return render_template("register.html")

        if not re.fullmatch(r"[A-Za-zА-Яа-яЁё0-9_-]+", username):
            flash("В имени разрешены буквы, цифры, _ и -.", "error")
            return render_template("register.html")

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Введи корректный email.", "error")
            return render_template("register.html")

        if len(password) < 8:
            flash("Пароль должен содержать минимум 8 символов.", "error")
            return render_template("register.html")

        if password != confirm:
            flash("Пароли не совпадают.", "error")
            return render_template("register.html")

        try:
            with get_db() as conn:
                conn.execute(
                    """INSERT INTO users
                       (username, email, password_hash)
                       VALUES (?, ?, ?)""",
                    (username, email, generate_password_hash(password))
                )
        except sqlite3.IntegrityError:
            flash("Это имя или email уже заняты.", "error")
            return render_template("register.html")

        flash("Регистрация успешна! Теперь войди в аккаунт.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with get_db() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()

        if user and check_password_hash(user["password_hash"], password):

            if "is_blocked" in user.keys() and user["is_blocked"]:
                flash("Ваш аккаунт заблокирован администрацией.", "error")
                return render_template("login.html")

            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            return redirect(url_for("index"))


        flash("Неверный email или пароль.", "error")

    return render_template("login.html")


@auth.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("index"))

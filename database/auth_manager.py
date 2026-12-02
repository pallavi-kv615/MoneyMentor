
import bcrypt
import sqlite3
import re

from contextlib import closing
from database.db_manager import get_connection


# =====================================================
# INITIALIZE USERS TABLE
# =====================================================

def init_auth_db():

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)


# =====================================================
# USER REGISTRATION
# =====================================================

def register_user(full_name, email, password):

    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name:
        return False, "Please enter your full name."

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Please enter a valid email address."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if len(password.encode("utf-8")) > 72:
        return False, "Password is too long."

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    try:

        with closing(get_connection()) as connection:

            with connection:

                connection.execute("""
                    INSERT INTO users
                    (full_name, email, password_hash)
                    VALUES (?, ?, ?)
                """, (
                    full_name,
                    email,
                    password_hash
                ))

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:

        return False, "An account with this email already exists."


# =====================================================
# USER LOGIN
# =====================================================

def login_user(email, password):

    email = email.strip().lower()

    if not password or len(password.encode("utf-8")) > 72:
        return None

    with closing(get_connection()) as connection:

        connection.row_factory = sqlite3.Row

        user = connection.execute("""
            SELECT id, full_name, email, password_hash
            FROM users
            WHERE email = ?
        """, (email,)).fetchone()

    if user is None:
        return None

    try:

        valid_password = bcrypt.checkpw(
            password.encode("utf-8"),
            user["password_hash"].encode("utf-8")
        )

    except ValueError:

        return None

    if not valid_password:
        return None

    return {
        "id": user["id"],
        "full_name": user["full_name"],
        "email": user["email"]
    }


# =====================================================
# GET USER PROFILE
# =====================================================

def get_user(user_id):

    with closing(get_connection()) as connection:

        connection.row_factory = sqlite3.Row

        user = connection.execute("""
            SELECT id, full_name, email, created_at
            FROM users
            WHERE id = ?
        """, (user_id,)).fetchone()

    return dict(user) if user else None


# =====================================================
# DATABASE INITIALIZATION TEST
# =====================================================

if __name__ == "__main__":

    init_auth_db()

    print("MoneyMentor authentication database initialized successfully!")


import sqlite3
from pathlib import Path
from contextlib import closing

import streamlit as st


# =====================================================
# DATABASE CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "moneymentor.db"


def get_connection():

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH, timeout=30)

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# =====================================================
# CURRENT AUTHENTICATED USER
# =====================================================

def get_current_user_id():

    user = st.session_state.get("authenticated_user")

    if not isinstance(user, dict) or not user.get("id"):
        raise PermissionError("Please log in to access financial records.")

    return int(user["id"])


# =====================================================
# DATABASE INITIALIZATION
# =====================================================

def init_db():

    with closing(get_connection()) as connection:

        with connection:

            connection.execute("BEGIN IMMEDIATE")

            connection.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            tables = [
                "transactions",
                "budgets",
                "financial_goals",
                "emergency_fund",
                "subscriptions",
                "debts"
            ]

            # Preserve old shared tables.
            # Do not assign old records to new users.

            for table in tables:

                columns = connection.execute(
                    f"PRAGMA table_info({table})"
                ).fetchall()

                column_names = [column[1] for column in columns]

                if columns and "user_id" not in column_names:

                    connection.execute(
                        f"ALTER TABLE {table} RENAME TO legacy_{table}"
                    )

            # Transactions

            connection.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    date TEXT NOT NULL,
                    type TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT,
                    amount REAL NOT NULL,
                    FOREIGN KEY(user_id)
                        REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Budgets

            connection.execute("""
                CREATE TABLE IF NOT EXISTS budgets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    month TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    UNIQUE(user_id, month, category),
                    FOREIGN KEY(user_id)
                        REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Financial goals

            connection.execute("""
                CREATE TABLE IF NOT EXISTS financial_goals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    target REAL NOT NULL CHECK(target > 0),
                    saved REAL NOT NULL
                        CHECK(saved >= 0 AND saved <= target),
                    date TEXT NOT NULL,
                    FOREIGN KEY(user_id)
                        REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Emergency fund

            connection.execute("""
                CREATE TABLE IF NOT EXISTS emergency_fund (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL UNIQUE,
                    expenses REAL NOT NULL CHECK(expenses >= 0),
                    months INTEGER NOT NULL CHECK(months > 0),
                    current REAL NOT NULL CHECK(current >= 0),
                    monthly REAL NOT NULL CHECK(monthly >= 0),
                    FOREIGN KEY(user_id)
                        REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Subscriptions

            connection.execute("""
                CREATE TABLE IF NOT EXISTS subscriptions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    amount REAL NOT NULL CHECK(amount > 0),
                    frequency TEXT NOT NULL
                        CHECK(frequency IN (
                            'Weekly', 'Monthly', 'Yearly'
                        )),
                    FOREIGN KEY(user_id)
                        REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Debts

            connection.execute("""
                CREATE TABLE IF NOT EXISTS debts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    amount REAL NOT NULL CHECK(amount > 0),
                    monthly_payment REAL NOT NULL
                        CHECK(monthly_payment > 0),
                    FOREIGN KEY(user_id)
                        REFERENCES users(id) ON DELETE CASCADE
                )
            """)

            # Database indexes

            for table in tables:

                connection.execute(f"""
                    CREATE INDEX IF NOT EXISTS idx_{table}_owner
                    ON {table}(user_id)
                """)


# =====================================================
# DATABASE HELPERS
# =====================================================

def _write(sql, params=()):

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.execute(sql, params)

            return cursor.lastrowid


def _read(sql, params=()):

    with closing(get_connection()) as connection:

        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            sql, params
        ).fetchall()

        return [dict(row) for row in rows]


# =====================================================
# TRANSACTION FUNCTIONS
# =====================================================

def add_transaction(
    date,
    transaction_type,
    category,
    description,
    amount
):

    user_id = get_current_user_id()

    return _write("""
        INSERT INTO transactions
        (user_id, date, type, category, description, amount)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        str(date),
        transaction_type,
        category,
        description,
        float(amount)
    ))


def get_transactions():

    user_id = get_current_user_id()

    return _read("""
        SELECT id, date, type, category, description, amount
        FROM transactions
        WHERE user_id = ?
        ORDER BY date DESC, id DESC
    """, (user_id,))


def clear_transactions():

    user_id = get_current_user_id()

    _write("""
        DELETE FROM transactions
        WHERE user_id = ?
    """, (user_id,))


# =====================================================
# BUDGET FUNCTIONS
# =====================================================

def add_budget(month, category, amount):

    user_id = get_current_user_id()

    return _write("""
        INSERT INTO budgets
        (user_id, month, category, amount)
        VALUES (?, ?, ?, ?)

        ON CONFLICT(user_id, month, category)
        DO UPDATE SET amount = excluded.amount
    """, (
        user_id,
        str(month),
        category,
        float(amount)
    ))


def get_budgets(month=None):

    user_id = get_current_user_id()

    if month:

        return _read("""
            SELECT id, month, category, amount
            FROM budgets
            WHERE user_id = ? AND month = ?
            ORDER BY category
        """, (user_id, str(month)))

    return _read("""
        SELECT id, month, category, amount
        FROM budgets
        WHERE user_id = ?
        ORDER BY month DESC, category
    """, (user_id,))


def delete_budget(budget_id):

    user_id = get_current_user_id()

    _write("""
        DELETE FROM budgets
        WHERE id = ? AND user_id = ?
    """, (budget_id, user_id))


# =====================================================
# FINANCIAL GOAL FUNCTIONS
# =====================================================

def add_goal(name, target, saved, target_date):

    user_id = get_current_user_id()

    return _write("""
        INSERT INTO financial_goals
        (user_id, name, target, saved, date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        user_id,
        name.strip(),
        float(target),
        float(saved),
        str(target_date)
    ))


def get_goals():

    user_id = get_current_user_id()

    return _read("""
        SELECT id, name, target, saved, date
        FROM financial_goals
        WHERE user_id = ?
        ORDER BY id
    """, (user_id,))


def update_goal(goal_id, saved):

    user_id = get_current_user_id()

    _write("""
        UPDATE financial_goals
        SET saved = ?
        WHERE id = ? AND user_id = ?
    """, (
        float(saved),
        goal_id,
        user_id
    ))


def delete_goal(goal_id):

    user_id = get_current_user_id()

    _write("""
        DELETE FROM financial_goals
        WHERE id = ? AND user_id = ?
    """, (goal_id, user_id))


# =====================================================
# EMERGENCY FUND FUNCTIONS
# =====================================================

def save_emergency_plan(
    expenses,
    months,
    current,
    monthly
):

    user_id = get_current_user_id()

    _write("""
        INSERT INTO emergency_fund
        (user_id, expenses, months, current, monthly)
        VALUES (?, ?, ?, ?, ?)

        ON CONFLICT(user_id)
        DO UPDATE SET
            expenses = excluded.expenses,
            months = excluded.months,
            current = excluded.current,
            monthly = excluded.monthly
    """, (
        user_id,
        float(expenses),
        int(months),
        float(current),
        float(monthly)
    ))


def get_emergency_plan():

    user_id = get_current_user_id()

    rows = _read("""
        SELECT expenses, months, current, monthly
        FROM emergency_fund
        WHERE user_id = ?
    """, (user_id,))

    return rows[0] if rows else {}


# =====================================================
# SUBSCRIPTION FUNCTIONS
# =====================================================

def add_subscription(name, amount, frequency):

    user_id = get_current_user_id()

    return _write("""
        INSERT INTO subscriptions
        (user_id, name, amount, frequency)
        VALUES (?, ?, ?, ?)
    """, (
        user_id,
        name.strip(),
        float(amount),
        frequency
    ))


def get_subscriptions():

    user_id = get_current_user_id()

    return _read("""
        SELECT id, name, amount, frequency
        FROM subscriptions
        WHERE user_id = ?
        ORDER BY id
    """, (user_id,))


def delete_subscription(subscription_id):

    user_id = get_current_user_id()

    _write("""
        DELETE FROM subscriptions
        WHERE id = ? AND user_id = ?
    """, (subscription_id, user_id))


# =====================================================
# DEBT FUNCTIONS
# =====================================================

def add_debt(name, amount, monthly_payment):

    user_id = get_current_user_id()

    return _write("""
        INSERT INTO debts
        (user_id, name, amount, monthly_payment)
        VALUES (?, ?, ?, ?)
    """, (
        user_id,
        name.strip(),
        float(amount),
        float(monthly_payment)
    ))


def get_debts():

    user_id = get_current_user_id()

    return _read("""
        SELECT id, name, amount, monthly_payment
        FROM debts
        WHERE user_id = ?
        ORDER BY id
    """, (user_id,))


def delete_debt(debt_id):

    user_id = get_current_user_id()

    _write("""
        DELETE FROM debts
        WHERE id = ? AND user_id = ?
    """, (debt_id, user_id))


# =====================================================
# DATABASE TEST
# =====================================================

if __name__ == "__main__":

    init_db()

    print("MoneyMentor multi-user database initialized successfully!")

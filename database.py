import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "expense.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL CHECK(transaction_type IN ('Income', 'Expense')),
            amount REAL NOT NULL CHECK(amount > 0),
            category TEXT NOT NULL,
            description TEXT,
            transaction_date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            month TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            UNIQUE(user_id, month, category),
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()


def create_user(username, password_hash):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_user_by_username(username):
    conn = get_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    conn.close()
    return user


def add_transaction(user_id, transaction_type, amount, category, description, transaction_date):
    conn = get_connection()
    conn.execute("""
        INSERT INTO transactions
        (user_id, transaction_type, amount, category, description, transaction_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, transaction_type, amount, category, description, transaction_date))
    conn.commit()
    conn.close()


def get_transactions(user_id):
    conn = get_connection()
    rows = conn.execute("""
        SELECT id, transaction_type, amount, category, description, transaction_date
        FROM transactions
        WHERE user_id = ?
        ORDER BY transaction_date DESC, id DESC
    """, (user_id,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def update_transaction(user_id, transaction_id, transaction_type, amount, category, description, transaction_date):
    conn = get_connection()
    conn.execute("""
        UPDATE transactions
        SET transaction_type = ?, amount = ?, category = ?,
            description = ?, transaction_date = ?
        WHERE id = ? AND user_id = ?
    """, (transaction_type, amount, category, description,
          transaction_date, transaction_id, user_id))
    conn.commit()
    conn.close()


def delete_transaction(user_id, transaction_id):
    conn = get_connection()
    conn.execute(
        "DELETE FROM transactions WHERE id = ? AND user_id = ?",
        (transaction_id, user_id)
    )
    conn.commit()
    conn.close()


def save_budget(user_id, month, category, amount):
    conn = get_connection()
    conn.execute("""
        INSERT INTO budgets (user_id, month, category, amount)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id, month, category)
        DO UPDATE SET amount = excluded.amount
    """, (user_id, month, category, amount))
    conn.commit()
    conn.close()


def get_budgets(user_id, month=None):
    conn = get_connection()
    if month:
        rows = conn.execute("""
            SELECT id, month, category, amount
            FROM budgets WHERE user_id = ? AND month = ?
            ORDER BY category
        """, (user_id, month)).fetchall()
    else:
        rows = conn.execute("""
            SELECT id, month, category, amount
            FROM budgets WHERE user_id = ?
            ORDER BY month DESC, category
        """, (user_id,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_budget(user_id, budget_id):
    conn = get_connection()
    conn.execute(
        "DELETE FROM budgets WHERE id = ? AND user_id = ?",
        (budget_id, user_id)
    )
    conn.commit()
    conn.close()

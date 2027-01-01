import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from werkzeug.security import generate_password_hash


DB_PATH = Path(__file__).resolve().parent.parent / "spendly.db"


def get_db():
    """Open a connection that the caller is responsible for closing."""
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


class DuplicateEmailError(Exception):
    """The email address already belongs to an account."""


def create_user(name, email, password_hash):
    with closing(get_db()) as db, db:
        cursor = db.execute(
            """
            INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)
            ON CONFLICT(email) DO NOTHING
            """,
            (name, email, password_hash),
        )
        if cursor.rowcount == 0:
            raise DuplicateEmailError
        return cursor.lastrowid


def get_user_by_email(email):
    with closing(get_db()) as db:
        return db.execute(
            "SELECT id, email, password_hash FROM users WHERE email = ?", (email,)
        ).fetchone()


def init_db():
    with closing(get_db()) as db, db:
        db.execute("BEGIN")
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)


def seed_db():
    with closing(get_db()) as db, db:
        # Serialize the empty-table check and inserts across startup processes.
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            return

        user_id = db.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@spendly.com", generate_password_hash("demo123")),
        ).lastrowid

        today = date.today()
        samples = [
            (1, "Food", 250.00, "Lunch"),
            (4, "Transport", 120.00, "Cab ride"),
            (7, "Bills", 1500.00, "Electricity bill"),
            (10, "Health", 500.00, "Medicines"),
            (13, "Entertainment", 350.00, "Movie tickets"),
            (16, "Shopping", 1200.00, "Clothing"),
            (20, "Other", 200.00, "Miscellaneous"),
            (24, "Food", 450.00, "Dinner"),
        ]
        db.executemany(
            """
            INSERT INTO expenses (user_id, amount, category, date, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (user_id, amount, category, today.replace(day=day).isoformat(), description)
                for day, category, amount, description in samples
            ],
        )

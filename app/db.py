"""SQLite schema, seeding and connections.

Availability and overdue status are NEVER stored: there is no 'available' or 'is_overdue' column.
"""
import csv
import sqlite3
from pathlib import Path

from app.config import LOAN_PERIOD_DAYS

SCHEMA = f"""
CREATE TABLE IF NOT EXISTS books (
    id    TEXT PRIMARY KEY,
    title TEXT NOT NULL UNIQUE CHECK (length(trim(title)) > 0)
);

-- One row per physical copy. Total copies of a book = number of rows here.
CREATE TABLE IF NOT EXISTS copies (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id TEXT NOT NULL REFERENCES books(id)
);

CREATE TABLE IF NOT EXISTS loans (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id        TEXT    NOT NULL REFERENCES books(id),
    borrower_alias TEXT    NOT NULL CHECK (length(trim(borrower_alias)) > 0),
    checkout_day   INTEGER NOT NULL CHECK (checkout_day >= 1),
    due_day        INTEGER NOT NULL,
    returned       INTEGER NOT NULL DEFAULT 0 CHECK (returned IN (0, 1)),
    CHECK (due_day = checkout_day + {LOAN_PERIOD_DAYS})
);

-- Rule: one alias cannot hold two active loans of the same title.
CREATE UNIQUE INDEX IF NOT EXISTS ux_one_active_loan_per_alias_book
    ON loans (book_id, borrower_alias) WHERE returned = 0;
CREATE INDEX IF NOT EXISTS ix_loans_active ON loans (returned, due_day);
CREATE INDEX IF NOT EXISTS ix_copies_book ON copies (book_id);
"""


def connect(db_path) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=10, isolation_level=None)  # explicit transactions
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path, seed_csv) -> None:
    """Create tables and seed books/copies if the catalogue is empty (safe to call repeatedly)."""
    conn = connect(db_path)
    try:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
            seed(conn, seed_csv)
    finally:
        conn.close()


def seed(conn: sqlite3.Connection, seed_csv) -> None:
    """Create books and one copy row per physical copy from the starter-kit CSV."""
    with open(seed_csv, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    conn.execute("BEGIN IMMEDIATE")
    try:
        for row in rows:
            conn.execute("INSERT INTO books (id, title) VALUES (?, ?)", (row["id"], row["title"]))
            for _ in range(int(row["total_copies"])):
                conn.execute("INSERT INTO copies (book_id) VALUES (?)", (row["id"],))
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise


def reset_db(db_path, seed_csv) -> None:
    """Deterministic reset: wipe all data and re-seed from the untouched CSV."""
    conn = connect(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("DELETE FROM loans")
        conn.execute("DELETE FROM copies")
        conn.execute("DELETE FROM books")
        conn.execute("DELETE FROM sqlite_sequence WHERE name IN ('loans', 'copies')")
        conn.execute("COMMIT")
        seed(conn, seed_csv)
    finally:
        conn.close()

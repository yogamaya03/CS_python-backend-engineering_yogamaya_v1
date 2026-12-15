"""Data access and business rules. All derived values (availability, overdue) are computed here."""
import logging
import sqlite3

from app import errors
from app.config import LOAN_PERIOD_DAYS

log = logging.getLogger("library")

# available = total copies - active (unreturned) loans. Computed on every read.
_BOOK_SELECT = """
SELECT b.id, b.title,
       (SELECT COUNT(*) FROM copies c WHERE c.book_id = b.id) AS total_copies,
       (SELECT COUNT(*) FROM loans  l WHERE l.book_id = b.id AND l.returned = 0) AS active_loans
FROM books b
"""


def _book(row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "total_copies": row["total_copies"],
        "active_loans": row["active_loans"],
        "available_copies": row["total_copies"] - row["active_loans"],
    }


def _loan(row) -> dict:
    return {
        "id": row["id"],
        "book_id": row["book_id"],
        "borrower_alias": row["borrower_alias"],
        "checkout_day": row["checkout_day"],
        "due_day": row["due_day"],
        "returned": bool(row["returned"]),
    }


def list_books(conn: sqlite3.Connection, q: str | None = None) -> list[dict]:
    q = (q or "").strip()
    if q:
        escaped = q.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        rows = conn.execute(
            _BOOK_SELECT + " WHERE lower(b.title) LIKE ? ESCAPE '\\' ORDER BY b.id", (f"%{escaped}%",)
        ).fetchall()
    else:
        rows = conn.execute(_BOOK_SELECT + " ORDER BY b.id").fetchall()
    return [_book(r) for r in rows]


def get_book(conn: sqlite3.Connection, book_id: str) -> dict:
    row = conn.execute(_BOOK_SELECT + " WHERE b.id = ?", (book_id,)).fetchone()
    if row is None:
        raise errors.book_not_found(book_id)
    return _book(row)


def borrow(conn: sqlite3.Connection, book_id: str, borrower_alias: str, checkout_day: int) -> dict:
    """Check and insert inside one write transaction, so two requests cannot both take the last copy."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        book = conn.execute(_BOOK_SELECT + " WHERE b.id = ?", (book_id,)).fetchone()
        if book is None:
            raise errors.book_not_found(book_id)  # nothing has been written
        dup = conn.execute(
            "SELECT 1 FROM loans WHERE book_id = ? AND borrower_alias = ? AND returned = 0",
            (book_id, borrower_alias),
        ).fetchone()
        if dup:
            raise errors.duplicate_loan(book_id)
        if book["total_copies"] - book["active_loans"] <= 0:
            raise errors.no_copies(book_id)
        cur = conn.execute(
            "INSERT INTO loans (book_id, borrower_alias, checkout_day, due_day, returned) VALUES (?, ?, ?, ?, 0)",
            (book_id, borrower_alias, checkout_day, checkout_day + LOAN_PERIOD_DAYS),
        )
        loan_id = cur.lastrowid
        conn.execute("COMMIT")
    except sqlite3.IntegrityError:
        conn.execute("ROLLBACK")
        raise errors.duplicate_loan(book_id)
    except Exception:
        conn.execute("ROLLBACK")
        raise
    log.info("loan_created loan_id=%s book_id=%s", loan_id, book_id)
    return get_loan(conn, loan_id)


def get_loan(conn: sqlite3.Connection, loan_id: int) -> dict:
    row = conn.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
    if row is None:
        raise errors.loan_not_found(loan_id)
    return _loan(row)


def return_loan(conn: sqlite3.Connection, loan_id: int) -> dict:
    """Check current state before changing it: a second return is refused, never silently accepted."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        row = conn.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
        if row is None:
            raise errors.loan_not_found(loan_id)
        if row["returned"]:
            raise errors.already_returned(loan_id)
        conn.execute("UPDATE loans SET returned = 1 WHERE id = ? AND returned = 0", (loan_id,))
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    log.info("loan_returned loan_id=%s", loan_id)
    return get_loan(conn, loan_id)


def overdue_report(conn: sqlite3.Connection, current_day: int) -> dict:
    """Overdue = current_day > due_day AND not returned. Computed from current_day on every call."""
    rows = conn.execute(
        "SELECT * FROM loans WHERE returned = 0 AND ? > due_day ORDER BY due_day, id", (current_day,)
    ).fetchall()
    items = []
    for r in rows:
        item = _loan(r)
        item["days_overdue"] = current_day - r["due_day"]
        items.append(item)
    return {"current_day": current_day, "count": len(items), "overdue_loans": items}

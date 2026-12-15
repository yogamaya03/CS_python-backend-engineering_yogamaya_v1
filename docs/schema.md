# Database schema (SQLite, file `data/library.db`)

Source of truth: `app/db.py` (`SCHEMA`). Seed source: `data/books.csv` (untouched copy of the starter-kit file; raw copy also in `starter-kit/`).

```sql
books  (id TEXT PRIMARY KEY, title TEXT NOT NULL UNIQUE)
copies (id INTEGER PRIMARY KEY AUTOINCREMENT, book_id TEXT NOT NULL REFERENCES books(id))
loans  (id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id TEXT NOT NULL REFERENCES books(id),
        borrower_alias TEXT NOT NULL CHECK (length(trim(borrower_alias)) > 0),
        checkout_day INTEGER NOT NULL CHECK (checkout_day >= 1),
        due_day INTEGER NOT NULL,
        returned INTEGER NOT NULL DEFAULT 0 CHECK (returned IN (0,1)),
        CHECK (due_day = checkout_day + 7))
UNIQUE INDEX ux_one_active_loan_per_alias_book ON loans(book_id, borrower_alias) WHERE returned = 0
```

Seed result: 3 books, 6 copy rows (B1 ×2, B2 ×1, B3 ×3).

## Deliberately NOT stored
- **available copies** – computed: `COUNT(copies of book) − COUNT(loans of book WHERE returned = 0)`.
- **overdue** – computed from the request's `current_day`: `current_day > due_day AND returned = 0`.
A test (`test_overdue_is_recomputed_per_request_and_not_stored`) fails if columns with such names are ever added.

## Safety
- `PRAGMA foreign_keys=ON` on every connection; an orphan loan cannot be inserted.
- Borrow and return run inside `BEGIN IMMEDIATE` transactions (check + write are atomic).
- The partial unique index backs up the "one active loan per alias per title" rule at database level.
- `loans.id` uses AUTOINCREMENT, so loan ids are unique and never reused.

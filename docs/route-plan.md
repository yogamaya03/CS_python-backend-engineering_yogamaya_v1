# Route plan

Planned before implementation. All errors use one shape: `{"error": {"code": "...", "message": "...", "details": [...optional...]}}`.
Days are positive integers ("project days"), not calendar dates. Loan period = 7 days.

| # | Method & path | Inputs | Success | Error cases (status, code) |
|---|---|---|---|---|
| 1 | `GET /health` | – | 200 `{"status":"ok"}` | – |
| 2 | `GET /books?q=` | `q` optional, case-insensitive substring of title (max 100 chars) | 200 list of books with `total_copies`, `active_loans`, `available_copies` | 422 `VALIDATION_ERROR` (q too long) |
| 3 | `GET /books/{book_id}` | path `book_id` (e.g. `B2`) | 200 one book | 404 `BOOK_NOT_FOUND` |
| 4 | `POST /loans` | JSON `book_id` (str), `borrower_alias` (`[A-Za-z0-9_-]{1,32}`), `checkout_day` (int ≥ 1) | 201 loan (`due_day = checkout_day + 7`, `returned=false`) | 422 `VALIDATION_ERROR` (missing/malformed/extra field, bad JSON) · 404 `BOOK_NOT_FOUND` (nothing written) · 409 `NO_COPIES_AVAILABLE` · 409 `DUPLICATE_ACTIVE_LOAN` |
| 5 | `GET /loans/{loan_id}` | path int, 1 .. 2^63-1 | 200 loan | 404 `LOAN_NOT_FOUND` · 422 (non-integer or out-of-range id) |
| 6 | `POST /loans/{loan_id}/return` | path int 1 .. 2^63-1, no body | 200 loan with `returned=true` | 404 `LOAN_NOT_FOUND` · 409 `ALREADY_RETURNED` · 422 (non-integer or out-of-range id) |
| 7 | `GET /loans/overdue?current_day=N` | `current_day` int ≥ 1 **required** (the "as of day N" parameter) | 200 `{current_day, count, overdue_loans[...with days_overdue]}` | 422 `VALIDATION_ERROR` (missing / 0 / non-integer) |

Cross-cutting: unknown route → 404 `NOT_FOUND`; wrong method → 405 `METHOD_NOT_ALLOWED`; any unexpected failure → 500 `INTERNAL_ERROR` with a generic message (no stack trace, no request data).

Order of checks in `POST /loans`: request validation (422) → book exists (404) → alias already holds this title (409) → copy available (409) → insert. All inside one write transaction.

Declared before `GET /loans/{loan_id}`: `GET /loans/overdue`, so "overdue" is not parsed as a loan id.

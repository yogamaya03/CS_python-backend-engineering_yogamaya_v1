# Module map

| File | Responsibility |
|---|---|
| `main.py` | Entry point for `uvicorn main:app`; the only place the app is instantiated (importing `app.*` has no side effects) |
| `app/main.py` | `create_app()`: routes, uniform JSON error handlers (AppError, validation, 404/405, unexpected 500) |
| `app/schemas.py` | Request validation (strict types) |
| `app/service.py` | Business rules and SQL: derive availability/overdue, borrow, return |
| `app/db.py` | Schema, connections, seed, reset |
| `app/errors.py` | Controlled error types (status, code, message) |
| `app/config.py` | DB path (`LIBRARY_DB` env var), seed CSV path, loan period |
| `scripts/seed.py` | Create/seed or `--reset` the database |
| `scripts/capture_examples.py` | Runs the live server and captures real request/response evidence |
| `scripts/mutation_check.py` | Breaks a temporary copy of the code on purpose and records whether tests catch it |
| `tests/` | pytest suite (30 tests) |

## Logging
Standard `logging`, one line per event: `loan_created loan_id= book_id=`, `loan_returned loan_id=`, `controlled_error code= status=`, `unexpected_error type=`. Borrower aliases, request bodies and stack traces are never logged or returned to clients.

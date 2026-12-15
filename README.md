# Library Lending API

A small local lending API (FastAPI + SQLite) for three titles and six copies with a 7-day loan period: list/search books, borrow, return, and report what is overdue. **Availability and overdue status are always derived from the loan records and never stored.** Borrowers are fictional aliases; nothing is hosted publicly.

Built for CareerSwami *Python & Backend Engineering - Project 1: Build a lending API that knows what is overdue*.

## Features
- List and case-insensitive search of books, with derived availability.
- Borrow (7 project-day loan), return, loan lookup.
- Overdue report "as of day N" (`current_day` parameter) so the rule is testable.
- Refusals with correct status codes and readable JSON messages: unknown book (404, nothing written), no copy free (409), second return (409), duplicate loan of a title by one alias (409), invalid input (422).
- SQLite persistence, scripted seed and deterministic reset, atomic borrow/return transactions.
- Logging without borrower data; no stack traces to clients; 30 automated tests.

## What to open first
| Want to see | Open |
|---|---|
| Domain diagram (stored vs derived) | `docs/domain-diagram.png` |
| Route plan incl. every error case | `docs/route-plan.md` |
| Schema | `docs/schema.md` |
| Real captured request/response pairs incl. refusals | `evidence/examples.md` |
| Real test output / proof tests can fail | `evidence/pytest-output.txt`, `evidence/mutation-check.txt` |
| Bug log, release notes, audit | `docs/BUG_LOG.md`, `docs/RELEASE_NOTES.md`, `docs/AUDIT_REPORT.md` |
| API guide | `docs/API_GUIDE.md` |
| File index and submission checklist | `file-index.csv`, `SUBMISSION_GUIDE.md` |

## Requirements
- Python 3.11+ (all recorded results: **Python 3.13.18 and 3.12.3 on Linux**). Not yet run by the author of this package on Windows or Python 3.14 - see "Verify on your machine".
- Packages pinned in `requirements.txt` (fastapi 0.167.0, uvicorn 0.56.0) and `requirements-dev.txt` (adds pytest 9.2.0, httpx2 2.18.1).

## Installation and setup (Windows Command Prompt)
```
cd path\to\LibraryLendingAPI
python --version
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements-dev.txt
```
(If `python` is not found, use `py -3 -m venv venv`. macOS/Linux: `source venv/bin/activate`.)

## Database initialisation / reset
```
python scripts\seed.py --reset
```
Expected output: `books : 3`, `copies: 6`, `loans : 0`. The file is `data\library.db` (git-ignored, created automatically on first start). Seed source: `data\books.csv`.

## Run the API
```
python -m uvicorn main:app --port 8000
```
- Interactive API documentation: **http://127.0.0.1:8000/docs**
- Health check: http://127.0.0.1:8000/health
- Stop with `Ctrl+C`. Use another database file with `set LIBRARY_DB=C:\temp\x.db` before starting.

## Run the tests
```
python -m pytest -v
```
Recorded result: **30 passed** (`evidence/pytest-output.txt`). Tests use temporary databases and do not create `data\library.db`.

## Reproduce the borrow -> overdue -> return demo (explicit days)
With the server running, open a **second** Command Prompt:
```
curl.exe -X POST http://127.0.0.1:8000/loans -H "Content-Type: application/json" -d "{\"book_id\":\"B2\",\"borrower_alias\":\"finch\",\"checkout_day\":3}"
curl.exe "http://127.0.0.1:8000/loans/overdue?current_day=10"
curl.exe "http://127.0.0.1:8000/loans/overdue?current_day=11"
curl.exe -X POST http://127.0.0.1:8000/loans/1/return
curl.exe -X POST http://127.0.0.1:8000/loans/1/return
```
Expected: 201 with `due_day: 10`; day 10 -> `count: 0`; day 11 -> `count: 1`; return -> 200; second return -> 409 `ALREADY_RETURNED`. Reset afterwards: `python scripts\seed.py --reset`.

## Regenerate the evidence yourself
```
python scripts\capture_examples.py     (starts its own server on port 8765 + throwaway DB; expects 27/27 PASS)
python scripts\mutation_check.py       (breaks a temporary copy of the code 5 ways; tests must catch each)
```

## Verify on your machine (what the author could not do)
Run Setup -> Test above on your own Windows computer and record the real outcome in `evidence-log.csv` (rows USER-01/USER-02). Do not claim Windows or Python 3.14 compatibility in your submission unless that run passed.

## Endpoints
| Method & path | Purpose | Success | Refusals |
|---|---|---|---|
| `GET /health` | liveness | 200 | - |
| `GET /books?q=` | list / search | 200 | 422 |
| `GET /books/{book_id}` | one book | 200 | 404 |
| `POST /loans` | borrow `{book_id, borrower_alias, checkout_day}` | 201 | 404, 409, 422 |
| `GET /loans/{loan_id}` | one loan | 200 | 404, 422 |
| `POST /loans/{loan_id}/return` | return | 200 | 404, 409, 422 |
| `GET /loans/overdue?current_day=N` | overdue as of day N | 200 | 422 |

Error shape: `{"error": {"code": "NO_COPIES_AVAILABLE", "message": "...", "details": [...]}}`. Full table: `docs/route-plan.md`; examples: `docs/API_GUIDE.md`.

## Rules implemented
- Days are positive integers (project days). `due_day = checkout_day + 7`. Overdue = `current_day > due_day` and not returned; the due day itself is **not** overdue.
- Available copies = total copies - active loans, computed on every read.
- **Decision:** one alias cannot hold two active loans of the same title (409 `DUPLICATE_ACTIVE_LOAN`).
- **Conflict resolved:** the starter-kit README calls a return "idempotent"; the PDF brief says a second return "must be refused, not silently ignored". The PDF is followed: second return -> 409, stock unchanged.

## Database schema
Tables `books`, `copies`, `loans`; no availability or overdue column. See `docs/schema.md`.

## Project structure
```
LibraryLendingAPI/
  main.py                     entry point (uvicorn main:app)
  app/                        main (routes), service (rules + SQL), db, schemas, errors, config
  scripts/                    seed.py, capture_examples.py, mutation_check.py
  data/books.csv              untouched seed (database file is generated, git-ignored)
  tests/                      pytest suite (30 tests)
  docs/                       diagram, route plan, schema, API guide, module map, bug log, release notes, AI disclosure, audit report
  evidence/                   captured examples, pytest output, mutation check, clean-environment run
  worksheets/                 completed starter-kit worksheets 01-06
  starter-kit/                raw untouched starter files (books.csv, starter-brief.txt)
  evidence-log.csv, file-index.csv, CS_python-backend-engineering_YourName_v1.docx
  SUBMISSION_GUIDE.md, GITHUB_UPLOAD_GUIDE.md
  requirements.txt, requirements-dev.txt, .gitignore
```

## Known limitations
Single-process SQLite (not for many concurrent writers); no authentication; "today" is supplied by the caller; integer loan ids; not yet run on Windows / Python 3.14 by the author; optional stretch (reservation queue, loan history) not built. See `docs/RELEASE_NOTES.md`.

## Attribution and AI disclosure
- Starter data and brief: CareerSwami (`starter-kit/`, `data/books.csv`). Libraries: FastAPI, Uvicorn, Pydantic, pytest, httpx2 (their own licences).
- **AI assistance:** the code, tests, scripts and documents were generated by Claude (Anthropic), then independently re-audited by Claude, which found and fixed real defects (`docs/AUDIT_REPORT.md`). The student must re-run and review the project and state their own checks in `docs/AI_DISCLOSURE.md`.

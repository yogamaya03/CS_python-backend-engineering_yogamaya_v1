# Bug log (real issues found while building; nothing invented)

| # | Found by | What went wrong | Fix | Verified by |
|---|---|---|---|---|
| 1 | Running `scripts/capture_examples.py` for the first time | Script crashed with `TypeError: Object of type bytes is not JSON serializable` when saving the malformed-JSON request (E12). The server behaved correctly (all 26 live checks passed); the fault was in the evidence script. | Request body is stored as text, not bytes. | Re-ran: `26/26 PASS`, `evidence/examples.md` written. |
| 2 | Reading the first captured output | Titles of E15/E16 in the capture script were misleading (said "day 10" while requesting day 8; included a stray loan id). Documentation defect, not API behaviour. | Titles rewritten to match the request. | `evidence/examples.md` re-generated. |
| 3 | First pytest run | `StarletteDeprecationWarning`: TestClient with `httpx` is deprecated. | Dev dependency switched to `httpx2==2.18.1`. | pytest re-run: warning gone, all tests pass. |
| 4 | Independent audit of the v1 ZIP | `GET /loans/99999999999999999999` and `POST .../return` returned **500 INTERNAL_ERROR** (`OverflowError`: id too large for SQLite). Controlled JSON, but a client mistake must not be a server error. | Loan id path parameter validated to 1 .. 2^63-1 -> 422. | Test `test_out_of_range_loan_ids_are_422_not_500`; live capture E27. |
| 5 | Independent audit of the v1 ZIP | Running pytest created `data/library.db` because `app/main.py` built the app at import time; README claimed tests never touch it. | App is now created only in root `main.py`. README claim is now true. | Test `test_importing_app_package_does_not_create_a_database`; `data/` contained only `books.csv` after pytest. |
| 6 | Independent audit of the v1 ZIP | `mutation-check.txt` had been typed by hand (not reproducible); `evidence-log.csv` links used anchors that do not exist; `worksheet-06` used `;` as a command separator (invalid in CMD). | Added `scripts/mutation_check.py` (5 mutations, real output); links changed to "section E01" form; `;` replaced by "then". | Script run: all 5 detected; files re-checked. |

## Design decisions (not bugs)
- The PDF brief says a second return "must be refused, not silently ignored"; the starter-kit README says a return is "idempotent". The PDF wins: second return → 409 `ALREADY_RETURNED`, stock unchanged. The README's actual safety goal (stock cannot increase twice) is met either way.
- One alias may not hold two active loans of the same title (brief says to decide and document): 409 `DUPLICATE_ACTIVE_LOAN`.

## Test-quality check
To confirm tests can fail, `scripts/mutation_check.py` applies five deliberate breaks to a temporary copy of the code (never your files) and records real pytest results in `evidence/mutation-check.txt`. All five were caught.

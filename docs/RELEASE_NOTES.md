# Release notes

## v1.0.1 (post-audit)
- Fix: out-of-range loan ids now 422 instead of 500.
- Fix: importing the package no longer creates a database file.
- Added reproducible mutation-check script, 2 more tests (30 total), capture E27, GitHub upload guide, audit report.
- Docs corrected (README claims, evidence-log links, CMD syntax in worksheet-06).

## v1.0.0
- Endpoints: health, list/search books, book lookup, borrow, loan lookup, return, overdue report (with `current_day`).
- SQLite persistence; schema + seed script (3 books, 6 copies); deterministic reset (`python scripts/seed.py --reset`).
- Availability and overdue are derived on read; no stored flags.
- Refusals: unknown book (404, nothing written), no copies (409), duplicate active loan (409), duplicate return (409), unknown loan (404), invalid input (422), uniform JSON errors including 500.
- Atomic borrow/return transactions; concurrency test shows only one of 8 simultaneous borrowers gets the last copy.
- Concise logging with no borrower data; 30 automated tests (as of v1.0.1: 28 at v1.0.0).

## Known limitations
- Single-process SQLite; not designed for many concurrent writers or multiple servers.
- No authentication (local, fictional-alias project by design).
- "Today" is supplied by the caller (`current_day`); the server has no clock of its own.
- Loan ids are integers (`1`, `2`…) rather than `L1` strings.
- Tested on Python 3.13.18 and 3.12.3 on Linux; Windows and Python 3.14 not executed by the author of this package (see README).
- No reservation queue or per-alias loan history (optional stretch, not attempted).

## Next step
Add the optional per-alias loan-history endpoint (`GET /loans?alias=`) and tests.

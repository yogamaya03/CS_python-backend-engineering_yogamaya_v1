# Independent audit report (v1 ZIP -> v1.0.1)

Method: the v1 ZIP was extracted into an empty folder and treated as untrusted. Every claim in its README / guides was re-checked by running code, probing edge cases the tests did not cover, and reading each deliverable's contents (not just its existence). All results below are from real runs.

## 1. The assignment in brief (authoritative: PDF brief, then starter kit)
- **Objective:** local lending API; three books (B1 Python Basics x2, B2 Design Notes x1, B3 Data Stories x3); 7-project-day loans; list/search, borrow, return, overdue report. "Available" and "overdue" are derived, never stored.
- **Four rules (each needs a worked example incl. refusal):** second copy of a one-copy book refused while first is out; overdue = `current_day > due_day` and not returned (due day is not overdue); returning twice is refused, not ignored; borrowing a nonexistent book -> clear 404, nothing written.
- **Also required:** overdue endpoint takes the evaluation day; validate input before any write; no 500 with empty body; fictional aliases; no secrets; decide and document open rules (e.g. alias holding two copies); FastAPI or Flask + SQLite; no paid tools / public hosting.
- **Deliverables:** domain diagram (derived values marked), route plan (method, path, inputs, success, each error), setup README with exact commands and pinned versions; schema + seed script (3 books, 6 copies), data-access code deriving availability and overdue, captured request/response examples incl. every refusal. Kit adds: 10+ tests (unknown IDs, zero copies, duplicate return, overdue boundary), bug log, module map, release notes, evidence log, file index, worksheets 01-06, workbook, API guide/demo, reproducible reset and restart checks, AI disclosure.
- **Assessed:** problem & requirements 20%, core artefact 40%, validation & evidence 25%, clarity & reproducibility 15%. Evidence = expected -> actual -> captured output -> conclusion, plus what the evidence does not establish.
- **Submission:** one link (Drive/GitHub/etc.), set to "anyone with the link can view", with a README saying what to open first; name `CS_python-backend-engineering_YourName_v1`; submit once at the end.

## 2. Conflicts between instructions and how each was resolved
| Conflict | Resolution |
|---|---|
| Kit README: return is "idempotent"; PDF: second return "must be refused, not silently ignored" | PDF followed: 409 `ALREADY_RETURNED`, stock unchanged. |
| PDF: submit **one** link on the dashboard; kit: per-checkpoint Classroom turn-ins named `CS_Track_Wxx_YourName_v1` | Not resolvable from the files. Package works for both; **ask your mentor** which applies. |
| PDF: routes are yours; kit: "suggested routes" | Kit's suggested routes were used. |
| Kit: create folders Brief/Research/Build/Test/Final; your request: app/tests/data/docs/evidence | Your structure kept; mapping: Brief = `starter-kit/`, Research = `docs/`, Build = `app/` + `scripts/`, Test = `tests/` + `evidence/`, Final = root documents. |
| Your first prompt: "current date"; brief: integer project days | Project days used. |
| Kit schedule (45 days, six checkpoints) vs PDF (two weeks, one submission) | Content for all six checkpoints is included; submit once as the PDF says. |

## 3. Defects found in the v1 ZIP
| # | Defect | Severity | Status |
|---|---|---|---|
| 1 | Out-of-range loan id (e.g. 99999999999999999999) -> 500 `OverflowError` | Real bug (violates "refusals need correct status") | Fixed, test + live capture E27 |
| 2 | pytest created `data/library.db`; README claimed it never does | Real bug + false claim | Fixed, test added |
| 3 | `mutation-check.txt` hand-written, not reproducible | Weak evidence | Replaced by `scripts/mutation_check.py` real output (5 mutations, all detected) |
| 4 | `evidence-log.csv` links used non-existent anchors | Doc defect | Fixed |
| 5 | `worksheet-06.csv` used `;` as CMD separator | Doc defect | Fixed |
| 6 | README lacked structure tree, features, attribution section | Missing content | Added |
| 7 | Counts in docs (28 tests, 26 captures, 3 bugs) outdated after fixes | Inconsistency | All updated to 30 / 27 / 6 |

No fabricated results were found in v1: its test, capture and clean-install claims were reproduced exactly. Its bug-log entries 1-3 were real.

## 4. Requirement audit
| Requirement | Status |
|---|---|
| List + case-insensitive search; derived availability | Verified complete |
| Borrow, due = checkout + 7 | Verified complete |
| Return; duplicate return refused; stock not inflated | Verified complete |
| Overdue report with `current_day`; boundary (day 10 no / day 11 yes; day 8 no / day 9 yes) | Verified complete |
| Nonexistent book -> 404, nothing written | Verified complete |
| Zero copies -> refused; stock never negative | Verified complete |
| Input validation before writes; malformed JSON -> 422 | Verified complete |
| Out-of-range ids -> controlled error | Fixed and verified |
| No stored availability / overdue columns | Verified complete |
| SQLite schema, seed (3 books/6 copies), reset, restart persistence | Verified complete |
| Atomic borrow/return, concurrency safe (8 threads, 1 winner) | Verified complete |
| 10+ tests incl. required cases (30 present) | Verified complete |
| Tests able to fail (5 deliberate breaks) | Fixed and verified (reproducible script) |
| Domain diagram, route plan, schema, module map, API guide | Verified complete (contents re-read; diagram rendered and viewed) |
| Bug log, release notes, AI disclosure | Fixed and verified (bug log now 6 real entries); disclosure lines for the student -> **Still requires your action** |
| Evidence log, file index, worksheets 01-06 | Fixed and verified; USER rows honestly "not run" -> **Still requires your action** |
| Workbook DOCX | Filled; name, skills/goal, weekly plan, work log, ticks -> **Still requires your action** |
| README with all requested sections | Fixed and verified |
| Clean install from pinned requirements (Linux, Py 3.13 and 3.12) | Verified complete (`evidence/clean-env-run.txt`) |
| Windows run; Python 3.14.11 | **Not verified** - requires your computer |
| Screenshot of API (optional) | **Still requires your action** (none fabricated) |
| Sharing link / dashboard submission | **Still requires your action** |
| Optional stretch; checkpoint 07 | Not attempted (optional) |

## 5. What this audit does not establish
Behaviour on Windows or Python 3.14; heavy load; whether your mentor's platform wants a single dashboard link or Classroom turn-ins; that you understand the code (you should read it before submitting).

# Submission guide and final checklist

Status legend: **VERIFIED** = I ran/inspected it in the build environment. **YOU** = only you can do it. Nothing has been submitted.

## 1. Requirement-by-requirement checklist (updated after the independent audit - see `docs/AUDIT_REPORT.md`) (PDF brief + starter kit)

| # | Requirement (source) | Where | Status |
|---|---|---|---|
| 1 | List and search books; case-insensitive search (brief s3, kit) | `GET /books?q=` ; tests T01-T03 | VERIFIED |
| 2 | Borrow; due = checkout + 7 days (brief s3) | `POST /loans` ; E06, T05 | VERIFIED |
| 3 | Return (brief s3) | `POST /loans/{id}/return` ; E19 | VERIFIED |
| 4 | Overdue report that takes the evaluation day (brief s2, s5, s6) | `GET /loans/overdue?current_day=` ; E15-E17 | VERIFIED |
| 5 | Rule: second copy of one-copy book refused while first is out | E08, T06 | VERIFIED |
| 6 | Rule: overdue = current_day > due_day and not returned; due day is not overdue | E16, E17, T11, T12 | VERIFIED |
| 7 | Rule: second return refused, not ignored; stock not inflated | E20, E21, T10 | VERIFIED |
| 8 | Rule: nonexistent book -> clear 404, nothing written | E09, T07 | VERIFIED |
| 9 | Availability and overdue never stored | `docs/schema.md`, `docs/domain-diagram.png`, T13 | VERIFIED |
| 10 | Validate input at the edge (missing alias, bad ids/days) before writing | E10-E12, T08 | VERIFIED |
| 11 | Every refusal has a correct status code and readable message; no empty-body 500 | E05, E08-E12, E14, E18, E20, E22, E24, E27; 500 test T17 | VERIFIED |
| 12 | Open rule decided, documented, enforced (alias + same title) | README, E14 | VERIFIED |
| 13 | Domain diagram marking availability/overdue as derived | `docs/domain-diagram.png` | VERIFIED (rendered and viewed) |
| 14 | Route plan: method, path, inputs, success, each error | `docs/route-plan.md` | VERIFIED |
| 15 | Setup README, exact commands, pinned versions | `README.md`, `requirements*.txt` | VERIFIED on Linux Py 3.13/3.12 from empty folder (`evidence/clean-env-run.txt`); **YOU** on Windows |
| 16 | Schema + seed script creating 3 books, 6 copies | `app/db.py`, `scripts/seed.py` | VERIFIED |
| 17 | Data access code deriving availability and overdue | `app/service.py` | VERIFIED |
| 18 | Captured examples for borrow, return, search, overdue, with refusals | `evidence/examples.md` (27 real captures) | VERIFIED |
| 19 | Restart preserves data; deterministic reset | E25-E26, T15, `seed.py --reset` | VERIFIED |
| 20 | At least 10 automated tests incl. unknown IDs, zero copies, duplicate return, overdue boundary | `tests/test_api.py` (30), `evidence/pytest-output.txt` | VERIFIED |
| 21 | Bug log with real bugs | `docs/BUG_LOG.md` (6 real entries) | VERIFIED |
| 22 | Logging without private data or client stack traces | `docs/module-map.md`, T17 | VERIFIED |
| 23 | Module map and release notes | `docs/module-map.md`, `docs/RELEASE_NOTES.md` | VERIFIED |
| 24 | Fictional aliases; no secrets; no public hosting | aliases finch/heron/wren; no credentials in repo | VERIFIED (inspect before upload) |
| 25 | Kit worksheets 01-06, evidence-log.csv, file-index.csv completed | `worksheets/`, root CSVs | VERIFIED filled; rows marked "not run" are honest |
| 26 | Student workbook completed | `CS_python-backend-engineering_YourName_v1.docx` | Filled; **YOU** complete name, skills/goal, weekly plan, ticks |
| 27 | Disclose AI assistance and what you checked yourself | `docs/AI_DISCLOSURE.md` | **YOU** fill in your own two lines |
| 28 | Final reflection: one limitation + next step | `docs/RELEASE_NOTES.md` | VERIFIED (limitations + next step) |
| 29 | Run on your own machine (Windows, Python 3.14.11) | README steps | **YOU** (see s3) |
| 30 | Screenshot of API (optional; never a substitute for code) | `evidence/screenshots/` | **YOU** (I did not fabricate any) |
| 33 | Independent re-audit of v1, defects fixed | `docs/AUDIT_REPORT.md`, bug log #4-6 | VERIFIED |
| 31 | Optional stretch (queue / history) | not built | Skipped, labelled in release notes |
| 32 | Checkpoint 07 optional extension | not applicable | Skipped |

## 2. Not established by my evidence
Behaviour on your Windows machine and Python 3.14; heavy multi-client load; the live 500 path (covered by one automated test only).

## 3. Your actions (about 15 minutes)
1. Download/unzip the package to e.g. `C:\Users\<you>\LibraryLendingAPI_v1` (keep your old folder as backup).
2. Follow `README.md` Setup, Seed, Test, Run. Confirm `30 passed`. If anything differs, copy the error to me.
3. Open http://127.0.0.1:8000/docs, take a screenshot of the page after trying a borrow, save in `evidence\screenshots\`.
4. In `evidence-log.csv` update rows USER-01 and USER-02 with what you actually saw.
5. Fill the two lines in `docs\AI_DISCLOSURE.md`; fill the `[STUDENT TO COMPLETE]` fields in the .docx.
6. Rename the DOCX and the upload folder, replacing `YourName` with your name: `CS_python-backend-engineering_YourName_v1`.
7. Delete the `venv` folder and `data\library.db` before uploading.

## 4. How to submit (from the brief, section 8)
1. Put the folder somewhere with a link: **GitHub** (public repo; step-by-step in `GITHUB_UPLOAD_GUIDE.md`) or Google Drive. `.gitignore` already excludes venv and the DB.
2. Set sharing to **"Anyone with the link can view"**. A locked link is the most common reason a submission comes back. Test it in a private/incognito window.
3. Name it `CS_python-backend-engineering_YourName_v1` (increase to `_v2` after feedback).
4. `README.md` already says what to open first.
5. Open your CareerSwami dashboard, paste the single link into the submit box, add a line or two (e.g. "Python 3.14.11 on Windows; AI assistance disclosed in docs/AI_DISCLOSURE.md; optional stretch not attempted").
6. Submit **once**, at the end (brief s5).
7. Problems: support@careerswami.com from the email you enrolled with.

**Needs your confirmation:** the starter kit also describes Classroom assignments per checkpoint (*Add or create -> attach worksheet and files -> Turn in*, naming `CS_Track_Wxx_YourName_v1`), while the PDF says one link on the dashboard. If your mentor released Classroom checkpoint assignments, attach the matching `worksheets\worksheet-0N.csv` plus the link there too. Ask your mentor which applies; I cannot see your platform.

I have not submitted anything, and no mentor approval is claimed.

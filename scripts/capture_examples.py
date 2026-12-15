"""Start the REAL server (uvicorn) on a throwaway database, send real HTTP requests, and write
evidence/examples.md + evidence/examples.json. Nothing here is hand-written: every response is captured.

Run (from the project root, venv active):   python scripts/capture_examples.py
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = 8765
BASE = f"http://127.0.0.1:{PORT}"
results = []


def call(method, path, body=None, raw=None):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignore any system HTTP proxy for localhost
    try:
        with opener.open(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def step(sid, title, expected_status, method, path, body=None, raw=None, expect=None, expect_text=""):
    status, resp = call(method, path, body, raw)
    ok = status == expected_status and (expect(resp) if expect else True)
    results.append(dict(id=sid, title=title, method=method, path=path, request_body=body if body is not None else (raw.decode() if raw is not None else None),
                        expected=f"HTTP {expected_status}. {expect_text}".strip(), actual_status=status,
                        actual_response=resp, result="PASS" if ok else "FAIL"))
    print(f"{sid:<5} {'PASS' if ok else 'FAIL'}  {method} {path} -> {status}")
    return resp


def start(db):
    env = dict(os.environ, LIBRARY_DB=db)
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--port", str(PORT), "--log-level", "warning"],
                         cwd=ROOT, env=env)
    for _ in range(50):
        try:
            call("GET", "/health")
            return p
        except Exception:
            time.sleep(0.2)
    p.kill()
    raise SystemExit("server did not start")


def main():
    tmp = tempfile.mkdtemp()
    db = str(Path(tmp) / "capture.db")
    subprocess.run([sys.executable, "scripts/seed.py", "--reset"], cwd=ROOT, env=dict(os.environ, LIBRARY_DB=db), check=True)
    p = start(db)
    try:
        step("E01", "Health check", 200, "GET", "/health", expect=lambda r: r == {"status": "ok"})
        step("E02", "List all books (6 copies available in total)", 200, "GET", "/books",
             expect=lambda r: sum(b["available_copies"] for b in r) == 6, expect_text="B1=2, B2=1, B3=3 available.")
        step("E03", "Search, case-insensitive", 200, "GET", "/books?q=dEsIgN",
             expect=lambda r: [b["id"] for b in r] == ["B2"], expect_text="Only B2 Design Notes.")
        step("E04", "Look up one book", 200, "GET", "/books/B2", expect=lambda r: r["available_copies"] == 1)
        step("E05", "REFUSAL: look up a missing book", 404, "GET", "/books/B99", expect=lambda r: r["error"]["code"] == "BOOK_NOT_FOUND")
        loan = step("E06", "Borrow the only copy of B2 (checkout day 3 -> due day 10)", 201, "POST", "/loans",
                    {"book_id": "B2", "borrower_alias": "finch", "checkout_day": 3},
                    expect=lambda r: r["due_day"] == 10 and r["returned"] is False, expect_text="due_day 10, returned false.")
        lid = loan["id"]
        step("E07", "Availability of B2 is now derived as 0", 200, "GET", "/books/B2", expect=lambda r: r["available_copies"] == 0)
        step("E08", "REFUSAL: second borrow of one-copy book while first is out", 409, "POST", "/loans",
             {"book_id": "B2", "borrower_alias": "heron", "checkout_day": 4},
             expect=lambda r: r["error"]["code"] == "NO_COPIES_AVAILABLE")
        step("E09", "REFUSAL: borrow nonexistent book", 404, "POST", "/loans",
             {"book_id": "B99", "borrower_alias": "finch", "checkout_day": 3}, expect=lambda r: r["error"]["code"] == "BOOK_NOT_FOUND")
        step("E10", "REFUSAL: missing borrower_alias", 422, "POST", "/loans", {"book_id": "B1", "checkout_day": 3},
             expect=lambda r: r["error"]["code"] == "VALIDATION_ERROR")
        step("E11", "REFUSAL: checkout_day 0 (must be positive)", 422, "POST", "/loans",
             {"book_id": "B1", "borrower_alias": "finch", "checkout_day": 0}, expect=lambda r: r["error"]["code"] == "VALIDATION_ERROR")
        step("E12", "REFUSAL: malformed JSON body", 422, "POST", "/loans", raw=b"{not json",
             expect=lambda r: r["error"]["code"] == "VALIDATION_ERROR")
        step("E13", "Borrow B3 once", 201, "POST", "/loans", {"book_id": "B3", "borrower_alias": "wren", "checkout_day": 1})
        step("E14", "REFUSAL: same alias borrows second copy of same title", 409, "POST", "/loans",
             {"book_id": "B3", "borrower_alias": "wren", "checkout_day": 2}, expect=lambda r: r["error"]["code"] == "DUPLICATE_ACTIVE_LOAN")
        step("E15", "Overdue report on day 8: nothing overdue yet", 200, "GET", "/loans/overdue?current_day=8",
             expect=lambda r: r["count"] == 0, expect_text="Day 8: nothing overdue (B3 loan due day 8, B2 due day 10).")
        step("E16", "Overdue report on day 10: B3 loan (due 8) is overdue by 2; B2 loan (due day 10) is NOT overdue on its due day", 200, "GET", "/loans/overdue?current_day=10",
             expect=lambda r: r["count"] == 1 and r["overdue_loans"][0]["book_id"] == "B3")
        step("E17", "Overdue on day 11: B2 loan now overdue by 1 (11 > 10)", 200, "GET", "/loans/overdue?current_day=11",
             expect=lambda r: r["count"] == 2 and any(x["id"] == lid and x["days_overdue"] == 1 for x in r["overdue_loans"]))
        step("E18", "REFUSAL: overdue without current_day", 422, "GET", "/loans/overdue", expect=lambda r: r["error"]["code"] == "VALIDATION_ERROR")
        step("E19", "Return the B2 loan", 200, "POST", f"/loans/{lid}/return", expect=lambda r: r["returned"] is True)
        step("E20", "REFUSAL: return the same loan a second time", 409, "POST", f"/loans/{lid}/return",
             expect=lambda r: r["error"]["code"] == "ALREADY_RETURNED")
        step("E21", "Stock was not inflated by the duplicate return (B2 available = 1 of 1)", 200, "GET", "/books/B2",
             expect=lambda r: r["available_copies"] == 1 and r["total_copies"] == 1)
        step("E22", "REFUSAL: return an unknown loan", 404, "POST", "/loans/999/return", expect=lambda r: r["error"]["code"] == "LOAN_NOT_FOUND")
        step("E23", "Returned loan no longer overdue on day 11", 200, "GET", "/loans/overdue?current_day=11",
             expect=lambda r: r["count"] == 1 and r["overdue_loans"][0]["book_id"] == "B3")
        step("E24", "REFUSAL: unknown route gives controlled JSON error", 404, "GET", "/nope", expect=lambda r: r["error"]["code"] == "NOT_FOUND")
        step("E27", "REFUSAL: loan id too large for the database -> 422 (not a crash)", 422, "GET", "/loans/99999999999999999999",
             expect=lambda r: r["error"]["code"] == "VALIDATION_ERROR")
        # --- restart persistence: stop the server process, start a new one on the same database file ---
        before = call("GET", "/loans/overdue?current_day=11")[1]
        p.terminate(); p.wait()
        p = start(db)
        after = step("E25", "After STOPPING and RESTARTING the server: overdue report unchanged", 200, "GET", "/loans/overdue?current_day=11",
                     expect=lambda r: r == before, expect_text="Identical to E23 response (data persisted in SQLite).")
        step("E26", "After restart: B3 still has 2 of 3 copies available (not re-seeded)", 200, "GET", "/books/B3",
             expect=lambda r: r["available_copies"] == 2)
    finally:
        p.terminate(); p.wait()

    out = ROOT / "evidence"
    out.mkdir(exist_ok=True)
    (out / "examples.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    lines = ["# Captured request/response examples", "",
             "Generated by `python scripts/capture_examples.py` against a real running uvicorn server and a throwaway SQLite database.",
             "Every response below was captured, not typed. Format: expected -> actual -> captured pair -> result.", ""]
    for r in results:
        lines += [f"## {r['id']} - {r['title']}", f"- **Expected:** {r['expected']}",
                  f"- **Actual status:** {r['actual_status']}   **Result:** {r['result']}", "", "```http",
                  f"{r['method']} {r['path']}"]
        if r["request_body"] is not None:
            b = r["request_body"]
            lines.append(b if isinstance(b, str) else json.dumps(b))
        lines += ["", f"HTTP {r['actual_status']}", json.dumps(r["actual_response"], indent=2), "```", ""]
    passed = sum(r["result"] == "PASS" for r in results)
    lines += ["## Summary", f"{passed}/{len(results)} captured checks matched their expected result.", "",
              "**What this does not establish:** behaviour under many simultaneous clients, other Python versions, other operating systems,",
              "or the 500-error path (that path is exercised only by the automated test that forces an internal error)."]
    (out / "examples.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"\n{passed}/{len(results)} PASS  -> evidence/examples.md, evidence/examples.json")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()

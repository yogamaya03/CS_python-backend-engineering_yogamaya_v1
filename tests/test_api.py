import sqlite3

from app.config import SEED_CSV
from app.main import create_app
from fastapi.testclient import TestClient

from tests.conftest import borrow, loan_count


# ---------- listing, search, lookup ----------
def test_list_books_returns_seed_catalogue(client):
    r = client.get("/books")
    assert r.status_code == 200
    books = {b["id"]: b for b in r.json()}
    assert {k: v["total_copies"] for k, v in books.items()} == {"B1": 2, "B2": 1, "B3": 3}
    assert books["B2"]["title"] == "Design Notes"
    assert sum(b["available_copies"] for b in books.values()) == 6


def test_search_is_case_insensitive_and_partial(client):
    assert [b["id"] for b in client.get("/books", params={"q": "DESIGN"}).json()] == ["B2"]
    assert [b["id"] for b in client.get("/books", params={"q": "stor"}).json()] == ["B3"]
    assert client.get("/books", params={"q": "nomatch"}).json() == []


def test_search_treats_percent_literally(client):
    assert client.get("/books", params={"q": "%"}).json() == []


def test_get_book_by_id(client):
    r = client.get("/books/B3")
    assert r.status_code == 200
    assert r.json()["title"] == "Data Stories"
    assert r.json()["available_copies"] == 3


def test_get_missing_book_returns_404(client):
    r = client.get("/books/B99")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "BOOK_NOT_FOUND"


# ---------- borrowing ----------
def test_borrow_success_sets_due_day_and_reduces_availability(client):
    r = borrow(client, "B1", "finch", day=3)
    assert r.status_code == 201
    loan = r.json()
    assert (loan["checkout_day"], loan["due_day"], loan["returned"]) == (3, 10, False)
    assert client.get("/books/B1").json()["available_copies"] == 1


def test_borrow_one_copy_book_twice_is_refused(client, db_path):
    assert borrow(client, "B2", "finch").status_code == 201
    r = borrow(client, "B2", "heron")
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "NO_COPIES_AVAILABLE"
    assert loan_count(db_path) == 1
    assert client.get("/books/B2").json()["available_copies"] == 0  # never negative


def test_borrow_nonexistent_book_is_404_and_writes_nothing(client, db_path):
    r = borrow(client, "B99")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "BOOK_NOT_FOUND"
    assert loan_count(db_path) == 0


def test_same_alias_cannot_hold_two_copies_of_same_title(client, db_path):
    assert borrow(client, "B3", "finch").status_code == 201
    r = borrow(client, "B3", "finch")
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "DUPLICATE_ACTIVE_LOAN"
    assert loan_count(db_path) == 1


def test_invalid_borrow_requests_are_rejected_before_any_write(client, db_path):
    bad = [
        {"book_id": "B1", "checkout_day": 1},                                         # missing alias
        {"book_id": "B1", "borrower_alias": "", "checkout_day": 1},                   # empty alias
        {"book_id": "B1", "borrower_alias": "a b!", "checkout_day": 1},               # illegal chars
        {"borrower_alias": "finch", "checkout_day": 1},                               # missing book
        {"book_id": "B1", "borrower_alias": "finch"},                                 # missing day
        {"book_id": "B1", "borrower_alias": "finch", "checkout_day": 0},              # not positive
        {"book_id": "B1", "borrower_alias": "finch", "checkout_day": -4},
        {"book_id": "B1", "borrower_alias": "finch", "checkout_day": "3"},            # string
        {"book_id": "B1", "borrower_alias": "finch", "checkout_day": 2.5},            # float
        {"book_id": "B1", "borrower_alias": "finch", "checkout_day": True},           # bool
        {"book_id": "B1", "borrower_alias": "finch", "checkout_day": 1, "due_day": 1},  # extra field
    ]
    for payload in bad:
        r = client.post("/loans", json=payload)
        assert r.status_code == 422, payload
        assert r.json()["error"]["code"] == "VALIDATION_ERROR"
    assert loan_count(db_path) == 0


def test_malformed_json_is_422_not_500(client):
    r = client.post("/loans", content="{not json", headers={"content-type": "application/json"})
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "VALIDATION_ERROR"


# ---------- returning ----------
def test_return_success_restores_availability(client):
    loan_id = borrow(client, "B2", "finch").json()["id"]
    assert client.get("/books/B2").json()["available_copies"] == 0
    r = client.post(f"/loans/{loan_id}/return")
    assert r.status_code == 200
    assert r.json()["returned"] is True
    assert client.get("/books/B2").json()["available_copies"] == 1


def test_duplicate_return_is_refused_and_stock_not_inflated(client):
    loan_id = borrow(client, "B2", "finch").json()["id"]
    assert client.post(f"/loans/{loan_id}/return").status_code == 200
    r = client.post(f"/loans/{loan_id}/return")
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "ALREADY_RETURNED"
    book = client.get("/books/B2").json()
    assert book["available_copies"] == 1 == book["total_copies"]


def test_return_unknown_loan_is_404(client):
    r = client.post("/loans/999/return")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "LOAN_NOT_FOUND"


def test_return_non_numeric_loan_id_is_422(client):
    assert client.post("/loans/abc/return").status_code == 422


def test_book_can_be_borrowed_again_after_return(client):
    first = borrow(client, "B2", "finch").json()["id"]
    client.post(f"/loans/{first}/return")
    r = borrow(client, "B2", "heron", day=2)
    assert r.status_code == 201
    assert r.json()["id"] != first  # unique loan ids


# ---------- overdue (derived, boundary) ----------
def test_overdue_boundary_matches_brief_worked_example(client):
    # Brief: checkout day 3, due day 10. Day 10 -> not overdue; day 11 -> overdue.
    loan = borrow(client, "B2", "finch", day=3).json()
    assert loan["due_day"] == 10
    on_due = client.get("/loans/overdue", params={"current_day": 10}).json()
    assert on_due["count"] == 0
    after = client.get("/loans/overdue", params={"current_day": 11}).json()
    assert after["count"] == 1
    assert after["overdue_loans"][0]["id"] == loan["id"]
    assert after["overdue_loans"][0]["days_overdue"] == 1


def test_starter_kit_example_day1_due_day8_overdue_day9(client):
    borrow(client, "B1", "finch", day=1)
    assert client.get("/loans/overdue", params={"current_day": 8}).json()["count"] == 0
    assert client.get("/loans/overdue", params={"current_day": 9}).json()["count"] == 1


def test_returned_loans_are_never_overdue(client):
    loan_id = borrow(client, "B1", "finch", day=1).json()["id"]
    client.post(f"/loans/{loan_id}/return")
    assert client.get("/loans/overdue", params={"current_day": 500}).json()["count"] == 0


def test_overdue_is_recomputed_per_request_and_not_stored(client, db_path):
    borrow(client, "B1", "finch", day=1)
    assert client.get("/loans/overdue", params={"current_day": 20}).json()["count"] == 1
    assert client.get("/loans/overdue", params={"current_day": 5}).json()["count"] == 0  # earlier day again
    conn = sqlite3.connect(db_path)
    cols = {r[1] for t in ("books", "copies", "loans") for r in conn.execute(f"PRAGMA table_info({t})")}
    conn.close()
    assert not {"available", "available_copies", "is_overdue", "overdue"} & cols


def test_overdue_requires_valid_current_day(client):
    assert client.get("/loans/overdue").status_code == 422
    assert client.get("/loans/overdue", params={"current_day": 0}).status_code == 422
    assert client.get("/loans/overdue", params={"current_day": "x"}).status_code == 422


# ---------- availability ----------
def test_availability_is_total_minus_active_loans(client):
    ids = [borrow(client, "B3", a).json()["id"] for a in ("finch", "heron", "wren")]
    assert client.get("/books/B3").json()["available_copies"] == 0
    assert borrow(client, "B3", "robin").status_code == 409
    client.post(f"/loans/{ids[0]}/return")
    book = client.get("/books/B3").json()
    assert (book["total_copies"], book["active_loans"], book["available_copies"]) == (3, 2, 1)


# ---------- persistence, errors ----------
def test_data_survives_application_restart(db_path):
    first = TestClient(create_app(db_path, SEED_CSV))
    loan_id = borrow(first, "B2", "finch", day=3).json()["id"]
    second = TestClient(create_app(db_path, SEED_CSV))  # new app instance on the same database file
    assert second.get(f"/loans/{loan_id}").json()["borrower_alias"] == "finch"
    assert second.get("/books/B2").json()["available_copies"] == 0
    assert len(second.get("/books").json()) == 3  # restart did not re-seed / duplicate books


def test_unknown_route_and_wrong_method_use_controlled_errors(client):
    r = client.get("/nope")
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"
    r = client.delete("/books")
    assert r.status_code == 405 and r.json()["error"]["code"] == "METHOD_NOT_ALLOWED"


def test_unexpected_error_returns_json_500_without_stack_trace(db_path, monkeypatch):
    from app import service
    app = create_app(db_path, SEED_CSV)

    def boom(*a, **k):
        raise RuntimeError("secret internal detail")

    monkeypatch.setattr(service, "list_books", boom)
    r = TestClient(app, raise_server_exceptions=False).get("/books")
    assert r.status_code == 500
    assert r.json()["error"]["code"] == "INTERNAL_ERROR"
    assert "secret" not in r.text and "Traceback" not in r.text


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


# ---------- safety under concurrency, reset ----------
def test_concurrent_borrows_cannot_oversell_last_copy(db_path):
    from concurrent.futures import ThreadPoolExecutor
    from app import db, errors, service

    create_app(db_path, SEED_CSV)  # create + seed

    def attempt(alias):
        conn = db.connect(db_path)
        try:
            service.borrow(conn, "B2", alias, 1)
            return "ok"
        except errors.AppError as e:
            return e.code
        finally:
            conn.close()

    with ThreadPoolExecutor(max_workers=8) as pool:
        outcomes = list(pool.map(attempt, [f"user{i}" for i in range(8)]))
    assert outcomes.count("ok") == 1
    assert outcomes.count("NO_COPIES_AVAILABLE") == 7
    assert loan_count(db_path) == 1


def test_reset_restores_seed_state(db_path):
    from app import db

    client = TestClient(create_app(db_path, SEED_CSV))
    borrow(client, "B1", "finch")
    db.reset_db(db_path, SEED_CSV)
    assert loan_count(db_path) == 0
    conn = sqlite3.connect(db_path)
    assert conn.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 3
    assert conn.execute("SELECT COUNT(*) FROM copies").fetchone()[0] == 6
    conn.close()
    assert borrow(client, "B1", "finch").json()["id"] == 1  # ids restart deterministically


# ---------- added after independent audit of v1 ----------
def test_out_of_range_loan_ids_are_422_not_500(client):
    for bad in ("99999999999999999999", "-1", "0"):
        assert client.get(f"/loans/{bad}").status_code == 422, bad
        assert client.post(f"/loans/{bad}/return").status_code == 422, bad


def test_importing_app_package_does_not_create_a_database(tmp_path):
    import os
    import subprocess
    import sys
    from pathlib import Path

    db = tmp_path / "should_not_exist.db"
    root = Path(__file__).resolve().parent.parent
    subprocess.run([sys.executable, "-c", "import app.main"], cwd=root, check=True, env=dict(os.environ, LIBRARY_DB=str(db)))
    assert not db.exists()

import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.config import SEED_CSV
from app.main import create_app


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "test.db"


@pytest.fixture
def client(db_path):
    app = create_app(db_path, SEED_CSV)
    return TestClient(app, raise_server_exceptions=False)


def borrow(client, book_id="B1", alias="finch", day=1):
    return client.post("/loans", json={"book_id": book_id, "borrower_alias": alias, "checkout_day": day})


def loan_count(db_path):
    conn = sqlite3.connect(db_path)
    try:
        return conn.execute("SELECT COUNT(*) FROM loans").fetchone()[0]
    finally:
        conn.close()

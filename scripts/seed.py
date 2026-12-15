"""Seed or reset the database.

  python scripts/seed.py          -> create tables and seed if empty
  python scripts/seed.py --reset  -> wipe ALL data and re-seed from data/books.csv
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import config, db  # noqa: E402

if __name__ == "__main__":
    if "--reset" in sys.argv:
        db.reset_db(config.DB_PATH, config.SEED_CSV)
        print(f"Reset and seeded {config.DB_PATH}")
    else:
        db.init_db(config.DB_PATH, config.SEED_CSV)
        print(f"Initialised {config.DB_PATH}")
    conn = db.connect(config.DB_PATH)
    print("books :", conn.execute("SELECT COUNT(*) FROM books").fetchone()[0])
    print("copies:", conn.execute("SELECT COUNT(*) FROM copies").fetchone()[0])
    print("loans :", conn.execute("SELECT COUNT(*) FROM loans").fetchone()[0])

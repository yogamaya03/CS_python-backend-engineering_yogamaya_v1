"""Configuration. Override the database location with the LIBRARY_DB environment variable."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.environ.get("LIBRARY_DB", BASE_DIR / "data" / "library.db"))
SEED_CSV = BASE_DIR / "data" / "books.csv"  # untouched seed copy of the starter kit books.csv
LOAN_PERIOD_DAYS = 7

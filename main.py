"""Entry point:  python -m uvicorn main:app

The app (and the default database file) is created here, not on `import app.main`,
so importing the package (e.g. from tests) has no side effects.
"""
from app.main import create_app

app = create_app()

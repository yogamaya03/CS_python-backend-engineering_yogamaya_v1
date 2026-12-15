"""FastAPI application: routes and error handling."""
import logging
from pathlib import Path

from fastapi import Depends, FastAPI, Path as PathParam, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import config, db, service
from app.errors import AppError
from app.schemas import LoanCreate

MAX_ID = 2**63 - 1  # largest integer SQLite can store; larger ids are rejected with 422 instead of crashing
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("library")


def _error(status: int, code: str, message: str, details=None) -> JSONResponse:
    body = {"error": {"code": code, "message": message}}
    if details:
        body["error"]["details"] = details
    return JSONResponse(status_code=status, content=body)


def create_app(db_path: Path | str | None = None, seed_csv: Path | str | None = None) -> FastAPI:
    db_path = db_path or config.DB_PATH
    seed_csv = seed_csv or config.SEED_CSV
    db.init_db(db_path, seed_csv)

    app = FastAPI(title="Library Lending API", version="1.0.0",
                  description="Borrow, return and overdue reporting. Availability and overdue are always derived, never stored.")

    def get_conn():
        conn = db.connect(db_path)
        try:
            yield conn
        finally:
            conn.close()

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        log.info("controlled_error code=%s status=%s", exc.code, exc.status_code)
        return _error(exc.status_code, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        details = [{"field": ".".join(str(p) for p in e["loc"] if p != "body"), "problem": e["msg"]} for e in exc.errors()]
        log.info("controlled_error code=VALIDATION_ERROR status=422")
        return _error(422, "VALIDATION_ERROR", "The request is invalid. Nothing was changed.", details)

    @app.exception_handler(StarletteHTTPException)
    async def http_handler(request: Request, exc: StarletteHTTPException):
        code = {404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}.get(exc.status_code, "HTTP_ERROR")
        return _error(exc.status_code, code, str(exc.detail))

    @app.exception_handler(Exception)
    async def unexpected_handler(request: Request, exc: Exception):
        log.error("unexpected_error type=%s", type(exc).__name__)  # no stack trace or request data to client
        return _error(500, "INTERNAL_ERROR", "Something went wrong on the server. Nothing was exposed.")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/books")
    def list_books(q: str | None = Query(default=None, max_length=100), conn=Depends(get_conn)):
        return service.list_books(conn, q)

    @app.get("/books/{book_id}")
    def get_book(book_id: str, conn=Depends(get_conn)):
        return service.get_book(conn, book_id)

    @app.post("/loans", status_code=201)
    def borrow(payload: LoanCreate, conn=Depends(get_conn)):
        return service.borrow(conn, payload.book_id, payload.borrower_alias, payload.checkout_day)

    # Must be declared before /loans/{loan_id} so "overdue" is not parsed as an id.
    @app.get("/loans/overdue")
    def overdue(current_day: int = Query(ge=1, le=1_000_000), conn=Depends(get_conn)):
        return service.overdue_report(conn, current_day)

    @app.get("/loans/{loan_id}")
    def get_loan(loan_id: int = PathParam(ge=1, le=MAX_ID), conn=Depends(get_conn)):
        return service.get_loan(conn, loan_id)

    @app.post("/loans/{loan_id}/return")
    def return_loan(loan_id: int = PathParam(ge=1, le=MAX_ID), conn=Depends(get_conn)):
        return service.return_loan(conn, loan_id)

    return app


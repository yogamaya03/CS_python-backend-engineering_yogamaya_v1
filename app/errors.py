"""Controlled application errors. The client only ever sees a code and a readable message."""


class AppError(Exception):
    def __init__(self, status_code: int, code: str, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


def book_not_found(book_id: str) -> AppError:
    return AppError(404, "BOOK_NOT_FOUND", f"No book with id '{book_id}' exists.")


def loan_not_found(loan_id: int) -> AppError:
    return AppError(404, "LOAN_NOT_FOUND", f"No loan with id {loan_id} exists.")


def no_copies(book_id: str) -> AppError:
    return AppError(409, "NO_COPIES_AVAILABLE", f"All copies of book '{book_id}' are currently on loan.")


def already_returned(loan_id: int) -> AppError:
    return AppError(409, "ALREADY_RETURNED", f"Loan {loan_id} has already been returned.")


def duplicate_loan(book_id: str) -> AppError:
    return AppError(409, "DUPLICATE_ACTIVE_LOAN", f"This borrower already has an active loan for book '{book_id}'.")

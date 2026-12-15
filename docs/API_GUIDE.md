# API guide

Base URL (local): `http://127.0.0.1:8000`. All bodies are JSON. Days are positive integers. Responses below are copied from real captured runs (`evidence/examples.md`, ids in brackets).

See `docs/route-plan.md` for the full table of routes and error cases.

## Success examples
### Search books (E03)
```http
GET /books?q=dEsIgN

HTTP 200
[
  {
    "id": "B2",
    "title": "Design Notes",
    "total_copies": 1,
    "active_loans": 0,
    "available_copies": 1
  }
]
```
### Borrow (E06)
```http
POST /loans
{"book_id": "B2", "borrower_alias": "finch", "checkout_day": 3}

HTTP 201
{
  "id": 1,
  "book_id": "B2",
  "borrower_alias": "finch",
  "checkout_day": 3,
  "due_day": 10,
  "returned": false
}
```
### Overdue report as of day 11 (E17)
```http
GET /loans/overdue?current_day=11

HTTP 200
{
  "current_day": 11,
  "count": 2,
  "overdue_loans": [
    {
      "id": 2,
      "book_id": "B3",
      "borrower_alias": "wren",
      "checkout_day": 1,
      "due_day": 8,
      "returned": false,
      "days_overdue": 3
    },
    {
      "id": 1,
      "book_id": "B2",
      "borrower_alias": "finch",
      "checkout_day": 3,
      "due_day": 10,
      "returned": false,
      "days_overdue": 1
    }
  ]
}
```
### Return (E19)
```http
POST /loans/1/return

HTTP 200
{
  "id": 1,
  "book_id": "B2",
  "borrower_alias": "finch",
  "checkout_day": 3,
  "due_day": 10,
  "returned": true
}
```

## Error examples (all share the same error shape)
### Unknown book -> 404 (E05)
```http
GET /books/B99

HTTP 404
{
  "error": {
    "code": "BOOK_NOT_FOUND",
    "message": "No book with id 'B99' exists."
  }
}
```
### No copies available -> 409 (E08)
```http
POST /loans
{"book_id": "B2", "borrower_alias": "heron", "checkout_day": 4}

HTTP 409
{
  "error": {
    "code": "NO_COPIES_AVAILABLE",
    "message": "All copies of book 'B2' are currently on loan."
  }
}
```
### Alias already holds this title -> 409 (E14)
```http
POST /loans
{"book_id": "B3", "borrower_alias": "wren", "checkout_day": 2}

HTTP 409
{
  "error": {
    "code": "DUPLICATE_ACTIVE_LOAN",
    "message": "This borrower already has an active loan for book 'B3'."
  }
}
```
### Missing alias -> 422 (E10)
```http
POST /loans
{"book_id": "B1", "checkout_day": 3}

HTTP 422
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The request is invalid. Nothing was changed.",
    "details": [
      {
        "field": "borrower_alias",
        "problem": "Field required"
      }
    ]
  }
}
```
### Overdue without current_day -> 422 (E18)
```http
GET /loans/overdue

HTTP 422
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The request is invalid. Nothing was changed.",
    "details": [
      {
        "field": "query.current_day",
        "problem": "Field required"
      }
    ]
  }
}
```
### Second return -> 409 (E20)
```http
POST /loans/1/return

HTTP 409
{
  "error": {
    "code": "ALREADY_RETURNED",
    "message": "Loan 1 has already been returned."
  }
}
```
### Unknown loan -> 404 (E22)
```http
POST /loans/999/return

HTTP 404
{
  "error": {
    "code": "LOAN_NOT_FOUND",
    "message": "No loan with id 999 exists."
  }
}
```

A 500 response has the shape `{"error": {"code": "INTERNAL_ERROR", "message": "Something went wrong on the server. Nothing was exposed."}}` (covered by an automated test; not reproducible on demand against the live server).

"""Request validation (runs before anything touches the database)."""
from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictStr


class LoanCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    book_id: StrictStr = Field(min_length=1, max_length=20)
    borrower_alias: StrictStr = Field(pattern=r"^[A-Za-z0-9_-]{1,32}$")
    checkout_day: StrictInt = Field(ge=1, le=1_000_000)

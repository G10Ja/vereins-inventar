from datetime import datetime, date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ItemBase(BaseModel):
    inventory_number: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=150)
    category: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=150)
    description: str | None = None

    @field_validator("inventory_number", "name")
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Feld darf nicht leer sein.")
        return cleaned


class ItemCreate(ItemBase):
    pass


class ItemUpdate(ItemBase):
    pass


class LoanCreate(BaseModel):
    borrower_name: str = Field(..., min_length=1, max_length=150)
    due_date: date

    @field_validator("borrower_name")
    @classmethod
    def borrower_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Ausleihername darf nicht leer sein.")
        return cleaned


class LoanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    borrower_name: str
    borrowed_at: datetime
    due_date: date
    returned_at: datetime | None
    is_overdue: bool


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    inventory_number: str
    name: str
    category: str | None
    location: str | None
    description: str | None
    created_at: datetime
    status: Literal["verfügbar", "ausgeliehen"]
    current_loan: LoanRead | None = None


class ItemDetailRead(ItemRead):
    loans: list[LoanRead] = []


class OverdueLoanRead(BaseModel):
    loan_id: int
    item_id: int
    inventory_number: str
    item_name: str
    borrower_name: str
    borrowed_at: datetime
    due_date: date
    days_overdue: int
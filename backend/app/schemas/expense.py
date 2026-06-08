from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime
from enum import Enum

class ExpenseTypeEnum(str, Enum):
    income = "income"
    expense = "expense"

class ExpenseBase(BaseModel):
    title: str
    amount: float
    type: ExpenseTypeEnum
    date: date
    category_id: Optional[int] = None
    note: Optional[str] = None

class ExpenseCreate(ExpenseBase):
    pass

class ExpenseUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[float] = None
    type: Optional[ExpenseTypeEnum] = None
    date: Optional[date] = None
    category_id: Optional[int] = None
    note: Optional[str] = None

class ExpenseOut(ExpenseBase):
    id: int
    user_id: int
    created_at: Optional[datetime] = None
    category_name: Optional[str] = None
    category_color: Optional[str] = None
    category_icon: Optional[str] = None

    class Config:
        from_attributes = True

class PaginatedExpenses(BaseModel):
    items: List[ExpenseOut]
    total: int
    page: int
    limit: int
    pages: int

class ExpenseSummary(BaseModel):
    income: float
    expense: float
    balance: float

class CategorySpending(BaseModel):
    name: str
    color: Optional[str] = None
    icon: Optional[str] = None
    total: float
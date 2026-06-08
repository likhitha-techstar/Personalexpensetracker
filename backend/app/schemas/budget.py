# app/schemas/budget.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class BudgetCreate(BaseModel):
    category_id: int
    amount: float
    month: int
    year: int


class BudgetUpdate(BaseModel):
    amount: Optional[float] = None


class BudgetOut(BaseModel):
    id: int
    user_id: int
    category_id: int
    amount: float
    month: int
    year: int
    created_at: Optional[datetime] = None
    category_name: Optional[str] = None
    category_color: Optional[str] = None
    category_icon: Optional[str] = None
    spent: float = 0.0
    remaining: float = 0.0
    percent_used: float = 0.0

    class Config:
        from_attributes = True

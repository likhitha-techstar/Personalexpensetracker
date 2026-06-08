# app/schemas/category.py
# FIX: removed deprecated `orm_mode = True` — Pydantic v2 uses `from_attributes = True` only.
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CategoryBase(BaseModel):
    name: str
    color: Optional[str] = "#6b7280"
    icon: Optional[str] = "tag"


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    color: Optional[str] = None
    icon: Optional[str] = None


class CategoryOut(CategoryBase):
    id: int
    user_id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# app/models/expense.py
from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime, ForeignKey, Enum, func, Text
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class ExpenseType(str, enum.Enum):
    income  = "income"
    expense = "expense"


class Expense(Base):
    __tablename__ = "expenses"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("users.id",      ondelete="CASCADE"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    title       = Column(String(200), nullable=False)
    amount      = Column(Numeric(12, 2), nullable=False)
    type        = Column(Enum(ExpenseType), nullable=False)
    date        = Column(Date, nullable=False)
    note        = Column(Text, nullable=True)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user     = relationship("User",     back_populates="expenses")
    category = relationship("Category", back_populates="expenses")
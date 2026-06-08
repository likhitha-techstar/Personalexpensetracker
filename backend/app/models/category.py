# app/models/category.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name       = Column(String(100), nullable=False)
    color      = Column(String(20), default="#6b7280")
    icon       = Column(String(50), default="tag")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user     = relationship("User",    back_populates="categories")
    expenses = relationship("Expense", back_populates="category")
    budgets  = relationship("Budget",  back_populates="category")
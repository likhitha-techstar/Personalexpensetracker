# app/crud/expense.py
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.models.expense  import Expense, ExpenseType
from app.models.category import Category
from app.schemas.expense import ExpenseCreate, ExpenseUpdate, ExpenseOut, ExpenseSummary, CategorySpending
from datetime import date
from typing import Optional


def _enrich(exp: Expense) -> dict:
    """Add category fields to expense dict for ExpenseOut."""
    d = {c.name: getattr(exp, c.name) for c in exp.__table__.columns}
    d["category_name"]  = exp.category.name  if exp.category else None
    d["category_color"] = exp.category.color if exp.category else None
    d["category_icon"]  = exp.category.icon  if exp.category else None
    d["amount"]         = float(d["amount"])
    return d


def get_expenses(
    db: Session, user_id: int,
    type: Optional[str] = None,
    category_id: Optional[int] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    page: int = 1,
    limit: int = 20,
):
    q = db.query(Expense).filter(Expense.user_id == user_id)
    if type:        q = q.filter(Expense.type == type)
    if category_id: q = q.filter(Expense.category_id == category_id)
    if from_date:   q = q.filter(Expense.date >= from_date)
    if to_date:     q = q.filter(Expense.date <= to_date)

    total = q.count()
    items = q.order_by(Expense.date.desc(), Expense.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return [_enrich(e) for e in items], total


def get_summary(db: Session, user_id: int, month: int, year: int) -> ExpenseSummary:
    rows = (
        db.query(Expense.type, func.sum(Expense.amount).label("total"))
        .filter(
            Expense.user_id == user_id,
            extract("month", Expense.date) == month,
            extract("year",  Expense.date) == year,
        )
        .group_by(Expense.type)
        .all()
    )
    data = {r.type: float(r.total) for r in rows}
    income  = data.get(ExpenseType.income,  0.0)
    expense = data.get(ExpenseType.expense, 0.0)
    return ExpenseSummary(income=income, expense=expense, balance=income - expense)


def get_by_category(db: Session, user_id: int, month: int, year: int) -> list[CategorySpending]:
    rows = (
        db.query(
            Category.name,
            Category.color,
            Category.icon,
            func.sum(Expense.amount).label("total"),
        )
        .join(Expense, Expense.category_id == Category.id)
        .filter(
            Expense.user_id == user_id,
            Expense.type    == ExpenseType.expense,
            extract("month", Expense.date) == month,
            extract("year",  Expense.date) == year,
        )
        .group_by(Category.id, Category.name, Category.color, Category.icon)
        .order_by(func.sum(Expense.amount).desc())
        .all()
    )
    return [CategorySpending(name=r.name, color=r.color, icon=r.icon, total=float(r.total)) for r in rows]


def create_expense(db: Session, data: ExpenseCreate, user_id: int) -> dict:
    exp = Expense(**data.model_dump(), user_id=user_id)
    db.add(exp)
    db.commit()
    db.refresh(exp)
    # reload with relationship
    exp = db.query(Expense).filter(Expense.id == exp.id).first()
    return _enrich(exp)


def update_expense(db: Session, expense_id: int, user_id: int, data: ExpenseUpdate) -> dict | None:
    exp = db.query(Expense).filter(Expense.id == expense_id, Expense.user_id == user_id).first()
    if not exp:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(exp, field, value)
    db.commit()
    db.refresh(exp)
    exp = db.query(Expense).filter(Expense.id == exp.id).first()
    return _enrich(exp)


def delete_expense(db: Session, expense_id: int, user_id: int) -> bool:
    exp = db.query(Expense).filter(Expense.id == expense_id, Expense.user_id == user_id).first()
    if not exp:
        return False
    db.delete(exp)
    db.commit()
    return True
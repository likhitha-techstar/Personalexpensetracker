# app/crud/report.py
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.models.expense  import Expense, ExpenseType
from app.models.category import Category
from app.schemas.expense import ExpenseSummary, CategorySpending


def get_monthly_summary(db: Session, user_id: int, month: int, year: int) -> ExpenseSummary:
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
    data    = {r.type: float(r.total) for r in rows}
    income  = data.get(ExpenseType.income,  0.0)
    expense = data.get(ExpenseType.expense, 0.0)
    return ExpenseSummary(income=income, expense=expense, balance=income - expense)


def get_spending_by_category(
    db: Session, user_id: int, month: int, year: int
) -> list[CategorySpending]:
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
    return [
        CategorySpending(name=r.name, color=r.color, icon=r.icon, total=float(r.total))
        for r in rows
    ]
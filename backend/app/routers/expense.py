# app/routers/expense.py
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date
import math

from app.database    import get_db
from app.auth        import get_current_user
from app.models.user import User
from app.models.expense import ExpenseType
from app.schemas.expense import (
    ExpenseCreate, ExpenseUpdate, ExpenseOut,
    PaginatedExpenses, ExpenseSummary, CategorySpending,
)
from app.crud import expense as crud_expense
from app.crud import report  as crud_report

router = APIRouter(prefix="/api/expenses", tags=["Expenses"])


# ── List with filters + pagination ────────────────────────────
@router.get("/", response_model=PaginatedExpenses)
def list_expenses(
    type:        Optional[ExpenseType] = None,
    category_id: Optional[int]         = None,
    from_date:   Optional[date]        = Query(None, alias="from_date"),
    to_date:     Optional[date]        = Query(None, alias="to_date"),
    page:        int = Query(1, ge=1),
    limit:       int = Query(20, ge=1, le=100),
    db:          Session = Depends(get_db),
    current_user: User   = Depends(get_current_user),
):
    items, total = crud_expense.get_expenses(
        db, current_user.id,
        type=type, category_id=category_id,
        from_date=from_date, to_date=to_date,
        page=page, limit=limit,
    )
    return PaginatedExpenses(
        items=items,
        total=total,
        page=page,
        limit=limit,
        pages=math.ceil(total / limit) if total else 1,
    )


# ── Monthly summary (dashboard cards) ────────────────────────
@router.get("/summary", response_model=ExpenseSummary)
def monthly_summary(
    month: int = Query(..., ge=1, le=12),
    year:  int = Query(...),
    db:    Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Total income, expense, and net balance for a given month/year."""
    return crud_report.get_monthly_summary(db, current_user.id, month, year)


# ── Spending by category (chart data) ────────────────────────
@router.get("/by-category", response_model=list[CategorySpending])
def by_category(
    month: int = Query(..., ge=1, le=12),
    year:  int = Query(...),
    db:    Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Expense totals grouped by category — used for pie/bar charts."""
    return crud_report.get_spending_by_category(db, current_user.id, month, year)


# ── Create ────────────────────────────────────────────────────
@router.post("/", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
def create_expense(
    payload: ExpenseCreate,
    db:      Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return crud_expense.create_expense(db, payload, current_user.id)


# ── Get single ───────────────────────────────────────────────
@router.get("/{expense_id}", response_model=ExpenseOut)
def get_expense(
    expense_id: int,
    db:         Session = Depends(get_db),
    current_user: User  = Depends(get_current_user),
):
    items, _ = crud_expense.get_expenses(db, current_user.id)
    # fetch directly
    from app.models.expense import Expense
    exp = db.query(Expense).filter(
        Expense.id == expense_id, Expense.user_id == current_user.id
    ).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Expense not found")
    from app.crud.expense import _enrich
    return _enrich(exp)


# ── Update ────────────────────────────────────────────────────
@router.put("/{expense_id}", response_model=ExpenseOut)
def update_expense(
    expense_id: int,
    payload:    ExpenseUpdate,
    db:         Session = Depends(get_db),
    current_user: User  = Depends(get_current_user),
):
    result = crud_expense.update_expense(db, expense_id, current_user.id, payload)
    if not result:
        raise HTTPException(status_code=404, detail="Expense not found")
    return result


# ── Delete ────────────────────────────────────────────────────
@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    db:         Session = Depends(get_db),
    current_user: User  = Depends(get_current_user),
):
    deleted = crud_expense.delete_expense(db, expense_id, current_user.id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Expense not found")
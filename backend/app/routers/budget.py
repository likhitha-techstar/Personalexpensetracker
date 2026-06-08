# app/routers/budget.py
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List

from app.database    import get_db
from app.auth        import get_current_user
from app.models.user    import User
from app.models.budget  import Budget
from app.models.expense import Expense, ExpenseType
from app.schemas.budget import BudgetCreate, BudgetUpdate, BudgetOut

router = APIRouter(prefix="/api/budgets", tags=["Budgets"])


# ── Helper: enrich a Budget ORM row with computed fields ──────
def _enrich(budget: Budget, db: Session, user_id: int) -> dict:
    # Calculate actual spending for this category/month/year
    spent = db.query(func.sum(Expense.amount)).filter(
        Expense.user_id     == user_id,
        Expense.category_id == budget.category_id,
        Expense.type        == ExpenseType.expense,
        extract("month", Expense.date) == budget.month,
        extract("year",  Expense.date) == budget.year,
    ).scalar() or 0.0

    spent     = float(spent)
    amount    = float(budget.amount)
    remaining = amount - spent
    pct       = round((spent / amount) * 100, 1) if amount else 0.0

    return {
        "id":             budget.id,
        "user_id":        budget.user_id,
        "category_id":    budget.category_id,
        "amount":         amount,
        "month":          budget.month,
        "year":           budget.year,
        "created_at":     budget.created_at,
        "category_name":  budget.category.name  if budget.category else None,
        "category_color": budget.category.color if budget.category else None,
        "category_icon":  budget.category.icon  if budget.category else None,
        "spent":          spent,
        "remaining":      remaining,
        "percent_used":   pct,
    }


# ── Routes ────────────────────────────────────────────────────
@router.get("/", response_model=List[BudgetOut])
def list_budgets(
    month: int = Query(..., ge=1, le=12, description="Month 1-12"),
    year:  int = Query(..., description="4-digit year"),
    db:    Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all budgets for a given month and year, with actual spending."""
    budgets = (
        db.query(Budget)
        .filter(Budget.user_id == current_user.id, Budget.month == month, Budget.year == year)
        .all()
    )
    return [_enrich(b, db, current_user.id) for b in budgets]


@router.post("/", response_model=BudgetOut, status_code=status.HTTP_201_CREATED)
def create_budget(
    payload: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a budget for a category/month/year. Fails if one already exists."""
    existing = db.query(Budget).filter(
        Budget.user_id     == current_user.id,
        Budget.category_id == payload.category_id,
        Budget.month       == payload.month,
        Budget.year        == payload.year,
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="A budget already exists for this category and month. Use PUT to update it.",
        )

    budget = Budget(**payload.model_dump(), user_id=current_user.id)
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return _enrich(budget, db, current_user.id)


@router.put("/{budget_id}", response_model=BudgetOut)
def update_budget(
    budget_id: int,
    payload:   BudgetUpdate,
    db:        Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a budget amount."""
    budget = db.query(Budget).filter(
        Budget.id == budget_id, Budget.user_id == current_user.id
    ).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(budget, field, value)
    db.commit()
    db.refresh(budget)
    return _enrich(budget, db, current_user.id)


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_budget(
    budget_id: int,
    db:        Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a budget."""
    budget = db.query(Budget).filter(
        Budget.id == budget_id, Budget.user_id == current_user.id
    ).first()
    if not budget:
        raise HTTPException(status_code=404, detail="Budget not found")
    db.delete(budget)
    db.commit()
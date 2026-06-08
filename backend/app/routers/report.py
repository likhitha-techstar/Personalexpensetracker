# app/routers/report.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.auth     import get_current_user
from app.models.user import User
from app.schemas.expense import ExpenseSummary, CategorySpending
from app.crud import report as crud_report

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/summary", response_model=ExpenseSummary)
def monthly_summary(
    month: int = Query(..., ge=1, le=12),
    year:  int = Query(...),
    db:    Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return crud_report.get_monthly_summary(db, current_user.id, month, year)


@router.get("/by-category", response_model=List[CategorySpending])
def by_category(
    month: int = Query(..., ge=1, le=12),
    year:  int = Query(...),
    db:    Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return crud_report.get_spending_by_category(db, current_user.id, month, year)
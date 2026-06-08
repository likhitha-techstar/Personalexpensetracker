# app/routers/categories.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database         import get_db
from app.auth             import get_current_user
from app.models.user      import User
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryOut
from app.crud             import category as crud

router = APIRouter(prefix="/api/categories", tags=["Categories"])


@router.get("/", response_model=List[CategoryOut])
def list_categories(
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    return crud.get_categories(db, current_user.id)


@router.post("/", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(
    payload:      CategoryCreate,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    return crud.create_category(db, payload, current_user.id)


@router.get("/{category_id}", response_model=CategoryOut)
def get_category(
    category_id:  int,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    cat = crud.get_category(db, category_id, current_user.id)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    return cat


@router.put("/{category_id}", response_model=CategoryOut)
def update_category(
    category_id:  int,
    payload:      CategoryUpdate,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    cat = crud.update_category(db, category_id, current_user.id, payload)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    return cat


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id:  int,
    db:           Session = Depends(get_db),
    current_user: User    = Depends(get_current_user),
):
    if not crud.delete_category(db, category_id, current_user.id):
        raise HTTPException(status_code=404, detail="Category not found")
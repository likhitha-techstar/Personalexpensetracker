# app/crud/category.py  ← THIS FILE WAS MISSING — caused 500 Internal Server Error
from sqlalchemy.orm import Session
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


def get_categories(db: Session, user_id: int):
    return db.query(Category).filter(Category.user_id == user_id).order_by(Category.name).all()


def get_category(db: Session, category_id: int, user_id: int):
    return db.query(Category).filter(Category.id == category_id, Category.user_id == user_id).first()


def create_category(db: Session, data: CategoryCreate, user_id: int):
    cat = Category(**data.model_dump(), user_id=user_id)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


def update_category(db: Session, category_id: int, user_id: int, data: CategoryUpdate):
    cat = get_category(db, category_id, user_id)
    if not cat:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(cat, field, value)
    db.commit()
    db.refresh(cat)
    return cat


def delete_category(db: Session, category_id: int, user_id: int) -> bool:
    cat = get_category(db, category_id, user_id)
    if not cat:
        return False
    db.delete(cat)
    db.commit()
    return True

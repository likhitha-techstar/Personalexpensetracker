# app/crud/user.py
from sqlalchemy.orm import Session
from app.models.user     import User
from app.models.category import Category
from app.schemas.user    import UserCreate
from app.auth            import hash_password

DEFAULT_CATEGORIES = [
    {"name": "Food & Dining",  "color": "#f59e0b", "icon": "utensils"},
    {"name": "Transport",      "color": "#3b82f6", "icon": "car"},
    {"name": "Shopping",       "color": "#ec4899", "icon": "shopping-bag"},
    {"name": "Entertainment",  "color": "#8b5cf6", "icon": "film"},
    {"name": "Health",         "color": "#10b981", "icon": "heart"},
    {"name": "Utilities",      "color": "#6b7280", "icon": "zap"},
    {"name": "Salary",         "color": "#22c55e", "icon": "briefcase"},
    {"name": "Other",          "color": "#64748b", "icon": "tag"},
]


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, data: UserCreate) -> User:
    user = User(
        name=data.name,
        email=data.email,
        password=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Seed default categories for the new user
    for cat in DEFAULT_CATEGORIES:
        db.add(Category(user_id=user.id, **cat))
    db.commit()

    return user
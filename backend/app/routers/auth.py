# app/routers/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr

from app.database      import get_db
from app.auth          import verify_password, hash_password, create_access_token, get_current_user
from app.crud.user     import get_user_by_email, create_user
from app.schemas.user  import UserCreate, UserLogin, Token, UserOut
from app.models.user   import User

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if get_user_by_email(db, payload.email):
        raise HTTPException(status_code=400, detail="Email already registered")
    user  = create_user(db, payload)
    token = create_access_token({"sub": str(user.id)})
    return Token(access_token=token, user=UserOut.model_validate(user))


@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = get_user_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token({"sub": str(user.id)})
    return Token(access_token=token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user


# ── Update profile name/email ─────────────────────────────────
class UpdateProfile(BaseModel):
    name:  str
    email: EmailStr

@router.put("/update-profile", response_model=UserOut)
def update_profile(
    payload: UpdateProfile,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # check email not taken by someone else
    existing = get_user_by_email(db, payload.email)
    if existing and existing.id != current_user.id:
        raise HTTPException(status_code=400, detail="Email already in use by another account")
    current_user.name  = payload.name
    current_user.email = payload.email
    db.commit()
    db.refresh(current_user)
    return current_user


# ── Change password ───────────────────────────────────────────
class ChangePassword(BaseModel):
    current_password: str
    new_password:     str

@router.put("/change-password")
def change_password(
    payload: ChangePassword,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(payload.current_password, current_user.password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    if len(payload.new_password) < 6:
        raise HTTPException(status_code=400, detail="New password must be at least 6 characters")
    current_user.password = hash_password(payload.new_password)
    db.commit()
    return {"message": "Password changed successfully"}
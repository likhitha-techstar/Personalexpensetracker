# app/schemas/user.py
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    name:     str
    email:    EmailStr
    password: str


class UserLogin(BaseModel):
    email:    EmailStr
    password: str


class UserOut(BaseModel):
    id:         int
    name:       str
    email:      str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TokenData(BaseModel):
    user_id: int


class Token(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    user:         UserOut
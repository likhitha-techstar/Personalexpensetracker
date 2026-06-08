# app/auth.py
# Place this file at:  backend/app/auth.py
#
# Exports used across the project:
#   hash_password       — used in crud/user.py
#   verify_password     — used in routes/auth.py
#   create_access_token — used in routes/auth.py
#   decode_token        — internal helper
#   get_current_user    — FastAPI dependency used in all protected routes
#   get_optional_user   — FastAPI dependency for routes that work both
#                         authenticated and anonymous

from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import ExpiredSignatureError, JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.user import User
from app.schemas.user import TokenData

# ── Crypto setup ───────────────────────────────────────────────────────────────
pwd_context   = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# Optional variant: does NOT raise 401 when the header is absent
oauth2_optional = OAuth2PasswordBearer(tokenUrl="/api/auth/login", auto_error=False)


# ── Password helpers ───────────────────────────────────────────────────────────

def hash_password(password: str) -> str:
    """Return a bcrypt hash of the plain-text password."""
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    """Return True if *plain* matches the bcrypt *hashed* value."""
    return pwd_context.verify(plain, hashed)


# ── JWT helpers ────────────────────────────────────────────────────────────────

def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Encode *data* into a signed JWT.

    Args:
        data:          Payload dict — must include a ``"sub"`` key (user id as str).
        expires_delta: Custom TTL.  Defaults to ACCESS_TOKEN_EXPIRE_MINUTES from
                       settings (~7 days in the current config).

    Returns:
        Signed JWT string.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode["exp"] = expire
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> TokenData:
    """
    Decode and validate a JWT.

    Raises:
        HTTPException 401 — if the token is missing the ``sub`` claim,
                             has been tampered with, or has expired.
    """
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exc
        return TokenData(user_id=int(user_id))

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired — please log in again",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except (JWTError, ValueError):
        raise credentials_exc


# ── FastAPI dependencies ───────────────────────────────────────────────────────

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    FastAPI dependency — resolves the Bearer token to a User ORM object.

    Use on any route that *requires* authentication:

        @router.get("/me")
        def me(user: User = Depends(get_current_user)):
            ...

    Raises:
        HTTPException 401 — if token is invalid or the user no longer exists.
    """
    token_data = decode_token(token)
    user = db.query(User).filter(User.id == token_data.user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_optional_user(
    token: Optional[str] = Depends(oauth2_optional),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """
    FastAPI dependency — like get_current_user but returns *None* instead of
    raising 401 when no token is provided.

    Use on routes that work for both authenticated and anonymous visitors:

        @router.get("/public-stats")
        def stats(user: Optional[User] = Depends(get_optional_user)):
            if user:
                # personalised response
            else:
                # generic response
    """
    if token is None:
        return None
    try:
        token_data = decode_token(token)
        return db.query(User).filter(User.id == token_data.user_id).first()
    except HTTPException:
        return None
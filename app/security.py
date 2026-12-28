"""Passwords, tokens and who is calling. (Milestone 4)

Docs: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
"""

import logging
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from sqlmodel import Session, select

from app.config import get_settings
from app.database import SessionDep, engine, init_db
from app.models import User

log = logging.getLogger(__name__)

# READY
password_hash = PasswordHash.recommended()  # Argon2
DUMMY_HASH = password_hash.hash("dummy-password-for-timing")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)


def authenticate(session: Session, username: str, password: str) -> User | None:
    """The user, or None. A wrong name and a wrong password must take the same time."""
    clean_name = username.strip().lower()
    user = session.exec(select(User).where(User.username == clean_name)).first()
    if user is None:
        verify_password(password, DUMMY_HASH)
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def create_access_token(username: str, minutes: int | None = None) -> str:
    """A signed JWT with "sub" (the username) and "exp" (when it expires)."""
    settings = get_settings()
    ttl = settings.token_minutes if minutes is None else minutes
    expire = datetime.now(UTC) + timedelta(minutes=ttl)
    payload = {"sub": username, "exp": expire}
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], session: SessionDep) -> User:
    """A dependency: the logged-in user, or 401."""
    settings = get_settings()
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except InvalidTokenError:
        raise credentials_error
    username = payload.get("sub")
    if not username:
        raise credentials_error
    user = session.exec(select(User).where(User.username == username)).first()
    if user is None:
        raise credentials_error
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_staff(user: CurrentUser) -> User:
    if user.role != "staff":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Staff only")
    return user


StaffUser = Annotated[User, Depends(require_staff)]


def ensure_staff_account(_: Annotated[None, Depends(init_db, scope="lifespan")]) -> None:
    """Runs once at start, after init_db (see main.py): create the staff account from .env."""
    settings = get_settings()
    staff_name = settings.staff_username.strip().lower()
    with Session(engine) as session:
        existing = session.exec(select(User).where(User.username == staff_name)).first()
        if existing is None:
            session.add(
                User(
                    username=staff_name,
                    password_hash=hash_password(settings.staff_password),
                    role="staff",
                )
            )
            session.commit()
            log.info("Created staff account: %s", staff_name)

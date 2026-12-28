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
    # TODO: return password_hash.hash(...)
    raise NotImplementedError("Milestone 4")


def verify_password(password: str, hashed: str) -> bool:
    # TODO: return password_hash.verify(...)
    raise NotImplementedError("Milestone 4")


def authenticate(session: Session, username: str, password: str) -> User | None:
    """The user, or None. A wrong name and a wrong password must take the same time."""
    # TODO:
    # 1. Find the user by username (strip it and make it lower case first)
    # 2. Not found? Still call verify_password(password, DUMMY_HASH), then return None
    # 3. Wrong password? return None
    # 4. Otherwise return the user
    raise NotImplementedError("Milestone 4")


def create_access_token(username: str, minutes: int | None = None) -> str:
    """A signed JWT with "sub" (the username) and "exp" (when it expires)."""
    # TODO:
    # 1. minutes is None? Use the token_minutes setting
    # 2. expire = datetime.now(UTC) + timedelta(minutes=...)
    # 3. return jwt.encode({...}, settings.secret_key, algorithm=settings.algorithm)
    raise NotImplementedError("Milestone 4")


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], session: SessionDep) -> User:
    """A dependency: the logged-in user, or 401."""
    # TODO:
    # 1. Make ONE HTTPException: 401, detail "Could not validate credentials",
    #    headers={"WWW-Authenticate": "Bearer"}
    # 2. jwt.decode(...) with algorithms=[settings.algorithm]. InvalidTokenError? Raise the 401
    # 3. No "sub" in the payload, or no user with that name? Raise the 401
    # 4. return the user
    raise NotImplementedError("Milestone 4")


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_staff(user: CurrentUser) -> User:
    # TODO: role is not "staff"? HTTPException 403, detail "Staff only". Otherwise return the user
    raise NotImplementedError("Milestone 4")


StaffUser = Annotated[User, Depends(require_staff)]


def ensure_staff_account(_: Annotated[None, Depends(init_db, scope="lifespan")]) -> None:
    """Runs once at start, after init_db (see main.py): create the staff account from .env."""
    # TODO Milestone 4: open a Session(engine). No user with the staff_username setting yet?
    #   Add User(username=..., password_hash=hash_password(staff_password), role="staff") and commit.
    #   Log one INFO line. (Until then this does nothing, so the app can start.)
    return None

"""Register, log in, and who am I. (Milestone 4)

Docs: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import select

from app.database import SessionDep
from app.errors import UsernameTaken
from app.models import User
from app.schemas import Token, UserCreate, UserPublic
from app.security import CurrentUser, authenticate, create_access_token, hash_password

router = APIRouter(prefix="/auth", tags=["auth"])


# TODO Milestone 4: POST /auth/register   status_code 201, body UserCreate, returns UserPublic
#   1. Username already saved? raise UsernameTaken()  (your handler in main.py makes it a 409)
#   2. Save User(username=..., password_hash=hash_password(...)): add, commit, refresh
#   3. return the user. The return type UserPublic removes the hash.


# TODO Milestone 4: POST /auth/token   returns Token
#   form: Annotated[OAuth2PasswordRequestForm, Depends()]   (form data, not JSON: OAuth2 says so)
#   authenticate(...) gives None? HTTPException 401, detail "Incorrect username or password",
#   headers={"WWW-Authenticate": "Bearer"}. Otherwise Token(access_token=create_access_token(...))


# TODO Milestone 4: GET /auth/me   returns UserPublic. One parameter: user: CurrentUser

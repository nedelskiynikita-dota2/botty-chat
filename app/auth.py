import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.security import APIKeyCookie
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from starlette.concurrency import run_in_threadpool

from .database import DB
from .models import ChatSession, User
from .schemas import Account, Credentials

router = APIRouter(prefix="/auth", tags=["Пользователи"])
hasher = PasswordHasher()
SECRET = os.getenv("BOTTY_SECRET") or secrets.token_hex(32)
LIFETIME = timedelta(hours=2)
cookie = APIKeyCookie(name="botty_token", auto_error=False)


async def current_user(db: DB, token: Annotated[str | None, Depends(cookie)]) -> User:
    if token:
        try:
            payload = jwt.decode(token, SECRET, algorithms=["HS256"],
                                 options={"require": ["sub", "exp"]})
            user = await db.get(User, int(payload["sub"]))
            if user:
                return user
        except (jwt.InvalidTokenError, ValueError):
            pass
    raise HTTPException(401, "Войдите в аккаунт")


CurrentUser = Annotated[User, Depends(current_user)]


@router.post("/register", status_code=201, summary="Зарегистрироваться")
async def register(data: Credentials, db: DB) -> Account:
    password_hash = await run_in_threadpool(hasher.hash, data.password)
    user = User(username=data.username.lower(), password_hash=password_hash)
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(409, "Этот логин уже занят") from None
    return Account(username=user.username)


@router.get("/me", summary="Получить логин и номер последнего диалога")
async def account(user: CurrentUser, db: DB) -> Account:
    query = select(ChatSession.id).where(ChatSession.user_id == user.id)
    last_id = await db.scalar(query.order_by(ChatSession.id.desc()).limit(1))
    return Account(username=user.username, session_id=last_id)


@router.post("/login", summary="Войти и получить JWT в cookie")
async def login(data: Credentials, request: Request, response: Response, db: DB) -> Account:
    user = await db.scalar(select(User).where(User.username == data.username.lower()))
    invalid = HTTPException(401, "Неверный логин или пароль")
    if not user:
        raise invalid
    try:
        await run_in_threadpool(hasher.verify, user.password_hash, data.password)
    except VerifyMismatchError:
        raise invalid from None

    token = jwt.encode({"sub": str(user.id), "exp": datetime.now(timezone.utc) + LIFETIME},
                       SECRET, algorithm="HS256")
    response.set_cookie(cookie.model.name, token, httponly=True, samesite="strict",
                        secure=request.url.scheme == "https", max_age=int(LIFETIME.total_seconds()))
    return await account(user, db)


@router.post("/logout", status_code=204, summary="Выйти из аккаунта")
async def logout(response: Response) -> None:
    response.delete_cookie(cookie.model.name)

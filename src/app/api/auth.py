from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, status
from fastapi.concurrency import run_in_threadpool
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.dependency.db import DbSession
from app.model.user import User
from app.schema.token import Token
from app.schema.user import UserCreate, UserRead
from app.util.jwt import TokenError, create_access_token, create_refresh_token, decode_token
from app.util.password import hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

# 없는 계정도 해시를 비교해, 응답 시간으로 가입 여부가 드러나지 않게 한다.
_DUMMY_HASH = hash_password("dummy-password")


def _issue_tokens(user_id: int) -> Token:
    return Token(
        access_token=create_access_token(user_id),
        refresh_token=create_refresh_token(user_id),
    )


@router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=UserRead)
async def signup(body: UserCreate, db: DbSession) -> User:
    user = User(
        email=body.email,
        hashed_password=await run_in_threadpool(hash_password, body.password),
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "이미 가입된 이메일입니다") from exc
    await db.refresh(user)
    return user


@router.post("/login")
async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession) -> Token:
    """OAuth2 폼 규격에 따라 `username` 필드에 이메일을 넣는다."""
    user = await db.scalar(select(User).where(User.email == form.username.lower()))
    password_ok = await run_in_threadpool(
        verify_password, form.password, user.hashed_password if user else _DUMMY_HASH
    )
    if user is None or not password_ok or not user.is_active:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "이메일 또는 비밀번호가 올바르지 않습니다",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return _issue_tokens(user.id)


@router.post("/refresh")
async def refresh(refresh_token: Annotated[str, Body(embed=True)], db: DbSession) -> Token:
    try:
        payload = decode_token(refresh_token, expected_type="refresh")
    except TokenError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc)) from exc

    user = await db.get(User, payload.sub)
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "사용할 수 없는 계정입니다")
    return _issue_tokens(user.id)

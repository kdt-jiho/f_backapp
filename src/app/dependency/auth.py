from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.dependency.db import DbSession
from app.model.user import User
from app.util.jwt import TokenError, decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: DbSession) -> User:
    try:
        payload = decode_token(token, expected_type="access")
    except TokenError as exc:
        raise _unauthorized(str(exc)) from exc

    user = await db.get(User, payload.sub)
    if user is None or not user.is_active:
        raise _unauthorized("사용할 수 없는 계정입니다")
    return user


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status.HTTP_401_UNAUTHORIZED, detail, headers={"WWW-Authenticate": "Bearer"}
    )


CurrentUser = Annotated[User, Depends(get_current_user)]

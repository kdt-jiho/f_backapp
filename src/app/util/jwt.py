from datetime import UTC, datetime, timedelta

import jwt
from pydantic import ValidationError

from app.config.settings import settings
from app.schema.token import TokenPayload, TokenType


class TokenError(Exception):
    """토큰 검증 실패의 공통 부모."""


class TokenExpiredError(TokenError):
    """만료된 토큰."""


class TokenSignatureError(TokenError):
    """서명이 맞지 않는 토큰."""


class TokenInvalidError(TokenError):
    """형식·클레임·종류가 잘못된 토큰."""


def _create_token(user_id: int, token_type: TokenType, lifetime: timedelta) -> str:
    now = datetime.now(UTC)
    return jwt.encode(
        {"sub": str(user_id), "type": token_type, "iat": now, "exp": now + lifetime},
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def create_access_token(user_id: int) -> str:
    return _create_token(
        user_id, "access", timedelta(minutes=settings.access_token_expire_minutes)
    )


def create_refresh_token(user_id: int) -> str:
    return _create_token(user_id, "refresh", timedelta(days=settings.refresh_token_expire_days))


def decode_token(token: str, expected_type: TokenType) -> TokenPayload:
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret_key.get_secret_value(),
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "type", "iat", "exp"]},
        )
        payload = TokenPayload.model_validate(claims)
    except jwt.ExpiredSignatureError as exc:
        raise TokenExpiredError("만료된 토큰입니다") from exc
    except jwt.InvalidSignatureError as exc:
        raise TokenSignatureError("토큰 서명이 올바르지 않습니다") from exc
    except (jwt.InvalidTokenError, ValidationError) as exc:
        raise TokenInvalidError("유효하지 않은 토큰입니다") from exc

    if payload.type != expected_type:
        raise TokenInvalidError("토큰 종류가 올바르지 않습니다")
    return payload

from datetime import datetime
from typing import Literal

from pydantic import BaseModel

TokenType = Literal["access", "refresh"]


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"


class TokenPayload(BaseModel):
    sub: int
    type: TokenType
    iat: datetime
    exp: datetime

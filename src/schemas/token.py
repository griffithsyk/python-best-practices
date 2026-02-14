from typing import Optional
from pydantic import BaseModel

class Token(BaseModel):
    """
    Token 响应 Schema，包含访问令牌和令牌类型。
    """
    access_token: str
    token_type: str

class TokenPayload(BaseModel):
    """
    Token 载荷 Schema，包含主题（用户 ID）。
    """
    sub: Optional[int] = None

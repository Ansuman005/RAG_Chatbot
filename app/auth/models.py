from pydantic import BaseModel
from typing import Optional

class User(BaseModel):
    email: str
    name: str
    credentials: str  # JSON string of Google OAuth credentials

class TokenData(BaseModel):
    email: Optional[str] = None

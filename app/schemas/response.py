from typing import Optional, Any
from pydantic import BaseModel


class APIResponse(BaseModel):
    statusCode: int
    error: Optional[str] = None
    message: str
    data: Optional[Any] = None

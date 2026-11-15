from datetime import datetime
from pydantic import BaseModel, Field
from api.db.models import PrintStatus
from typing import Optional

# Схема для создания
class PrintRequestCreate(BaseModel):
    is_color: bool = Field(default=False)
    is_duplex: bool = Field(default=False)
    copies: int = Field(default=1, ge=1) # ge=1 означает "больше или равно 1"
    comment: Optional[str] = Field(None)

# Схема для ответа
class PrintRequestResponse(BaseModel):
    id: int
    user_id: int
    file_name: str
    file_uri: str
    is_color: bool
    is_duplex: bool
    copies: int
    pages_count: int
    price: float
    comment: Optional[str]
    status: PrintStatus
    created_at: datetime
    updated_at: Optional[datetime]
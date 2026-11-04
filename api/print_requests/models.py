from pydantic import BaseModel, Field
from api.db.models import PrintStatus
from typing import Optional

# Схема заявки
class PrintRequestResponse(BaseModel):
    file_name: str = Field(...)
    is_color: bool = Field(...)
    is_duplex: bool = Field(...)
    copies: int = Field(...)
    comment: Optional[str] = Field(None)
    pages_count: int = Field(...)
    price: float = Field(...)
    status: PrintStatus = Field(...)

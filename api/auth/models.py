from typing import Optional

from pydantic import BaseModel, Field, EmailStr

from api.db.models import UserRole


# Схема регистрации пользователя
class UserSchema(BaseModel):
    last_name: str = Field(..., max_length=255)
    first_name: str = Field(..., max_length=255)
    middle_name: str = Field(..., max_length=255)
    email: EmailStr = Field(..., max_length=255)
    phone_number: str = Field(..., max_length=15)
    password: str = Field(..., min_length=8, max_length=255)
    group_id: Optional[int] = Field(None)
    position: Optional[str] = Field(None, max_length=100)
    role: UserRole = Field(...)
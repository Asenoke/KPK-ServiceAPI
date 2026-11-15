import re
from pydantic import BaseModel, Field, EmailStr, field_validator



# Схема регистрации пользователя
class UserSchema(BaseModel):
    last_name: str = Field(..., max_length=255)
    first_name: str = Field(..., max_length=255)
    middle_name: str = Field(..., max_length=255)
    email: EmailStr = Field(..., max_length=255)
    phone_number: str = Field(..., max_length=15)
    password: str = Field(..., min_length=8, max_length=255)

    # Валидация ФИО
    @field_validator("last_name", "first_name", "middle_name")
    @classmethod
    def validate_names(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Поле не может быть пустым или состоять только из пробелов")

        if not re.match(r"^[А-Яа-яЁёA-Za-z\-]+$", value):
            raise ValueError("ФИО должно содержать только буквы и дефисы")
        return value

    # Валидация телефона
    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        value = value.strip()
        clean_phone = re.sub(r"[^\d+]", "", value)

        if not re.match(r"^(\+7|8)\d{10}$", clean_phone):
            raise ValueError("Телефон должен быть в формате +79991234567 или 89991234567")

        if clean_phone.startswith("8"):
            return "+7" + clean_phone[1:]
        return clean_phone

    # Валидация пароля
    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if value.isdigit():
            raise ValueError("Пароль не должен состоять только из цифр")
        if value.isalpha():
            raise ValueError("Пароль должен содержать хотя бы одну цифру")
        return value

# схема для авторизации
class UserLoginSchema(BaseModel):
    email: EmailStr = Field(...)
    password: str = Field(...)
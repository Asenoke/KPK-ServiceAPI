from fastapi import Depends, HTTPException
from starlette import status

from api.db.models import User, UserRole
from api.dependecies.current_user import current_user


# Функция получения пользователя с ролью админ
async def current_admin(current_user: User = Depends(current_user)) -> User:
    if current_user.role != UserRole.STUDENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещен. Требуется роль: Админ",
            headers = {"WWW-Authenticate": "Bearer"}
        )
    return current_user
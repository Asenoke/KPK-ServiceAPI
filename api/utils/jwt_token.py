from datetime import datetime, timezone, timedelta

import jwt
from jwt import InvalidTokenError

from config import settings

# Функция создания access_token
def create_access_token(user_id: int) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    return jwt.encode(
        {
        "sub": str(user_id),
        "exp": expire,
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

# Функция декодирования access_token
def decode_access_token(token: str) -> int:
    payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    user_id = payload.get("sub")
    if user_id is None:
        raise InvalidTokenError("Access Token is invalid")
    return int(user_id)
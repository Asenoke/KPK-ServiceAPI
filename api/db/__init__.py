
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from api.db.db import get_session

# Зависимость для получения сессии
SessionDep = Annotated[AsyncSession, Depends(get_session)]
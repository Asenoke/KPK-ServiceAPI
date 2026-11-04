from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from api.db.models import Base
from config import settings

# Создаём асинхронный движок и асинхронную фабрику сессий для работы с бд
async_engine = create_async_engine(url=settings.DB_URL, echo=True)
async_session = async_sessionmaker(async_engine, expire_on_commit=False, class_=AsyncSession)

# Асинхронная функция для создания таблиц в бд
async def create_db():
    try:
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception as e:
        print(e)

# асинхронная функция получения сессии
async def get_session():
    async with async_session() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

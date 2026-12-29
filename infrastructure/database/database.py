from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from shared.config.config import DB_URL_CONNECT

engine = create_async_engine(url=DB_URL_CONNECT, echo=False)

SessionLocal = async_sessionmaker(engine,expire_on_commit=False,class_=AsyncSession)

async def get_async_db():
    async with SessionLocal() as session:
        yield session

class Base(DeclarativeBase):
    pass
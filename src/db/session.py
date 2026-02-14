from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from typing import AsyncGenerator

from src.core.config import settings

# 创建异步数据库引擎
engine = create_async_engine(
    settings.SQLALCHEMY_DATABASE_URI,
    echo=True,  # 在生产环境中建议设置为 False
    future=True,
)

# 创建异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    autoflush=False,
    class_=AsyncSession,
)

class Base(DeclarativeBase):
    """
    SQLAlchemy 声明性基类，所有模型都应继承此类。
    """
    pass

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话的依赖项。
    该生成器会自动处理会话的创建和关闭。
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

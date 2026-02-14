from datetime import datetime
from typing import Any
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import DateTime
from sqlalchemy.sql import func

class Base(DeclarativeBase):
    """
    所有数据库模型的基类。
    自动将表名设置为类名的小写形式。
    """
    id: Any
    __name__: str
    
    # 自动生成 __tablename__
    @property
    def __tablename__(cls) -> str:
        return cls.__name__.lower()

class TimestampMixin:
    """
    混入类，为模型添加创建时间和更新时间字段。
    """
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(),
        onupdate=func.now()
    )

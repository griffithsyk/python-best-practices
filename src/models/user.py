from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Boolean
from src.db.base_class import Base, TimestampMixin

class User(Base, TimestampMixin):
    """
    用户数据库模型。
    继承自 Base 和 TimestampMixin，拥有基础字段和时间戳字段。
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True, comment="用户ID")
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False, comment="电子邮箱")
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False, comment="哈希密码")
    full_name: Mapped[str] = mapped_column(String(255), nullable=True, comment="全名")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否激活")
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否为超级用户")

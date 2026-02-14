from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict

# 共享属性
class UserBase(BaseModel):
    """
    用户基础 Schema，包含公共属性。
    """
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = True
    is_superuser: bool = False
    full_name: Optional[str] = None

# 创建用户时接收的属性
class UserCreate(UserBase):
    """
    创建用户 Schema，要求必填 email 和 password。
    """
    email: EmailStr
    password: str

# 更新用户时接收的属性
class UserUpdate(UserBase):
    """
    更新用户 Schema，支持更新密码。
    """
    password: Optional[str] = None

class UserInDBBase(UserBase):
    """
    数据库中的用户基础 Schema，包含 ID。
    """
    id: Optional[int] = None
    model_config = ConfigDict(from_attributes=True)

# API 返回的用户属性
class User(UserInDBBase):
    """
    API 返回的用户信息 Schema。
    """
    pass

# 存储在数据库中的额外属性
class UserInDB(UserInDBBase):
    """
    数据库内部使用的用户 Schema，包含哈希密码。
    """
    hashed_password: str

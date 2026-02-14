from pydantic_settings import BaseSettings
from pydantic import PostgresDsn, computed_field
from typing import Optional

class Settings(BaseSettings):
    """
    应用配置类，从环境变量中加载配置项。
    """
    PROJECT_NAME: str = "Python Best Practices"
    VERSION: str = "0.1.0"
    DESCRIPTION: str = "API demonstrating engineering excellence"
    API_V1_STR: str = "/api/v1"
    
    # 数据库配置
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "app_db"
    
    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        """
        根据数据库配置生成 SQLAlchemy 连接字符串 (AsyncPG)
        """
        return str(PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        ))

    # 安全配置
    SECRET_KEY: str = "YOUR_SECRET_KEY_HERE_CHANGE_IN_PRODUCTION"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # AI / LLM 配置
    GOOGLE_API_KEY: Optional[str] = None

    class Config:
        case_sensitive = True
        env_file = ".env"

# 实例化配置对象，供全局使用
settings = Settings()

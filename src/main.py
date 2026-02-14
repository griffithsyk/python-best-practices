from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from src.core.config import settings
from src.api.v1.api import api_router
from src.core.logger import setup_logging

# 设置日志系统
setup_logging()

# 初始化 FastAPI 应用
app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

# 配置 CORS (跨域资源共享)
# 允许来自 settings.BACKEND_CORS_ORIGINS 定义的源进行跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS] if hasattr(settings, "BACKEND_CORS_ORIGINS") else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 API 路由
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/health")
async def health_check():
    """
    健康检查接口，用于验证服务是否正常运行。
    """
    return {"status": "healthy"}

if __name__ == "__main__":
    # 使用 uvicorn 启动应用，支持热重载
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

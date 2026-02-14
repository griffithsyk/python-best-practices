from fastapi import APIRouter
from src.api.v1.endpoints import users, login, agent

api_router = APIRouter()
api_router.include_router(login.router, tags=["login"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(agent.router, prefix="/agent", tags=["agent"])

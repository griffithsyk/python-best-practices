import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings

@pytest.mark.asyncio
async def test_create_user_open(client: AsyncClient, db_session: AsyncSession) -> None:
    email = "openuser@example.com"
    password = "openpassword"
    data = {"email": email, "password": password}
    response = await client.post(f"{settings.API_V1_STR}/users/open", json=data)
    assert 200 <= response.status_code < 300
    created_user = response.json()
    assert created_user["email"] == email
    assert "id" in created_user

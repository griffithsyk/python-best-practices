import pytest
from httpx import AsyncClient
from unittest.mock import patch, MagicMock
from src.core.config import settings

@pytest.mark.asyncio
async def test_chat_agent_missing_key(client: AsyncClient, normal_user_token_headers) -> None:
    # Should fail because API Key is missing in test env by default
    response = await client.post(
        f"{settings.API_V1_STR}/agent/chat",
        headers=normal_user_token_headers,
        json={"input": "Hello"}
    )
    # It might return 500 because of ValueError in AgentFactory or 403/401 if auth fails
    # Assuming auth passes, it hits the endpoint.
    assert response.status_code == 500
    assert "GOOGLE_API_KEY is not set" in response.json()["detail"]

@pytest.mark.asyncio
async def test_chat_agent_mocked(client: AsyncClient, normal_user_token_headers) -> None:
    with patch("src.agent.base.ChatGoogleGenerativeAI") as mock_llm_cls, \
         patch("src.agent.base.settings") as mock_settings:
        
        mock_settings.GOOGLE_API_KEY = "fake_key"
        mock_llm_instance = MagicMock()
        mock_llm_cls.return_value = mock_llm_instance
        
        # Mock the agent executor to avoid actual LangChain execution logic
        with patch("src.api.v1.endpoints.agent.AgentFactory.create_agent") as mock_create_agent:
            mock_executor = MagicMock()
            mock_executor.ainvoke.return_value = {"output": "Mocked response"}
            mock_create_agent.return_value = mock_executor

            response = await client.post(
                f"{settings.API_V1_STR}/agent/chat",
                headers=normal_user_token_headers,
                json={"input": "What is the weather?"}
            )
            
            assert response.status_code == 200
            assert response.json()["output"] == "Mocked response"

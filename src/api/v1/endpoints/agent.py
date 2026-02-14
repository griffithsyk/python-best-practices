from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Any, Dict, List

from src.agent.base import AgentFactory
from src.agent.tools import calculate_length, get_weather
from src.api import deps
from src.models.user import User

router = APIRouter()

class AgentRequest(BaseModel):
    input: str

class AgentResponse(BaseModel):
    output: str

@router.post("/chat", response_model=AgentResponse)
async def chat_with_agent(
    request: AgentRequest,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Chat with an agent that has access to basic tools.
    """
    try:
        factory = AgentFactory()
        tools = [calculate_length, get_weather]
        agent_graph = factory.create_agent(tools)
        
        # Use messages format for the new agent graph
        result = await agent_graph.ainvoke({"messages": [("user", request.input)]})
        
        # Extract the last message content
        last_message = result["messages"][-1]
        return AgentResponse(output=last_message.content)
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent execution failed: {str(e)}")

@router.post("/multimodal", response_model=AgentResponse)
async def multimodal_chat(
    request: AgentRequest,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Placeholder for multimodal chat interactions.
    Note: This requires passing image data which is simplified here.
    """
    # Implementation for multimodal would involve parsing image input
    # and using factory.get_multimodal_llm()
    return AgentResponse(output="Multimodal endpoint placeholder. Please implement image handling.")

from typing import List, Optional, Any

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain_core.tools import BaseTool

from src.core.config import settings

class AgentFactory:
    def __init__(self, model_name: str = "gemini-pro", temperature: float = 0.0):
        if not settings.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is not set in configuration")
        
        self.llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=temperature,
            convert_system_message_to_human=True
        )

    def create_agent(self, tools: List[BaseTool], system_prompt: Optional[str] = None) -> Any:
        if system_prompt is None:
            system_prompt = "You are a helpful assistant."
            
        return create_agent(self.llm, tools=tools, system_prompt=system_prompt)

    def get_multimodal_llm(self) -> ChatGoogleGenerativeAI:
        # For multimodal tasks, we might want to use gemini-pro-vision if it's available or just gemini-pro with image support
        # Note: As of latest updates, gemini-pro might support images or there's a specific vision model.
        # We'll stick to a configurable model name.
        return ChatGoogleGenerativeAI(
            model="gemini-pro-vision", # Or gemini-1.5-flash which is good for multimodal
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.0
        )

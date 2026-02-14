from langchain.tools import tool
from typing import Dict, Any

@tool
def calculate_length(text: str) -> int:
    """Calculates the length of the given text."""
    return len(text)

@tool
def get_weather(location: str) -> Dict[str, Any]:
    """Simulates getting weather information for a location."""
    # In a real app, this would call an external API
    return {
        "location": location,
        "temperature": 22,
        "condition": "Sunny",
        "unit": "Celsius"
    }

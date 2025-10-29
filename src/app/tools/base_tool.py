"""
Base tool class for all AI agent tools
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseTool(ABC):
    """Base class for all tools"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Return the tool name"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Return the tool description"""
        pass
    
    @property
    @abstractmethod
    def parameters(self) -> Dict[str, Any]:
        """Return the tool parameters schema"""
        pass
    
    @abstractmethod
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the tool with given arguments"""
        pass
    
    def to_function_definition(self) -> Dict[str, Any]:
        """Convert tool to OpenAI function definition format"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from app.core.logging import get_logger

# Get logger for base provider operations
logger = get_logger(__name__)


@dataclass
class TokenUsage:
    """Token usage information for a single API call"""
    input_tokens: int
    output_tokens: int
    total_tokens: int
    model_name: str
    provider: str
    cost: float


@dataclass
class ChatMessage:
    """Chat message structure"""
    role: str
    content: str
    name: Optional[str] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None
    tool_call_id: Optional[str] = None


@dataclass
class ChatResponse:
    """Chat response structure"""
    content: str
    token_usage: TokenUsage
    model_name: str
    provider: str
    tool_calls: Optional[List[Dict[str, Any]]] = None


class BaseLLMProvider(ABC):
    """Base class for LLM providers"""
    
    def __init__(self, api_key: str, model_name: str):
        logger.info(f"Initializing {self.__class__.__name__} with model: {model_name}")
        self.api_key = api_key
        self.model_name = model_name
        self.provider_name = self.__class__.__name__.lower().replace('provider', '')
        logger.debug(f"Provider initialized: {self.provider_name} with model: {self.model_name}")
    
    @abstractmethod
    async def chat_completion(
        self,
        messages: List[ChatMessage],
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[str] = None
    ) -> ChatResponse:
        """Generate a chat completion"""
        logger.debug(f"Chat completion requested - messages: {len(messages)}, max_tokens: {max_tokens}, temperature: {temperature}")
        pass
    
    @abstractmethod
    def calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Calculate the cost for token usage"""
        logger.debug(f"Calculating cost for {input_tokens} input tokens and {output_tokens} output tokens")
        pass
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information including pricing"""
        from app.core.config import settings
        
        model_key = f"{self.provider_name}:{self.model_name}"
        logger.debug(f"Getting model info for key: {model_key}")
        model_info = settings.available_models.get(model_key, {})
        logger.debug(f"Model info retrieved: {bool(model_info)}")
        return model_info

from typing import List, Dict, Any, Optional
import requests
from .base_provider import BaseLLMProvider, ChatMessage, ChatResponse, TokenUsage
from app.core.logging import get_logger

# Get logger for OpenRouter provider operations
logger = get_logger(__name__)


class OpenRouterProvider(BaseLLMProvider):
    """OpenRouter LLM provider implementation"""
    
    def __init__(self, api_key: str, model_name: str):
        logger.info(f"Initializing OpenRouter provider with model: {model_name}")
        super().__init__(api_key, model_name)
        self.base_url = "https://openrouter.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",  # Your app's URL
            "X-Title": "AI Chat API"  # Your app's name
        }
        logger.debug("OpenRouter client initialized successfully")
        logger.debug(f"Base URL: {self.base_url}")
    
    async def chat_completion(
        self,
        messages: List[ChatMessage],
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[str] = None
    ) -> ChatResponse:
        """Generate a chat completion using OpenRouter API"""
        logger.info(f"Starting OpenRouter chat completion with {len(messages)} messages")
        logger.debug(f"Parameters: max_tokens={max_tokens}, temperature={temperature}, tools={bool(tools)}, tool_choice={tool_choice}")
        
        try:
            # Convert ChatMessage objects to OpenRouter format
            openrouter_messages = []
            for msg in messages:
                openrouter_msg = {"role": msg.role, "content": msg.content}
                if msg.name:
                    openrouter_msg["name"] = msg.name
                if msg.tool_calls:
                    openrouter_msg["tool_calls"] = msg.tool_calls
                if msg.tool_call_id:
                    openrouter_msg["tool_call_id"] = msg.tool_call_id
                openrouter_messages.append(openrouter_msg)
            
            logger.debug(f"Converted {len(openrouter_messages)} messages to OpenRouter format")
            
            # Prepare API call parameters
            payload = {
                "model": self.model_name,
                "messages": openrouter_messages,
                "temperature": temperature,
            }
            
            if max_tokens:
                payload["max_tokens"] = max_tokens
            
            if tools:
                payload["tools"] = tools
                if tool_choice:
                    payload["tool_choice"] = tool_choice
            
            logger.debug(f"Making OpenRouter API call with payload: {payload}")
            
            # Make the API call
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload
            )
            response.raise_for_status()
            logger.info("OpenRouter API call completed successfully")
            
            response_data = response.json()
            logger.debug(f"Response status: {response.status_code}")
            
            # Extract response content
            content = response_data["choices"][0]["message"].get("content", "") or ""
            logger.debug(f"Response content length: {len(content)}")
            
            # Extract tool calls if any
            tool_calls = None
            if "tool_calls" in response_data["choices"][0]["message"]:
                tool_calls = response_data["choices"][0]["message"]["tool_calls"]
                logger.info(f"Extracted {len(tool_calls)} tool calls from response")
            
            # Extract token usage
            usage = response_data.get("usage", {})
            input_tokens = usage.get("prompt_tokens", 0)
            output_tokens = usage.get("completion_tokens", 0)
            total_tokens = usage.get("total_tokens", 0)
            
            logger.info(f"Token usage: {input_tokens} input, {output_tokens} output, {total_tokens} total")
            
            token_usage = TokenUsage(
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                model_name=self.model_name,
                provider="openrouter",
                cost=self.calculate_cost(input_tokens, output_tokens)
            )
            
            logger.debug(f"Calculated cost: ${token_usage.cost:.6f}")
            
            return ChatResponse(
                content=content,
                token_usage=token_usage,
                model_name=self.model_name,
                provider="openrouter",
                tool_calls=tool_calls
            )
            
        except Exception as e:
            logger.error(f"Error in OpenRouter chat completion: {str(e)}", exc_info=True)
            # Return error response
            token_usage = TokenUsage(
                input_tokens=0,
                output_tokens=0,
                total_tokens=0,
                model_name=self.model_name,
                provider="openrouter",
                cost=0.0
            )
            
            return ChatResponse(
                content=f"Error: {str(e)}",
                token_usage=token_usage,
                model_name=self.model_name,
                provider="openrouter",
                tool_calls=None
            )
    
    def calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Calculate the cost for token usage"""
        logger.debug(f"Calculating cost for {input_tokens} input tokens and {output_tokens} output tokens")
        
        model_info = self.get_model_info()
        if not model_info:
            logger.warning("No model info found, returning 0 cost")
            return 0.0
        
        pricing = model_info.get("cost_per_1k_tokens", {})
        input_cost = (input_tokens / 1000) * pricing.get("input", 0.0)
        output_cost = (output_tokens / 1000) * pricing.get("output", 0.0)
        
        total_cost = input_cost + output_cost
        logger.debug(f"Cost calculation: input=${input_cost:.6f}, output=${output_cost:.6f}, total=${total_cost:.6f}")
        
        return total_cost

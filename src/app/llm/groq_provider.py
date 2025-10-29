from typing import List, Dict, Any, Optional
from groq import Groq
from .base_provider import BaseLLMProvider, ChatMessage, ChatResponse, TokenUsage
from app.core.logging import get_logger

# Get logger for Groq provider operations
logger = get_logger(__name__)


class GroqProvider(BaseLLMProvider):
    """Groq LLM provider implementation"""
    
    def __init__(self, api_key: str, model_name: str):
        logger.info(f"Initializing Groq provider with model: {model_name}")
        super().__init__(api_key, model_name)
        self.client = Groq(api_key=api_key)
        logger.debug("Groq client initialized successfully")
    
    async def chat_completion(
        self,
        messages: List[ChatMessage],
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[str] = None
    ) -> ChatResponse:
        """Generate a chat completion using Groq API"""
        logger.info(f"Starting Groq chat completion with {len(messages)} messages")
        logger.debug(f"Parameters: max_tokens={max_tokens}, temperature={temperature}, tools={bool(tools)}, tool_choice={tool_choice}")
        
        try:
            # Convert ChatMessage objects to Groq format
            groq_messages = []
            for msg in messages:
                groq_msg = {"role": msg.role, "content": msg.content}
                if msg.name:
                    groq_msg["name"] = msg.name
                if msg.tool_calls:
                    groq_msg["tool_calls"] = msg.tool_calls
                if msg.tool_call_id:
                    groq_msg["tool_call_id"] = msg.tool_call_id
                groq_messages.append(groq_msg)
            
            logger.debug(f"Converted {len(groq_messages)} messages to Groq format")
            
            # Prepare API call parameters
            params = {
                "model": self.model_name,
                "messages": groq_messages,
                "temperature": temperature,
            }
            
            if max_tokens:
                params["max_tokens"] = max_tokens
            
            if tools:
                params["tools"] = tools
                if tool_choice:
                    params["tool_choice"] = tool_choice
            
            logger.debug(f"Making Groq API call with params: {params}")
            
            # Make the API call
            response = self.client.chat.completions.create(**params)
            logger.info("Groq API call completed successfully")
            
            # Extract response content
            content = response.choices[0].message.content or ""
            logger.debug(f"Response content length: {len(content)}")
            
            # Extract tool calls if any
            tool_calls = None
            if hasattr(response.choices[0].message, 'tool_calls') and response.choices[0].message.tool_calls:
                tool_calls = []
                for tool_call in response.choices[0].message.tool_calls:
                    tool_calls.append({
                        "id": tool_call.id,
                        "type": tool_call.type,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments
                        }
                    })
                logger.info(f"Extracted {len(tool_calls)} tool calls from response")
            
            # Extract token usage
            usage = response.usage
            token_usage = TokenUsage(
                input_tokens=usage.prompt_tokens,
                output_tokens=usage.completion_tokens,
                total_tokens=usage.total_tokens,
                model_name=self.model_name,
                provider="groq",
                cost=self.calculate_cost(usage.prompt_tokens, usage.completion_tokens)
            )
            
            logger.info(f"Token usage: {usage.prompt_tokens} input, {usage.completion_tokens} output, {usage.total_tokens} total")
            logger.debug(f"Calculated cost: ${token_usage.cost:.6f}")
            
            return ChatResponse(
                content=content,
                token_usage=token_usage,
                model_name=self.model_name,
                provider="groq",
                tool_calls=tool_calls
            )
            
        except Exception as e:
            logger.error(f"Error in Groq chat completion: {str(e)}", exc_info=True)
            # Return error response
            token_usage = TokenUsage(
                input_tokens=0,
                output_tokens=0,
                total_tokens=0,
                model_name=self.model_name,
                provider="groq",
                cost=0.0
            )
            
            return ChatResponse(
                content=f"Error: {str(e)}",
                token_usage=token_usage,
                model_name=self.model_name,
                provider="groq",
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

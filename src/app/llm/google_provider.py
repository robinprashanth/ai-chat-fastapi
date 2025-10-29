from typing import List, Dict, Any, Optional
import json
import uuid
from google import genai
from google.genai import types
from .base_provider import BaseLLMProvider, ChatMessage, ChatResponse, TokenUsage
from app.core.logging import get_logger

# Get logger for Google provider operations
logger = get_logger(__name__)


class GoogleProvider(BaseLLMProvider):
    """Google Gemini LLM provider implementation"""
    
    def __init__(self, api_key: str, model_name: str):
        logger.info(f"Initializing Google provider with model: {model_name}")
        super().__init__(api_key, model_name)
        # New Google Gen AI SDK client
        self.client = genai.Client(api_key=api_key)
        logger.debug("Google Gen AI client initialized successfully")
    
    async def chat_completion(
        self,
        messages: List[ChatMessage],
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[str] = None
    ) -> ChatResponse:
        """Generate a chat completion using Google Gemini API"""
        logger.info(f"Starting Google Gemini chat completion with {len(messages)} messages")
        logger.debug(f"Parameters: max_tokens={max_tokens}, temperature={temperature}, tools={bool(tools)}, tool_choice={tool_choice}")
        
        try:
            # Convert ChatMessage objects to Gemini Content objects
            gemini_contents: List[types.Content] = []
            for msg in messages:
                if msg.role == "system":
                    # Gemini doesn't support system messages directly; handled below
                    logger.debug("Skipping system message (Gemini limitation)")
                    continue
                elif msg.role == "user":
                    gemini_contents.append(
                        types.Content(role="user", parts=[types.Part(text=str(msg.content))])
                    )
                elif msg.role == "assistant":
                    gemini_contents.append(
                        types.Content(role="model", parts=[types.Part(text=str(msg.content))])
                    )
                elif msg.role == "tool":
                    # Include tool outputs as user content for grounding
                    content_text = msg.content if isinstance(msg.content, str) else json.dumps(msg.content)
                    gemini_contents.append(
                        types.Content(role="user", parts=[types.Part(text=str(content_text))])
                    )
            
            logger.debug(f"Converted {len(gemini_contents)} messages to Gemini Content format")
            
            # Handle system message by prepending to first user message
            if messages and messages[0].role == "system":
                if gemini_contents and gemini_contents[0].role == "user":
                    original_part = gemini_contents[0].parts[0]
                    original_text = getattr(original_part, "text", str(original_part))
                    combined = f"{messages[0].content}\n\n{original_text}"
                    gemini_contents[0].parts[0] = types.Part(text=combined)
                    logger.debug("Prepended system message to first user message")
            
            # Prepare generation config
            # generation_config replaced by typed config below
            
            # Prepare tools for Gemini if provided
            gemini_tools = None
            if tools:
                try:
                    # Convert OpenAI-like tool schema to Gemini function_declarations
                    function_declarations = []
                    for t in tools:
                        fn = t.get("function") or {}
                        if not fn:
                            continue
                        function_declarations.append({
                            "name": fn.get("name"),
                            "description": fn.get("description"),
                            "parameters": fn.get("parameters", {}),
                        })
                    if function_declarations:
                        # Use typed Tool wrapper for new SDK
                        tool_obj = types.Tool(function_declarations=function_declarations)
                        gemini_tools = [tool_obj]
                        logger.debug(f"Prepared {len(function_declarations)} Gemini function declarations")
                except Exception as e:
                    logger.warning(f"Failed to prepare Gemini tools: {e}")
            
            # Build config object for new SDK
            config = types.GenerateContentConfig(temperature=temperature)
            if max_tokens:
                # max_output_tokens is the new SDK field name
                config.max_output_tokens = max_tokens
            if gemini_tools:
                config.tools = gemini_tools

            # Generate response using new SDK
            logger.debug("Calling Google Gen AI models.generate_content")
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=gemini_contents if gemini_contents else "",
                config=config,
            )
            logger.info("Google Gemini API call completed successfully")
            
            # Extract response content
            content = response.text or ""
            logger.debug(f"Response content length: {len(content)}")
            
            # Extract tool calls if any (map Gemini function calls to OpenAI-style tool_calls)
            tool_calls = None
            try:
                candidates = getattr(response, "candidates", None) or []
                if candidates:
                    parts = getattr(candidates[0].content, "parts", [])
                else:
                    parts = []
                extracted = []
                for idx, part in enumerate(parts):
                    # Try attribute access (SDK objects)
                    fc = getattr(part, "function_call", None) or getattr(part, "functionCall", None)
                    # Or dict-style
                    if not fc and isinstance(part, dict):
                        fc = part.get("function_call") or part.get("functionCall")
                    if not fc:
                        continue
                    name = getattr(fc, "name", None) or (fc.get("name") if isinstance(fc, dict) else None)
                    args = getattr(fc, "args", None) or getattr(fc, "arguments", None)
                    if args is None and isinstance(fc, dict):
                        args = fc.get("args") or fc.get("arguments") or {}
                    # Ensure args is JSON string for our pipeline
                    try:
                        args_json = json.dumps(args if not isinstance(args, str) else json.loads(args))
                    except Exception:
                        args_json = json.dumps({})
                    extracted.append({
                        "id": f"call_{uuid.uuid4().hex[:8]}_{idx}",
                        "type": "function",
                        "function": {
                            "name": name or "unknown_function",
                            "arguments": args_json,
                        },
                    })
                if extracted:
                    tool_calls = extracted
                    logger.info(f"Extracted {len(tool_calls)} tool calls from Gemini response")
            except Exception as e:
                logger.warning(f"Failed to parse Gemini function calls: {e}")
                tool_calls = None

            # Extract token usage (Gemini provides token count)
            usage_info = response.usage_metadata
            input_tokens = usage_info.prompt_token_count if usage_info else 0
            output_tokens = usage_info.candidates_token_count if usage_info else 0
            total_tokens = input_tokens + output_tokens
            
            logger.info(f"Token usage: {input_tokens} input, {output_tokens} output, {total_tokens} total")
            
            token_usage = TokenUsage(
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                model_name=self.model_name,
                provider="google",
                cost=self.calculate_cost(input_tokens, output_tokens)
            )
            
            logger.debug(f"Calculated cost: ${token_usage.cost:.6f}")
            
            return ChatResponse(
                content=content,
                token_usage=token_usage,
                model_name=self.model_name,
                provider="google",
                tool_calls=tool_calls
            )
            
        except Exception as e:
            logger.error(f"Error in Google Gemini chat completion: {str(e)}", exc_info=True)
            # Return error response
            token_usage = TokenUsage(
                input_tokens=0,
                output_tokens=0,
                total_tokens=0,
                model_name=self.model_name,
                provider="google",
                cost=0.0
            )
            
            return ChatResponse(
                content=f"Error: {str(e)}",
                token_usage=token_usage,
                model_name=self.model_name,
                provider="google",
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

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import json
from app.llm import LLMProviderFactory, ChatMessage, ChatResponse
from app.core.config import settings
from app.tools import ToolManager
from app.core.logging import get_logger

# Get logger for base agent operations
logger = get_logger(__name__)


class BaseAgent(ABC):
    """
    Base Agent class implementing the intelligence, memory, and tools pattern
    Based on the building blocks from ai-cookbook
    """
    
    def __init__(self, model: str = None):
        logger.info(f"Initializing {self.__class__.__name__} with model: {model or settings.default_model}")
        self.model = model or settings.default_model
        self.llm_provider = LLMProviderFactory.create_provider(self.model)
        self.conversation_history: List[Dict[str, str]] = []
        self.tool_manager = ToolManager()
        self.tools = self.tool_manager.get_function_definitions()
        
        # Initialize tool tracking attributes
        self.last_tool_calls = None
        self.last_tool_results = None
        
        logger.info(f"{self.__class__.__name__} initialized successfully")
        logger.debug(f"Model: {self.model}, Tools available: {len(self.tools)}")
    
    def _get_tools(self) -> List[Dict[str, Any]]:
        """Get available tools from the tool manager"""
        logger.debug(f"Getting {len(self.tools)} available tools")
        return self.tool_manager.get_function_definitions()
    
    def _execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Execute a specific tool using the tool manager"""
        logger.debug(f"Executing tool: {tool_name} with arguments: {arguments}")
        try:
            result = self.tool_manager.execute_tool(tool_name, arguments)
            logger.debug(f"Tool {tool_name} executed successfully")
            return result
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {str(e)}", exc_info=True)
            raise
    

    
    def add_message(self, role: str, content: str):
        """Add a message to conversation history (Memory)"""
        logger.debug(f"Adding {role} message to conversation history: {content[:50]}...")
        self.conversation_history.append({"role": role, "content": content})
        logger.debug(f"Conversation history now has {len(self.conversation_history)} messages")
    
    def add_tool_message(self, tool_call_id: str, content: str):
        """Add a tool result message to conversation history (following OpenAI function calling pattern)"""
        logger.debug(f"Adding tool message with call_id {tool_call_id}: {content[:50]}...")
        self.conversation_history.append({
            "role": "tool", 
            "tool_call_id": tool_call_id, 
            "content": content
        })
        logger.debug(f"Conversation history now has {len(self.conversation_history)} messages")
    
    async def get_response(self, user_message: str, use_tools: bool = False) -> str:
        """Get response from the agent (Intelligence)"""
        logger.info(f"Getting response for user message: {user_message[:50]}...")
        logger.debug(f"Use tools: {use_tools}, History length: {len(self.conversation_history)}")
        
        # Add user message to history
        self.add_message("user", user_message)
        
        if use_tools:
            logger.debug("Using tools for response generation")
            return await self._get_response_with_tools()
        else:
            logger.debug("Generating basic response without tools")
            return await self._get_basic_response()
    
    async def _get_basic_response(self) -> str:
        """Get basic response without tool usage"""
        logger.debug("Generating basic response without tools")
        try:
            # Get system prompt and add it as the first message
            system_prompt = self.get_system_prompt()
            logger.debug(f"System prompt: {system_prompt[:100]}...")
            
            # Convert conversation history to ChatMessage objects, starting with system prompt
            messages = [ChatMessage(role="system", content=system_prompt)]
            messages.extend([ChatMessage(role=msg["role"], content=msg["content"]) 
                           for msg in self.conversation_history])
            
            logger.debug(f"Sending {len(messages)} messages to LLM provider (including system prompt)")
            response = await self.llm_provider.chat_completion(
                messages=messages,
                max_tokens=1000
            )
            
            assistant_message = response.content
            self.add_message("assistant", assistant_message)
            
            # Store token usage for billing
            self._store_token_usage(response.token_usage)
            
            logger.info(f"Basic response generated successfully")
            logger.debug(f"Response length: {len(assistant_message)}")
            
            return assistant_message
            
        except Exception as e:
            logger.error(f"Error generating basic response: {str(e)}", exc_info=True)
            error_message = f"Error generating response: {str(e)}"
            self.add_message("assistant", error_message)
            return error_message
    
    async def _get_response_with_tools(self) -> str:
        """Get response with tool usage capability"""
        logger.info("Generating response with tools")
        try:
            # Get system prompt and add it as the first message
            system_prompt = self.get_system_prompt()
            logger.debug(f"System prompt: {system_prompt[:100]}...")
            
            # Convert conversation history to ChatMessage objects, starting with system prompt
            messages = [ChatMessage(role="system", content=system_prompt)]
            messages.extend([ChatMessage(role=msg["role"], content=msg["content"]) 
                           for msg in self.conversation_history])
            
            logger.debug(f"Sending request with {len(messages)} messages and {len(self.tools)} tools")
            logger.debug(f"Available tools: {[tool.get('function', {}).get('name', 'unknown') for tool in self.tools]}")
            
            # First call to determine if tools are needed
            response = await self.llm_provider.chat_completion(
                messages=messages,
                tools=self.tools,
                tool_choice="auto"
            )
            
            logger.debug(f"First response received - content: '{response.content}', tool_calls: {response.tool_calls}")
            
            # Store token usage for the first call
            self._store_token_usage(response.token_usage)
            
            # Check if tools were called
            if response.tool_calls:
                logger.info(f"Tools were called: {len(response.tool_calls)} tool calls")
                
                # Store tool calls for the chat service
                self.last_tool_calls = response.tool_calls
                
                # Add the assistant message with tool calls
                assistant_message = {"role": "assistant", "content": response.content or ""}
                if response.tool_calls:
                    assistant_message["tool_calls"] = response.tool_calls
                self.conversation_history.append(assistant_message)
                logger.debug(f"Added assistant message with {len(response.tool_calls) if response.tool_calls else 0} tool calls")
                
                # Execute each tool call and collect results
                tool_results = []
                for i, tool_call in enumerate(response.tool_calls):
                    tool_name = tool_call["function"]["name"]
                    arguments = json.loads(tool_call["function"]["arguments"])
                    
                    logger.info(f"Executing tool {i+1}/{len(response.tool_calls)}: {tool_name}")
                    logger.debug(f"Tool arguments: {arguments}")
                    
                    # Execute the tool
                    tool_result = self._execute_tool(tool_name, arguments)
                    tool_results.append(tool_result)
                    logger.info(f"Tool {tool_name} executed successfully")
                    logger.debug(f"Tool result: {tool_result}")
                    
                    # Add tool result as a tool message (following OpenAI function calling pattern)
                    self.add_tool_message(tool_call["id"], tool_result)
                
                # Store tool results for the chat service
                self.last_tool_results = tool_results
                
                # Get final response with tool results
                logger.debug("Getting final response incorporating tool results")
                # Convert conversation history to ChatMessage objects, preserving tool_calls and tool_call_id
                # Start with system prompt
                chat_messages = [ChatMessage(role="system", content=self.get_system_prompt())]
                for msg in self.conversation_history:
                    chat_msg = ChatMessage(role=msg["role"], content=msg["content"])
                    if msg.get("tool_calls"):
                        chat_msg.tool_calls = msg["tool_calls"]
                    if msg.get("tool_call_id"):
                        chat_msg.tool_call_id = msg["tool_call_id"]
                    chat_messages.append(chat_msg)
                
                final_response = await self.llm_provider.chat_completion(
                    messages=chat_messages,
                    max_tokens=1000
                )
                
                logger.info(f"Final response generated with tool results")
                logger.debug(f"Final response content: '{final_response.content}'")
                
                # Store token usage for the final call
                self._store_token_usage(final_response.token_usage)
                final_message = final_response.content
                self.add_message("assistant", final_message)
                return final_message
            else:
                logger.info("No tools were called, returning direct response")
                # No tools needed, return the response
                assistant_message = response.content
                self.add_message("assistant", assistant_message)
                
                # Clear tool tracking since no tools were used
                self.last_tool_calls = None
                self.last_tool_results = None
                
                return assistant_message
                
        except Exception as e:
            logger.error(f"Error in _get_response_with_tools: {str(e)}", exc_info=True)
            error_message = f"Error generating response with tools: {str(e)}"
            self.add_message("assistant", error_message)
            return error_message
    
    def _store_token_usage(self, token_usage):
        """Store token usage for billing purposes"""
        logger.debug(f"Storing token usage: {token_usage.input_tokens} input, {token_usage.output_tokens} output, cost: ${token_usage.cost:.6f}")
        # This method will be called by the chat service to store usage in the database
        # For now, we'll just store it in the agent instance
        if not hasattr(self, '_token_usage_history'):
            self._token_usage_history = []
        
        self._token_usage_history.append(token_usage)
        logger.debug(f"Token usage history now has {len(self._token_usage_history)} entries")
    
    def get_token_usage_history(self):
        """Get token usage history for this agent instance"""
        history = getattr(self, '_token_usage_history', [])
        logger.debug(f"Retrieved {len(history)} token usage entries")
        return history
    
    def clear_history(self):
        """Clear conversation history"""
        logger.info("Clearing conversation history")
        history_length = len(self.conversation_history)
        self.conversation_history.clear()
        logger.debug(f"Cleared {history_length} messages from conversation history")
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this specific agent type"""
        pass

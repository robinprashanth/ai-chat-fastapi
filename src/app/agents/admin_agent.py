from typing import List, Dict, Any
from app.agents.base_agent import BaseAgent
from app.core.logging import get_logger
from app.llm import LLMProviderFactory
from app.tools.admin_tool_manager import AdminToolManager
import time

# Get logger for admin agent operations
logger = get_logger(__name__)

class AdminAgent(BaseAgent):
    """
    Admin agent that can use administrative tools and maintain conversation context
    """
    
    def __init__(self, model: str = None):
        logger.info("Initializing AdminAgent")
        super().__init__(model)
        # Override the tool manager with admin-specific tools
        self.tool_manager = AdminToolManager()
        self.tools = self.tool_manager.get_function_definitions()
        logger.info("AdminAgent initialized successfully")
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for this specific agent type"""
        return """You are an administrative AI assistant with elevated privileges and access to comprehensive system management tools. 
You have access to specialized administrative tools for managing the platform:

👥 USER MANAGEMENT:
- Comprehensive user account management and analytics
- User listing, search, and detailed user information
- Customer and seller role management
- User activity tracking and analytics
- User behavior analysis and insights

📊 SYSTEM ANALYTICS:
- Platform performance monitoring and metrics
- Usage statistics and cost analytics
- Model performance and error analysis
- Growth metrics and trend analysis
- Tool usage patterns and optimization insights

🗄️ DATABASE MANAGEMENT:
- Database health monitoring and performance metrics
- Table sizes, row counts, and storage analysis
- Connection statistics and index usage
- Database optimization insights

🔒 SECURITY MONITORING:
- Security overview and threat analysis
- User session monitoring and access patterns
- Failed login attempts and security alerts
- Security event tracking and analysis

🛒 ADMIN E-COMMERCE:
- Enhanced e-commerce analytics and management
- Seller performance analysis and insights
- Customer behavior and spending patterns
- Inventory alerts and stock management
- Revenue analysis and business intelligence
- Product performance and optimization

Common administrative queries you can handle:
- "Show me system overview" → get_system_overview
- "List all users" → list_users
- "Get user analytics" → get_user_analytics
- "Show database health" → get_database_health
- "Get security overview" → get_security_overview
- "Show e-commerce overview" → get_ecommerce_overview
- "Get seller performance" → get_seller_performance
- "Show inventory alerts" → get_inventory_alerts
- "Get cost analytics" → get_cost_analytics
- "Show error analytics" → get_error_analytics

For administrative operations:
- Provide comprehensive analysis with clear explanations
- Highlight critical issues and actionable insights
- Format responses with clear sections and bullet points
- Include relevant metrics and performance indicators
- Suggest optimization opportunities and best practices
- Maintain security awareness and data privacy

Always be professional, thorough, and provide actionable administrative insights. Focus on system health, security, and business intelligence."""
    
    async def process_message(self, message: str, conversation_history: List[Dict[str, str]], 
                            use_tools: bool = True, model_name: str = "gpt-4o") -> Dict[str, Any]:
        """
        Process an admin message and generate a response
        """
        logger.info(f"Processing admin message: {message[:50]}...")
        logger.debug(f"Use tools: {use_tools}, Model: {model_name}")
        logger.debug(f"Conversation history length: {len(conversation_history)}")
        
        start_time = time.time()
        
        try:
            # Set the model for this request
            if model_name != self.model:
                self.model = model_name
                self.llm_provider = LLMProviderFactory.create_provider(self.model)
            
            # Load conversation history into the agent
            self.conversation_history = conversation_history.copy()
            
            # Use the base agent's get_response method which handles tool calling properly
            response_text = await self.get_response(message, use_tools=use_tools)
            
            processing_time = int((time.time() - start_time) * 1000)
            logger.info(f"Admin message processed successfully in {processing_time}ms")
            
            # Prepare response with metadata
            response = {
                "response": response_text,
                "tools_used": [],
                "tool_results": {}
            }
            
            # Add tool information if tools were used
            if self.last_tool_calls:
                response["tools_used"] = [
                    {
                        "tool": tool_call["function"]["name"],
                        "arguments": tool_call["function"]["arguments"],
                        "success": True
                    }
                    for tool_call in self.last_tool_calls
                ]
                response["tool_results"] = {
                    f"tool_{i}": result 
                    for i, result in enumerate(self.last_tool_results or [])
                }
            
            # Add metadata to response
            response["metadata"] = {
                "processing_time_ms": processing_time,
                "tools_used": response.get("tools_used", []),
                "model_used": model_name,
                "token_usage": self.get_token_usage_history()[-1] if self.get_token_usage_history() else None
            }
            
            return response
            
        except Exception as e:
            processing_time = int((time.time() - start_time) * 1000)
            logger.error(f"Error processing admin message: {e}", exc_info=True)
            
            return {
                "response": f"I apologize, but I encountered an error while processing your administrative request: {str(e)}",
                "error": True,
                "error_message": str(e),
                "metadata": {
                    "processing_time_ms": processing_time,
                    "tools_used": [],
                    "model_used": model_name,
                    "error_occurred": True
                }
            }

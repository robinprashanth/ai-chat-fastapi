from typing import List, Dict, Any
from app.agents.base_agent import BaseAgent
from app.core.logging import get_logger
from app.llm import LLMProviderFactory
import time

# Get logger for chat agent operations
logger = get_logger(__name__)

class ChatAgent(BaseAgent):
    """
    Chat agent that can use tools and maintain conversation context
    """
    
    def __init__(self, model: str = None):
        logger.info("Initializing ChatAgent")
        super().__init__(model)
        # BaseAgent already initializes tools through ToolManager
        logger.info("ChatAgent initialized successfully")
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for this specific agent type"""
        return """You are a helpful AI assistant that can use various tools to help answer user questions and perform productivity tasks. 
You have access to a comprehensive set of tools for different purposes:

🛒 E-COMMERCE ANALYTICS:
- Comprehensive e-commerce data analysis and business intelligence
- Product analytics (total products, active products, average price, ratings)
- Seller analytics (total sellers, verified sellers, performance metrics)
- Customer analytics (total customers, average spend, customer behavior)
- Order analytics (total orders, revenue, average order value, status tracking)
- Sales analytics (time-based analysis, revenue trends)
- Inventory management (stock status, low stock alerts, inventory tracking)
- Product details (reviews, variants, images, specifications)
- Customer data (orders, wishlists, shopping carts, preferences)
- Promotional data (active coupons, discounts, campaigns)
- Category analysis (products by category, category performance)
- Business insights (popular products, trending items, performance metrics)

Common e-commerce queries you can handle:
- "Show me product analytics" → get_product_analytics
- "Get seller information" → get_seller_analytics
- "Customer data analysis" → get_customer_analytics
- "Order statistics" → get_order_analytics
- "Sales performance" → get_sales_analytics
- "Inventory status" → get_inventory_status
- "Popular products" → get_popular_products
- "Low stock items" → get_low_stock_products
- "Customer wishlist" → get_customer_wishlist
- "Active coupons" → get_active_coupons
- "Product details for ID X" → get_product_details
- "Orders for customer X" → get_customer_orders
- "Order details for ID X" → get_order_details

🌤️ WEATHER & LOCATION:
- Weather information (provide latitude and longitude coordinates)
Common city coordinates:
- Paris: 48.8566, 2.3522
- London: 51.5074, -0.1278
- New York: 40.7128, -74.0060

💰 FINANCIAL:
- Currency exchange rates (provide base and quote currency codes)
Common currency codes: USD, EUR, INR, GBP, JPY, CAD, AUD, CHF, CNY, BTC, ETH

🔢 CALCULATIONS & DATA:
- Mathematical calculations
- Data analysis and statistics
- Data validation and formatting

📁 FILE OPERATIONS:
- Read, write, and manage files
- List directory contents
- Create directories
- Safe file operations within allowed directories

📝 TEXT PROCESSING:
- Text summarization and analysis
- Translation (basic support for common languages)
- Text formatting (case conversion, etc.)
- Grammar checking and keyword extraction
- Word counting and text statistics

📊 TASK MANAGEMENT:
- Create, update, and manage tasks
- Set priorities and due dates
- Track task status and completion
- Search and filter tasks
- Task prioritization

🌐 WEB SCRAPING:
- Extract content from websites
- Extract links, titles, and metadata
- Search for specific content on web pages
- Extract table data from web pages
- call crawl4ai_scraping to scrap the web data

🕷️ ADVANCED WEB SCRAPING (crawl4ai):
- Comprehensive website scraping with crawl4ai
- Extract all content from any website
- Scrape multiple URLs simultaneously
- Extract text, HTML, and markdown content
- Advanced link extraction and metadata parsing
- Handle complex websites with JavaScript rendering

🔍 SEARCH & INFORMATION:
- Web search capabilities
- Current time and date information

When a user asks a question or requests assistance, analyze what tools would be most helpful and use them appropriately. 

For e-commerce related queries:
- If users ask about products, sales, customers, orders, inventory, or any business metrics, use the ecommerce_analytics tool
- Provide comprehensive analysis with clear explanations of the data
- Suggest actionable insights based on the analytics
- Format responses with clear sections and bullet points for readability

For file operations, always ensure you're working within safe directories. For data analysis, provide clear explanations of the results. For task management, help users stay organized and productive.

Always be polite, informative, and try to provide the most useful answer possible based on the available tools and information."""
    
    async def process_message(self, message: str, conversation_history: List[Dict[str, str]], 
                            use_tools: bool = True, model_name: str = "gpt-4o") -> Dict[str, Any]:
        """
        Process a user message and generate a response
        """
        logger.info(f"Processing message: {message[:50]}...")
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
            logger.info(f"Message processed successfully in {processing_time}ms")
            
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
            logger.error(f"Error processing message: {e}", exc_info=True)
            
            return {
                "response": f"I apologize, but I encountered an error while processing your message: {str(e)}",
                "error": True,
                "error_message": str(e),
                "metadata": {
                    "processing_time_ms": processing_time,
                    "tools_used": [],
                    "model_used": model_name,
                    "error_occurred": True
                }
            }
    


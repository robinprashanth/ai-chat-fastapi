#!/usr/bin/env python3
"""
Admin Tool Manager for managing administrative tools
"""

from typing import Dict, Any, List
from app.core.logging import get_logger

# Import admin tools
from .admin.user_management_tool import UserManagementTool
from .admin.system_analytics_tool import SystemAnalyticsTool
from .admin.database_management_tool import DatabaseManagementTool
from .admin.security_tool import SecurityTool
from .admin.admin_ecommerce_tool import AdminEcommerceTool

logger = get_logger("app.tools.admin_tool_manager")


class AdminToolManager:
    """Manager for administrative tools"""
    
    def __init__(self):
        logger.info("Initializing AdminToolManager")
        self.tools = {}
        self._register_admin_tools()
        logger.info(f"AdminToolManager initialized with {len(self.tools)} tools")
    
    def _register_admin_tools(self):
        """Register all admin tools"""
        admin_tools = [
            UserManagementTool(),
            SystemAnalyticsTool(),
            DatabaseManagementTool(),
            SecurityTool(),
            AdminEcommerceTool()
        ]
        
        for tool in admin_tools:
            self.register_tool(tool)
            logger.debug(f"Registered admin tool: {tool.name}")
    
    def register_tool(self, tool):
        """Register a tool"""
        self.tools[tool.name] = tool
        logger.debug(f"Registered tool: {tool.name}")
    
    def get_tool(self, tool_name: str):
        """Get a specific tool by name"""
        return self.tools.get(tool_name)
    
    def get_all_tools(self) -> Dict[str, Any]:
        """Get all registered tools"""
        return self.tools.copy()
    
    def get_function_definitions(self) -> List[Dict[str, Any]]:
        """Get function definitions for all tools in OpenAI format"""
        function_definitions = []
        for tool in self.tools.values():
            function_definitions.append(tool.to_function_definition())
        return function_definitions
    
    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Execute a specific tool"""
        logger.info(f"Executing admin tool: {tool_name}")
        
        tool = self.get_tool(tool_name)
        if not tool:
            error_msg = f"Admin tool '{tool_name}' not found"
            logger.error(error_msg)
            return error_msg
        
        try:
            result = tool.execute(arguments)
            logger.info(f"Admin tool {tool_name} executed successfully")
            return result
        except Exception as e:
            error_msg = f"Error executing admin tool {tool_name}: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return error_msg
    
    def list_available_tools(self) -> List[str]:
        """List all available tool names"""
        return list(self.tools.keys())
    
    def get_tool_info(self, tool_name: str) -> Dict[str, Any]:
        """Get information about a specific tool"""
        tool = self.get_tool(tool_name)
        if not tool:
            return {"error": f"Tool '{tool_name}' not found"}
        
        return {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.parameters
        }

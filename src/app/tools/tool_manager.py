"""
Tool manager for handling tool registration and execution
"""

from typing import Dict, List, Any
from .base_tool import BaseTool
from .weather_tool import WeatherTool
from .search_tool import SearchTool
from .calculator_tool import CalculatorTool
from .time_tool import TimeTool
from .currency_tool import CurrencyTool
from .file_tool import FileTool
from .text_processing_tool import TextProcessingTool
from .data_analysis_tool import DataAnalysisTool
from .task_management_tool import TaskManagementTool
from .crawl4ai_tool import Crawl4aiTool
from .ecommerce_tool import EcommerceTool


class ToolManager:
    """Manages all available tools"""
    
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}
        self._register_default_tools()
    
    def _register_default_tools(self):
        """Register the default tools"""
        default_tools = [
            WeatherTool(),
            SearchTool(),
            CalculatorTool(),
            TimeTool(),
            CurrencyTool(),
            FileTool(),
            TextProcessingTool(),
            DataAnalysisTool(),
            TaskManagementTool(),
            Crawl4aiTool(),
            EcommerceTool()
        ]
        
        for tool in default_tools:
            self.register_tool(tool)
    
    def register_tool(self, tool: BaseTool):
        """Register a new tool"""
        self._tools[tool.name] = tool
    
    def get_tool(self, tool_name: str) -> BaseTool:
        """Get a tool by name"""
        return self._tools.get(tool_name)
    
    def get_all_tools(self) -> List[BaseTool]:
        """Get all registered tools"""
        return list(self._tools.values())
    
    def get_function_definitions(self) -> List[Dict[str, Any]]:
        """Get all tools as function definitions for LLM providers"""
        return [tool.to_function_definition() for tool in self._tools.values()]
    
    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Execute a tool by name with given arguments"""
        tool = self.get_tool(tool_name)
        if tool:
            return tool.execute(arguments)
        else:
            return f"Unknown tool: {tool_name}"
    
    def list_tools(self) -> List[str]:
        """List all available tool names"""
        return list(self._tools.keys())

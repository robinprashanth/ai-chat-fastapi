"""
Calculator tool for mathematical operations
"""

from typing import Dict, Any
from .base_tool import BaseTool


class CalculatorTool(BaseTool):
    """Tool for mathematical calculations"""
    
    @property
    def name(self) -> str:
        return "calculate"
    
    @property
    def description(self) -> str:
        return "Perform mathematical calculations"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string", 
                    "description": "Mathematical expression to evaluate"
                }
            },
            "required": ["expression"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the calculator tool"""
        try:
            expression = arguments.get("expression", "")
            # Only allow safe mathematical operations
            allowed_chars = set('0123456789+-*/.() ')
            if not all(c in allowed_chars for c in expression):
                return "Error: Invalid characters in expression. Only numbers, basic operators (+, -, *, /), parentheses, and decimal points are allowed."
            
            result = eval(expression)
            return f"Calculation result: {result}"
        except Exception as e:
            return f"Calculation error: {str(e)}"

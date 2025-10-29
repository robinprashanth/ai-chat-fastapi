# AI Agent Tools System

This directory contains the modular tool system for AI agents. The system is designed to be easily maintainable and extensible.

## Architecture

### Base Classes

-   **`BaseTool`**: Abstract base class that all tools must inherit from
-   **`ToolManager`**: Central manager for registering and executing tools

### Current Tools

-   **`WeatherTool`**: Get weather information for cities
-   **`SearchTool`**: Simulated web search functionality
-   **`CalculatorTool`**: Safe mathematical calculations
-   **`TimeTool`**: Current time and date information

## How to Add a New Tool

### 1. Create a new tool class

Create a new file in the `tools/` directory (e.g., `my_tool.py`):

```python
from typing import Dict, Any
from .base_tool import BaseTool

class MyTool(BaseTool):
    """Description of what this tool does"""

    @property
    def name(self) -> str:
        return "my_tool_name"

    @property
    def description(self) -> str:
        return "Description of the tool for the LLM"

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "param1": {
                    "type": "string",
                    "description": "Description of parameter 1"
                }
            },
            "required": ["param1"]
        }

    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the tool with given arguments"""
        param1 = arguments.get("param1", "")
        # Your tool logic here
        return f"Result: {param1}"
```

### 2. Register the tool

Add your tool to the `ToolManager` in `tool_manager.py`:

```python
from .my_tool import MyTool

# In the _register_default_tools method:
default_tools = [
    WeatherTool(),
    SearchTool(),
    CalculatorTool(),
    TimeTool(),
    MyTool()  # Add your new tool here
]
```

### 3. Update the package exports

Add your tool to `__init__.py`:

```python
from .my_tool import MyTool

__all__ = [
    "BaseTool",
    "WeatherTool",
    "SearchTool",
    "CalculatorTool",
    "TimeTool",
    "MyTool",  # Add your new tool here
    "ToolManager"
]
```

## Tool Parameters Schema

Tools use JSON Schema format for parameter definitions:

```python
{
    "type": "object",
    "properties": {
        "param_name": {
            "type": "string",  # or "number", "boolean", "array", "object"
            "description": "Human-readable description",
            "enum": ["option1", "option2"]  # Optional: restrict to specific values
        }
    },
    "required": ["param_name"]  # List of required parameters
}
```

## Tool Execution

Tools are automatically executed by the agent when the LLM decides to use them. The execution flow is:

1. LLM receives user message and available tools
2. LLM decides if tools are needed and which ones to call
3. Agent executes the requested tools with provided arguments
4. Tool results are sent back to the LLM for final response generation

## Testing Tools

Use the `test_tools.py` script to verify your tools work correctly:

```bash
python test_tools.py
```

## Best Practices

1. **Error Handling**: Always wrap tool execution in try-catch blocks
2. **Input Validation**: Validate and sanitize input parameters
3. **Descriptions**: Write clear, concise descriptions for the LLM
4. **Parameters**: Use appropriate parameter types and make required parameters explicit
5. **Return Values**: Return human-readable, informative results
6. **Security**: Be careful with tools that execute code or make external calls

## Example: Adding a Currency Converter Tool

```python
# currency_tool.py
import requests
from typing import Dict, Any
from .base_tool import BaseTool

class CurrencyTool(BaseTool):
    @property
    def name(self) -> str:
        return "convert_currency"

    @property
    def description(self) -> str:
        return "Convert between different currencies using current exchange rates"

    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "amount": {"type": "number", "description": "Amount to convert"},
                "from_currency": {"type": "string", "description": "Source currency code (e.g., USD)"},
                "to_currency": {"type": "string", "description": "Target currency code (e.g., EUR)"}
            },
            "required": ["amount", "from_currency", "to_currency"]
        }

    def execute(self, arguments: Dict[str, Any]) -> str:
        try:
            amount = arguments["amount"]
            from_curr = arguments["from_currency"]
            to_curr = arguments["to_currency"]

            # Use a currency API here
            # For demo purposes, return a mock result
            return f"Converted {amount} {from_curr} to {amount * 0.85} {to_curr} (mock rate)"
        except Exception as e:
            return f"Error converting currency: {str(e)}"
```

This modular approach makes it easy to maintain existing tools and add new ones without cluttering the main agent code!

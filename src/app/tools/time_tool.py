"""
Time tool for getting current time information
"""

from datetime import datetime
from typing import Dict, Any
from .base_tool import BaseTool


class TimeTool(BaseTool):
    """Tool for getting current time information"""
    
    @property
    def name(self) -> str:
        return "get_time"
    
    @property
    def description(self) -> str:
        return "Get current time and date information"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "timezone": {
                    "type": "string", 
                    "description": "Timezone (e.g., 'UTC', 'US/Pacific', 'Europe/London') - defaults to UTC if not specified"
                }
            },
            "required": []
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the time tool"""
        try:
            timezone = arguments.get("timezone", "UTC")
            
            # For simplicity, we'll just return UTC time
            # In production, you could use pytz or zoneinfo for proper timezone handling
            current_time = datetime.utcnow()
            
            return f"Current time in {timezone}: {current_time.strftime('%Y-%m-%d %H:%M:%S')} UTC"
        except Exception as e:
            return f"Error getting time: {str(e)}"

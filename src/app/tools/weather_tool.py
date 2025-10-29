"""
Weather tool for getting current weather information
"""

import requests
from typing import Dict, Any
from .base_tool import BaseTool
from app.core.logging import get_logger

# Get logger for weather tool operations
logger = get_logger(__name__)


class WeatherTool(BaseTool):
    """Tool for getting weather information"""
    
    @property
    def name(self) -> str:
        return "get_weather"
    
    @property
    def description(self) -> str:
        return "Get current weather information for a specific location by name"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "latitude": {
                    "type": "number", 
                    "description": "Latitude coordinate of the location"
                },
                "longitude": {
                    "type": "number", 
                    "description": "Longitude coordinate of the location"
                }
            },
            "required": ["latitude", "longitude"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the weather tool"""
        logger.info(f"Weather tool execution started with arguments: {arguments}")
        
        try:
            latitude = arguments.get("latitude")
            longitude = arguments.get("longitude")
            
            logger.debug(f"Extracted coordinates - Latitude: {latitude}, Longitude: {longitude}")
            
            if latitude is None or longitude is None:
                logger.error("Missing required coordinates - latitude or longitude is None")
                return "Error: Both latitude and longitude are required"
            
            # Validate coordinate types
            if not isinstance(latitude, (int, float)) or not isinstance(longitude, (int, float)):
                logger.error(f"Invalid coordinate types - Latitude: {type(latitude)}, Longitude: {type(longitude)}")
                return "Error: Latitude and longitude must be numbers"
            
            # Validate coordinate ranges
            if not (-90 <= latitude <= 90):
                logger.error(f"Invalid latitude value: {latitude} (must be between -90 and 90)")
                return f"Error: Invalid latitude value: {latitude} (must be between -90 and 90)"
            
            if not (-180 <= longitude <= 180):
                logger.error(f"Invalid longitude value: {longitude} (must be between -180 and 180)")
                return f"Error: Invalid longitude value: {longitude} (must be between -180 and 180)"
            
            logger.info(f"Making API request for coordinates ({latitude}, {longitude})")
            
            api_url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,wind_speed_10m,weather_code"
            logger.debug(f"API URL: {api_url}")
            
            response = requests.get(api_url)
            logger.debug(f"API response status code: {response.status_code}")
            
            if response.status_code != 200:
                logger.error(f"API request failed with status code: {response.status_code}")
                logger.error(f"API response content: {response.text}")
                return f"Error: Weather API request failed with status code {response.status_code}"
            
            data = response.json()
            logger.debug(f"API response data keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
            logger.debug(f"Current weather data: {data.get('current', 'Not found')}")
            
            if "current" not in data:
                logger.error(f"Unexpected API response format - no 'current' key found: {data}")
                return "Error: Unexpected response format from weather API"
            
            current = data["current"]
            temperature = current.get('temperature_2m')
            wind_speed = current.get('wind_speed_10m')
            
            logger.info(f"Weather data retrieved - Temperature: {temperature}°C, Wind Speed: {wind_speed} km/h")
            
            result = f"Current weather at coordinates ({latitude}, {longitude}): Temperature {temperature}°C, Wind Speed {wind_speed} km/h"
            logger.info(f"Weather tool execution completed successfully")
            
            return result
            
        except requests.RequestException as e:
            logger.error(f"Network error during weather API request: {str(e)}", exc_info=True)
            return f"Error: Network error while fetching weather data - {str(e)}"
        except ValueError as e:
            logger.error(f"JSON parsing error: {str(e)}", exc_info=True)
            return f"Error: Invalid response format from weather API - {str(e)}"
        except Exception as e:
            logger.error(f"Unexpected error in weather tool execution: {str(e)}", exc_info=True)
            return f"Error getting weather: {str(e)}"

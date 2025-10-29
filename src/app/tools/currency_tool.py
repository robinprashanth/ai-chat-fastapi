"""
Currency exchange rate tool for getting current exchange rates
"""

import requests
from typing import Dict, Any
from .base_tool import BaseTool
from app.core.logging import get_logger

# Get logger for currency tool operations
logger = get_logger(__name__)


class CurrencyTool(BaseTool):
    """Tool for getting currency exchange rates"""
    
    @property
    def name(self) -> str:
        return "get_exchange_rate"
    
    @property
    def description(self) -> str:
        return "Get current exchange rate from base currency to quote currency (e.g., USD to INR, EUR to GBP)"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "base_currency": {
                    "type": "string", 
                    "description": "Base currency code (e.g., 'USD', 'EUR', 'INR', 'GBP')"
                },
                "quote_currency": {
                    "type": "string", 
                    "description": "Quote currency code (e.g., 'USD', 'EUR', 'INR', 'GBP')"
                }
            },
            "required": ["base_currency", "quote_currency"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the currency exchange tool"""
        logger.info(f"Currency tool execution started with arguments: {arguments}")
        
        try:
            base_currency = arguments.get("base_currency", "").upper()
            quote_currency = arguments.get("quote_currency", "").upper()
            
            logger.debug(f"Getting exchange rate from {base_currency} to {quote_currency}")
            
            if not base_currency or not quote_currency:
                logger.error("Missing required currency codes")
                return "Error: Both base_currency and quote_currency are required"
            
            # Validate currency codes (basic validation)
            if len(base_currency) != 3 or len(quote_currency) != 3:
                logger.error(f"Invalid currency codes: {base_currency}, {quote_currency}")
                return "Error: Currency codes must be 3 letters (e.g., USD, EUR, INR)"
            
            # Use the free exchange API
            api_url = f"https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/{base_currency.lower()}.json"
            logger.debug(f"API URL: {api_url}")
            
            response = requests.get(api_url, timeout=10)
            logger.debug(f"API response status code: {response.status_code}")
            
            if response.status_code != 200:
                logger.error(f"API request failed with status code: {response.status_code}")
                # Try fallback URL
                fallback_url = f"https://latest.currency-api.pages.dev/v1/currencies/{base_currency.lower()}.json"
                logger.debug(f"Trying fallback URL: {fallback_url}")
                response = requests.get(fallback_url, timeout=10)
                
                if response.status_code != 200:
                    logger.error(f"Fallback API also failed with status code: {response.status_code}")
                    return f"Error: Unable to fetch exchange rates. API returned status code {response.status_code}"
            
            data = response.json()
            logger.debug(f"API response data keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
            
            if base_currency.lower() not in data:
                logger.error(f"Base currency {base_currency} not found in API response")
                return f"Error: Base currency {base_currency} not found or not supported"
            
            currency_data = data[base_currency.lower()]
            
            if quote_currency.lower() not in currency_data:
                logger.error(f"Quote currency {quote_currency} not found for base {base_currency}")
                return f"Error: Quote currency {quote_currency} not found or not supported for base {base_currency}"
            
            exchange_rate = currency_data[quote_currency.lower()]
            
            logger.info(f"Exchange rate retrieved: 1 {base_currency} = {exchange_rate} {quote_currency}")
            
            result = f"Current exchange rate: 1 {base_currency} = {exchange_rate} {quote_currency}"
            logger.info(f"Currency tool execution completed successfully")
            
            return result
            
        except requests.RequestException as e:
            logger.error(f"Network error during currency API request: {str(e)}", exc_info=True)
            return f"Error: Network error while fetching exchange rates - {str(e)}"
        except ValueError as e:
            logger.error(f"JSON parsing error: {str(e)}", exc_info=True)
            return f"Error: Invalid response format from currency API - {str(e)}"
        except Exception as e:
            logger.error(f"Unexpected error in currency tool execution: {str(e)}", exc_info=True)
            return f"Error getting exchange rate: {str(e)}"

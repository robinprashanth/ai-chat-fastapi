from typing import Optional
from .base_provider import BaseLLMProvider
from .openai_provider import OpenAIProvider
from .google_provider import GoogleProvider
from .groq_provider import GroqProvider
from .openrouter_provider import OpenRouterProvider
from app.core.config import settings
from app.core.logging import get_logger

# Get logger for provider factory operations
logger = get_logger(__name__)


class LLMProviderFactory:
    """Factory for creating LLM providers"""
    
    @staticmethod
    def create_provider(model_name: str) -> Optional[BaseLLMProvider]:
        """Create a provider instance based on the model name"""
        logger.info(f"Creating provider for model: {model_name}")
        
        try:
            # Extract provider from model name (e.g., "openai:gpt-4o" -> "openai")
            if ":" not in model_name:
                model_name = f"openai:{model_name}"  # Default to OpenAI
                logger.debug(f"Defaulting to OpenAI provider for model: {model_name}")
            
            provider_name, actual_model = model_name.split(":", 1)
            logger.debug(f"Provider: {provider_name}, Model: {actual_model}")
            
            # Get API key for the provider
            api_key = LLMProviderFactory._get_api_key(provider_name)
            if not api_key:
                logger.error(f"No API key found for provider: {provider_name}")
                raise ValueError(f"No API key found for provider: {provider_name}")
            
            logger.debug(f"API key retrieved for provider: {provider_name}")
            
            # Create provider instance
            if provider_name == "openai":
                logger.info(f"Creating OpenAI provider with model: {actual_model}")
                return OpenAIProvider(api_key, actual_model)
            elif provider_name == "google":
                logger.info(f"Creating Google provider with model: {actual_model}")
                return GoogleProvider(api_key, actual_model)
            elif provider_name == "groq":
                logger.info(f"Creating Groq provider with model: {actual_model}")
                return GroqProvider(api_key, actual_model)
            elif provider_name == "openrouter":
                logger.info(f"Creating OpenRouter provider with model: {actual_model}")
                return OpenRouterProvider(api_key, actual_model)
            elif provider_name == "anthropic":
                # TODO: Implement Anthropic provider
                logger.error(f"Provider {provider_name} not yet implemented")
                raise NotImplementedError(f"Provider {provider_name} not yet implemented")
            else:
                logger.error(f"Unknown provider: {provider_name}")
                raise ValueError(f"Unknown provider: {provider_name}")
                
        except Exception as e:
            logger.error(f"Error creating provider for model {model_name}: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def _get_api_key(provider_name: str) -> Optional[str]:
        """Get API key for a specific provider"""
        logger.debug(f"Getting API key for provider: {provider_name}")
        
        if provider_name == "openai":
            api_key = settings.openai_api_key
        elif provider_name == "google":
            api_key = settings.google_api_key
        elif provider_name == "groq":
            api_key = settings.groq_api_key
        elif provider_name == "openrouter":
            api_key = settings.openrouter_api_key
        elif provider_name == "anthropic":
            api_key = settings.anthropic_api_key
        else:
            api_key = None
        
        if api_key:
            logger.debug(f"API key found for {provider_name}")
        else:
            logger.warning(f"No API key configured for {provider_name}")
        
        return api_key
    
    @staticmethod
    def get_available_models() -> dict:
        """Get list of available models with their configurations"""
        logger.debug("Getting available models from settings")
        models = settings.available_models
        logger.debug(f"Found {len(models)} available models")
        return models
    
    @staticmethod
    def get_default_model() -> str:
        """Get the default model"""
        logger.debug("Getting default model from settings")
        default_model = settings.default_model
        logger.debug(f"Default model: {default_model}")
        return default_model

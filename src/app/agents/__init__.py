from .base_agent import BaseAgent
from .chat_agent import ChatAgent
from app.core.logging import get_logger

# Get logger for agents module operations
logger = get_logger(__name__)

# Log module initialization
logger.info("Agents module initialized")
logger.debug("Available agents: BaseAgent, ChatAgent")

__all__ = ["BaseAgent", "ChatAgent"]

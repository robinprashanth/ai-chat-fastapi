from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.chat import User, Conversation, Message, TokenUsage, ConversationAnalytics
from app.schemas.chat import ChatRequest, ChatResponse, ConversationCreate
from app.agents.chat_agent import ChatAgent
from app.core.redis_client import get_redis
from app.core.config import settings
from app.core.logging import get_logger
from app.llm import TokenUsage as LLMTokenUsage
import json
import time
import uuid
from datetime import datetime, timezone

# Get logger for chat service
logger = get_logger(__name__)

class ChatService:
    """
    Service layer for managing chat functionality with enhanced metadata tracking
    """
    
    def __init__(self):
        logger.info("Initializing ChatService")
        try:
            # Import the synchronous Redis client for the constructor
            from app.core.redis_client import get_sync_redis
            self.redis_client = get_sync_redis()
            logger.info(" Redis client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Redis client: {e}")
            self.redis_client = None
    
    async def create_conversation(self, db: AsyncSession, user_id: int, conversation: ConversationCreate) -> Conversation:
        """Create a new conversation"""
        logger.info(f"Creating new conversation for user {user_id} with title: {conversation.title}")
        try:
            new_conversation = Conversation(user_id=user_id, title=conversation.title)
            db.add(new_conversation)
            await db.commit()
            await db.refresh(new_conversation)
            logger.info(f" Conversation created successfully with ID {new_conversation.id}")
            
            # Create analytics record
            logger.debug(f"Creating analytics record for conversation {new_conversation.id}")
            analytics = ConversationAnalytics(
                conversation_id=new_conversation.id,
                user_id=user_id,
                first_message_at=new_conversation.created_at
            )
            db.add(analytics)
            await db.commit()
            logger.info(f" Analytics record created for conversation {new_conversation.id}")
            
            return new_conversation
        except Exception as e:
            logger.error(f"Failed to create conversation for user {user_id}: {e}", exc_info=True)
            await db.rollback()
            raise
    
    async def get_conversation(self, db: AsyncSession, conversation_id: int, user_id: int) -> Optional[Conversation]:
        """Get a conversation by ID, ensuring it belongs to the user"""
        logger.info(f"Retrieving conversation {conversation_id} for user {user_id}")
        try:
            from sqlalchemy.orm import selectinload
            
            result = await db.execute(
                select(Conversation)
                .options(selectinload(Conversation.messages))
                .filter(
                    Conversation.id == conversation_id,
                    Conversation.user_id == user_id
                )
            )
            conversation = result.scalar_one_or_none()
            
            if conversation:
                logger.info(f" Conversation {conversation_id} retrieved successfully for user {user_id}")
                logger.debug(f"Conversation has {len(conversation.messages)} messages")
            else:
                logger.warning(f"⚠️  Conversation {conversation_id} not found for user {user_id}")
            
            return conversation
        except Exception as e:
            logger.error(f"Error retrieving conversation {conversation_id} for user {user_id}: {e}", exc_info=True)
            raise
    
    async def get_user_conversations(self, db: AsyncSession, user_id: int) -> List[Conversation]:
        """Get all conversations for a user"""
        logger.info(f"Retrieving all conversations for user {user_id}")
        try:
            from sqlalchemy.orm import selectinload
            
            result = await db.execute(
                select(Conversation)
                .options(selectinload(Conversation.messages))
                .filter(
                    Conversation.user_id == user_id
                ).order_by(Conversation.updated_at.desc())
            )
            conversations = result.scalars().all()
            logger.info(f" Retrieved {len(conversations)} conversations for user {user_id}")
            return conversations
        except Exception as e:
            logger.error(f"Error retrieving conversations for user {user_id}: {e}", exc_info=True)
            raise
    
    async def add_message(self, db: AsyncSession, conversation_id: int, role: str, content: str, 
                         message_metadata: Optional[Dict] = None, model_used: Optional[str] = None,
                         provider_used: Optional[str] = None, tokens_consumed: Optional[int] = None,
                         cost: Optional[float] = None, processing_time_ms: Optional[int] = None,
                         tool_calls: Optional[Dict] = None, tool_results: Optional[Dict] = None,
                         error_occurred: bool = False, error_message: Optional[str] = None) -> Message:
        """Add a message to a conversation with enhanced metadata"""
        logger.info(f"Adding {role} message to conversation {conversation_id}")
        logger.debug(f"Message content preview: {content[:100]}...")
        
        try:
            message = Message(
                conversation_id=conversation_id,
                role=role,
                content=content,
                message_metadata=message_metadata,
                model_used=model_used,
                provider_used=provider_used,
                tokens_consumed=tokens_consumed,
                cost=cost,
                processing_time_ms=processing_time_ms,
                tool_calls=tool_calls,
                tool_results=tool_results,
                error_occurred=error_occurred,
                error_message=error_message
            )
            db.add(message)
            await db.commit()
            await db.refresh(message)
            logger.info(f" Message added successfully with ID {message.id}")
            
            # Update conversation metadata
            await self._update_conversation_metadata(db, conversation_id)
            
            return message
        except Exception as e:
            logger.error(f"Failed to add message to conversation {conversation_id}: {e}", exc_info=True)
            await db.rollback()
            raise
    
    async def get_conversation_messages(self, db: AsyncSession, conversation_id: int) -> List[Message]:
        """Get all messages for a conversation"""
        result = await db.execute(
            select(Message).filter(
                Message.conversation_id == conversation_id
            ).order_by(Message.created_at.asc())
        )
        return result.scalars().all()
    
    async def store_token_usage(
        self, 
        db: AsyncSession, 
        user_id: int, 
        conversation_id: int, 
        message_id: int, 
        token_usage: LLMTokenUsage,
        usage_type: str = "chat",
        request_id: Optional[str] = None,
        response_time_ms: Optional[int] = None,
        success: bool = True,
        error_details: Optional[Dict] = None,
        rate_limit_info: Optional[Dict] = None
    ) -> TokenUsage:
        """Store enhanced token usage in the database for billing and analytics"""
        # Calculate proportional costs for input/output tokens
        total_tokens = token_usage.total_tokens
        if total_tokens > 0:
            input_cost = token_usage.cost * (token_usage.input_tokens / total_tokens)
            output_cost = token_usage.cost * (token_usage.output_tokens / total_tokens)
        else:
            input_cost = 0.0
            output_cost = 0.0
        
        db_token_usage = TokenUsage(
            user_id=user_id,
            conversation_id=conversation_id,
            message_id=message_id,
            model_name=token_usage.model_name,
            provider=token_usage.provider,
            input_tokens=token_usage.input_tokens,
            output_tokens=token_usage.output_tokens,
            total_tokens=total_tokens,
            input_cost=input_cost,
            output_cost=output_cost,
            total_cost=token_usage.cost,
            usage_type=usage_type,
            request_id=request_id or str(uuid.uuid4()),
            response_time_ms=response_time_ms,
            success=success,
            error_details=error_details,
            rate_limit_info=rate_limit_info
        )
        
        db.add(db_token_usage)
        await db.commit()
        await db.refresh(db_token_usage)
        
        # Update conversation analytics
        await self._update_conversation_analytics(db, conversation_id, user_id)
        
        return db_token_usage
    
    async def _update_conversation_metadata(self, db: AsyncSession, conversation_id: int):
        """Update conversation-level metadata based on messages and token usage"""
        # Get message count and total tokens
        messages_result = await db.execute(
            select(func.count(Message.id), func.coalesce(func.sum(Message.tokens_consumed), 0))
            .filter(Message.conversation_id == conversation_id)
        )
        message_count, total_tokens = messages_result.first()
        
        # Get total cost
        cost_result = await db.execute(
            select(func.coalesce(func.sum(Message.cost), 0.0))
            .filter(Message.conversation_id == conversation_id)
        )
        total_cost = cost_result.scalar() or 0.0
        
        # Get primary model used
        model_result = await db.execute(
            select(Message.model_used, func.count(Message.id))
            .filter(Message.conversation_id == conversation_id, Message.model_used.isnot(None))
            .group_by(Message.model_used)
            .order_by(func.count(Message.id).desc())
        )
        primary_model = model_result.first()
        primary_model_used = primary_model[0] if primary_model else None
        
        # Get tools used
        tools_result = await db.execute(
            select(Message.tool_calls)
            .filter(Message.conversation_id == conversation_id, Message.tool_calls.isnot(None))
        )
        tools_used = []
        for row in tools_result:
            if row[0]:
                for tool_call in row[0]:
                    tool_name = tool_call.get("function", {}).get("name")
                    if tool_name and tool_name not in tools_used:
                        tools_used.append(tool_name)
        
        # Update conversation
        await db.execute(
            Conversation.__table__.update()
            .where(Conversation.id == conversation_id)
            .values(
                total_messages=message_count,
                total_tokens_consumed=total_tokens,
                total_cost=total_cost,
                primary_model_used=primary_model_used,
                tools_used=tools_used,
                updated_at=datetime.now(timezone.utc)
            )
        )
        await db.commit()
    
    async def _update_conversation_analytics(self, db: AsyncSession, conversation_id: int, user_id: int):
        """Update conversation analytics with latest metrics"""
        # Get conversation analytics record
        analytics_result = await db.execute(
            select(ConversationAnalytics)
            .filter(ConversationAnalytics.conversation_id == conversation_id)
        )
        analytics = analytics_result.scalar_one_or_none()
        
        if not analytics:
            # Create new analytics record if it doesn't exist
            analytics = ConversationAnalytics(
                conversation_id=conversation_id,
                user_id=user_id
            )
            db.add(analytics)
            await db.commit()
            await db.refresh(analytics)
        
        # Get latest metrics
        messages_result = await db.execute(
            select(func.count(Message.id), func.coalesce(func.sum(Message.tokens_consumed), 0))
            .filter(Message.conversation_id == conversation_id)
        )
        message_count, total_tokens = messages_result.first()
        
        cost_result = await db.execute(
            select(func.coalesce(func.sum(Message.cost), 0.0))
            .filter(Message.conversation_id == conversation_id)
        )
        total_cost = cost_result.scalar() or 0.0
        
        # Get models used breakdown
        models_result = await db.execute(
            select(Message.model_used, func.count(Message.id), func.coalesce(func.sum(Message.tokens_consumed), 0))
            .filter(Message.conversation_id == conversation_id, Message.model_used.isnot(None))
            .group_by(Message.model_used)
        )
        models_used = {}
        for model_name, count, tokens in models_result:
            models_used[model_name] = {"count": count, "tokens": tokens}
        
        # Get tools used breakdown
        tools_result = await db.execute(
            select(Message.tool_calls)
            .filter(Message.conversation_id == conversation_id, Message.tool_calls.isnot(None))
        )
        tools_used = {}
        for row in tools_result:
            if row[0]:
                for tool_call in row[0]:
                    tool_name = tool_call.get("function", {}).get("name")
                    if tool_name:
                        if tool_name not in tools_used:
                            tools_used[tool_name] = {"calls": 0, "success_rate": 1.0}
                        tools_used[tool_name]["calls"] += 1
        
        # Calculate average response time
        time_result = await db.execute(
            select(func.avg(Message.processing_time_ms))
            .filter(Message.conversation_id == conversation_id, Message.processing_time_ms.isnot(None))
        )
        avg_response_time = time_result.scalar()
        
        # Calculate total processing time
        total_processing_result = await db.execute(
            select(func.coalesce(func.sum(Message.processing_time_ms), 0))
            .filter(Message.conversation_id == conversation_id, Message.processing_time_ms.isnot(None))
        )
        total_processing_time = total_processing_result.scalar() or 0
        
        # Calculate error rate
        error_result = await db.execute(
            select(func.count(Message.id))
            .filter(Message.conversation_id == conversation_id, Message.error_occurred == True)
        )
        error_count = error_result.scalar()
        error_rate = (error_count / message_count) if message_count > 0 else 0.0
        
        # Get first and last message timestamps
        timestamps_result = await db.execute(
            select(func.min(Message.created_at), func.max(Message.created_at))
            .filter(Message.conversation_id == conversation_id)
        )
        first_message_at, last_message_at = timestamps_result.first()
        
        # Update analytics
        await db.execute(
            ConversationAnalytics.__table__.update()
            .where(ConversationAnalytics.id == analytics.id)
            .values(
                total_tokens=total_tokens,
                total_cost=total_cost,
                message_count=message_count,
                models_used=models_used,
                tools_used=tools_used,
                average_response_time_ms=avg_response_time,
                total_processing_time_ms=total_processing_time,
                error_rate=error_rate,
                first_message_at=first_message_at,
                last_message_at=last_message_at,
                updated_at=datetime.now(timezone.utc)
            )
        )
        await db.commit()
    
    def _get_agent_from_cache(self, conversation_id: int) -> Optional[ChatAgent]:
        """Get agent from Redis cache"""
        if self.redis_client:
            agent_data = self.redis_client.get(f"agent:{conversation_id}")
            if agent_data:
                # In a real implementation, you'd need to properly reconstruct the agent
                # For now, we'll create a new one and load the conversation history
                return None
        return None
    
    def _cache_agent(self, conversation_id: int, agent: ChatAgent):
        """Cache agent in Redis (simplified implementation)"""
        # In a real implementation, you'd serialize the agent state
        # For now, we'll just store a flag indicating the agent exists
        if self.redis_client:
            self.redis_client.setex(f"agent:{conversation_id}", 3600, "exists")
    
    async def _load_conversation_history(self, db: AsyncSession, conversation_id: int) -> List[Dict[str, str]]:
        """Load conversation history from database"""
        messages = await self.get_conversation_messages(db, conversation_id)
        history = []
        
        for msg in messages:
            if msg.role in ["user", "assistant", "system"]:
                history.append({"role": msg.role, "content": msg.content})
        
        return history
    
    def _save_conversation_history(self, db: AsyncSession, conversation_id: int, history: List[Dict[str, str]]):
        """Save conversation history to database"""
        # This is a simplified approach - in production you'd want to be more careful
        # about not duplicating messages
        pass
    
    async def process_chat_message(self, db: AsyncSession, user_id: int, chat_request: ChatRequest) -> ChatResponse:
        """Process a chat message and return a response with comprehensive metadata"""
        start_time = time.time()
        
        try:
            # Get or create conversation
            if chat_request.conversation_id:
                conversation = await self.get_conversation(db, chat_request.conversation_id, user_id)
                if not conversation:
                    raise ValueError("Conversation not found or access denied")
            else:
                # Create new conversation with first message as title
                title = chat_request.message[:50] + "..." if len(chat_request.message) > 50 else chat_request.message
                from app.schemas.chat import ConversationCreate
                conv_create = ConversationCreate(title=title)
                conversation = await self.create_conversation(db, user_id, conv_create)
            
            # Create agent with specified model or default
            model_name = chat_request.model_name or settings.default_model
            agent = ChatAgent(model=model_name)
            
            # Load existing conversation history
            if chat_request.conversation_id:
                history = await self._load_conversation_history(db, chat_request.conversation_id)
                for msg in history:
                    agent.add_message(msg["role"], msg["content"])
            
            # Get response from the agent
            response = await agent.get_response(chat_request.message, chat_request.use_tools)
            
            # Calculate processing time
            processing_time_ms = int((time.time() - start_time) * 1000)
            
            # Extract tool calls and results from agent response
            tool_calls = None
            tool_results = None
            if hasattr(agent, 'last_tool_calls'):
                tool_calls = agent.last_tool_calls
            if hasattr(agent, 'last_tool_results'):
                tool_results = agent.last_tool_results
            
            # Save user message with metadata
            user_message = await self.add_message(
                db, conversation.id, "user", chat_request.message,
                model_used=model_name,
                provider_used=model_name.split(":")[0] if ":" in model_name else None
            )
            
            # Save assistant message with comprehensive metadata
            assistant_message = await self.add_message(
                db, conversation.id, "assistant", response,
                model_used=model_name,
                provider_used=model_name.split(":")[0] if ":" in model_name else None,
                processing_time_ms=processing_time_ms,
                tool_calls=tool_calls,
                tool_results=tool_results
            )
            
            # Store token usage for billing with enhanced metadata
            token_usage_history = agent.get_token_usage_history()
            request_id = str(uuid.uuid4())
            
            for token_usage in token_usage_history:
                await self.store_token_usage(
                    db, user_id, conversation.id, assistant_message.id, 
                    token_usage, "chat", request_id, processing_time_ms
                )
            
            # Update conversation timestamp
            conversation.updated_at = datetime.now(timezone.utc)
            await db.commit()
            
            # Prepare enhanced response metadata
            response_metadata = {
                "model_used": model_name,
                "provider_used": model_name.split(":")[0] if ":" in model_name else None,
                "processing_time_ms": processing_time_ms,
                "tools_called": tool_calls,
                "conversation_id": conversation.id,
                "total_messages": conversation.total_messages,
                "total_tokens": conversation.total_tokens_consumed,
                "total_cost": conversation.total_cost
            }
            
            return ChatResponse(
                response=response,
                conversation_id=conversation.id,
                message_id=assistant_message.id,
                response_metadata=response_metadata,
                tokens_consumed=sum(tu.total_tokens for tu in token_usage_history),
                cost=sum(tu.cost for tu in token_usage_history),
                model_used=model_name,
                provider_used=model_name.split(":")[0] if ":" in model_name else None,
                processing_time_ms=processing_time_ms,
            )
            
        except Exception as e:
            # Log error and store error metadata
            error_processing_time_ms = int((time.time() - start_time) * 1000)
            
            if 'conversation' in locals():
                # Save error message
                await self.add_message(
                    db, conversation.id, "system", f"Error: {str(e)}",
                    error_occurred=True,
                    error_message=str(e),
                    processing_time_ms=error_processing_time_ms
                )
            
            raise e
    
    async def delete_conversation(self, db: AsyncSession, conversation_id: int, user_id: int) -> bool:
        """Delete a conversation and all its messages"""
        conversation = await self.get_conversation(db, conversation_id, user_id)
        if not conversation:
            return False
        
        # Delete all messages first
        messages_result = await db.execute(
            select(Message).filter(Message.conversation_id == conversation_id)
        )
        messages = messages_result.scalars().all()
        for message in messages:
            await db.delete(message)
        
        # Delete conversation analytics
        analytics_result = await db.execute(
            select(ConversationAnalytics).filter(ConversationAnalytics.conversation_id == conversation_id)
        )
        analytics = analytics_result.scalar_one_or_none()
        if analytics:
            await db.delete(analytics)
        
        # Delete conversation
        await db.delete(conversation)
        await db.commit()
        
        # Remove from cache
        if self.redis_client:
            self.redis_client.delete(f"agent:{conversation_id}")
        
        return True
    
    async def get_conversation_analytics(self, db: AsyncSession, conversation_id: int, user_id: int) -> Optional[ConversationAnalytics]:
        """Get detailed analytics for a conversation"""
        result = await db.execute(
            select(ConversationAnalytics)
            .filter(
                ConversationAnalytics.conversation_id == conversation_id,
                ConversationAnalytics.user_id == user_id
            )
        )
        return result.scalar_one_or_none()
    
    async def get_user_usage_summary(self, db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """Get comprehensive usage summary for a user"""
        # Get total tokens and cost
        usage_result = await db.execute(
            select(func.sum(Conversation.total_tokens_consumed), func.sum(Conversation.total_cost))
            .filter(Conversation.user_id == user_id)
        )
        total_tokens, total_cost = usage_result.first()
        
        # Get usage by model
        model_usage_result = await db.execute(
            select(Message.model_used, func.count(Message.id), func.sum(Message.tokens_consumed))
            .filter(Message.user_id == user_id, Message.model_used.isnot(None))
            .group_by(Message.model_used)
        )
        usage_by_model = {}
        for model, count, tokens in model_usage_result:
            usage_by_model[model] = {"message_count": count, "tokens": tokens or 0}
        
        # Get tool usage
        tool_usage_result = await db.execute(
            select(Message.tool_calls)
            .filter(Message.user_id == user_id, Message.tool_calls.isnot(None))
        )
        tool_usage = {}
        for row in tool_usage_result:
            if row[0]:
                for tool_call in row[0]:
                    tool_name = tool_call.get("function", {}).get("name")
                    if tool_name:
                        if tool_name not in tool_usage:
                            tool_usage[tool_name] = {"calls": 0}
                        tool_usage[tool_name]["calls"] += 1
        
        return {
            "user_id": user_id,
            "total_tokens": total_tokens or 0,
            "total_cost": total_cost or 0.0,
            "usage_by_model": usage_by_model,
            "tool_usage": tool_usage
        }

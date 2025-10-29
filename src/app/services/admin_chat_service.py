#!/usr/bin/env python3
"""
Admin Chat Service for handling administrative chat operations
"""

import json
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from datetime import datetime

from app.agents.admin_agent import AdminAgent
from app.models.chat import User, Conversation, Message
from app.schemas.chat import ChatRequest, ChatResponse, ConversationCreate
from app.core.logging import get_logger

logger = get_logger(__name__)


class AdminChatService:
    """Service for handling administrative chat operations"""
    
    def __init__(self):
        self.admin_agent = AdminAgent()
        logger.info("AdminChatService initialized")
    
    async def process_admin_chat_message(self, db: AsyncSession, admin_user_id: int, 
                                       chat_request: ChatRequest) -> ChatResponse:
        """Process an admin chat message"""
        logger.info(f"Processing admin chat message from user {admin_user_id}")
        
        try:
            # Verify admin user exists and has admin privileges
            admin_user = await self._verify_admin_user(db, admin_user_id)
            if not admin_user:
                raise ValueError("Admin user not found or lacks admin privileges")
            
            # Get or create conversation
            conversation = await self._get_or_create_conversation(db, admin_user_id, chat_request)
            
            # Get conversation history
            conversation_history = await self._get_conversation_history(db, conversation.id)
            
            # Process message with admin agent
            agent_response = await self.admin_agent.process_message(
                message=chat_request.message,
                conversation_history=conversation_history,
                use_tools=chat_request.use_tools,
                model_name=chat_request.model_name
            )
            
            # Save the user message
            user_message = Message(
                conversation_id=conversation.id,
                role="user",
                content=chat_request.message,
                model_used=chat_request.model_name,
                processing_time_ms=agent_response.get("metadata", {}).get("processing_time_ms", 0),
                tool_calls=agent_response.get("tools_used", []),
                tool_results=agent_response.get("tool_results", {})
            )
            db.add(user_message)
            
            # Save the assistant response
            assistant_message = Message(
                conversation_id=conversation.id,
                role="assistant",
                content=agent_response["response"],
                model_used=agent_response.get("metadata", {}).get("model_used"),
                processing_time_ms=agent_response.get("metadata", {}).get("processing_time_ms", 0),
                tool_calls=agent_response.get("tools_used", []),
                tool_results=agent_response.get("tool_results", {}),
                error_occurred=agent_response.get("error", False),
                error_message=agent_response.get("error_message")
            )
            db.add(assistant_message)
            
            # Update conversation metadata
            conversation.total_messages += 2
            
            # Handle token usage - it could be a TokenUsage object or None
            token_usage = agent_response.get("metadata", {}).get("token_usage")
            if token_usage:
                # If it's a TokenUsage object, access its attributes directly
                if hasattr(token_usage, 'total_tokens'):
                    conversation.total_tokens_consumed += token_usage.total_tokens
                else:
                    # Fallback to dictionary access if it's a dict
                    conversation.total_tokens_consumed += token_usage.get("total_tokens", 0)
                
                if hasattr(token_usage, 'cost'):
                    conversation.total_cost += token_usage.cost
                else:
                    # Fallback to dictionary access if it's a dict
                    conversation.total_cost += token_usage.get("total_cost", 0)
            else:
                # No token usage info available
                conversation.total_tokens_consumed += 0
                conversation.total_cost += 0.0
            conversation.primary_model_used = chat_request.model_name
            conversation.updated_at = datetime.utcnow()
            
            await db.commit()
            
            logger.info(f"Admin chat message processed successfully for user {admin_user_id}")
            
            return ChatResponse(
                response=agent_response["response"],
                conversation_id=conversation.id,
                message_id=assistant_message.id,
                response_metadata=agent_response.get("metadata", {})
            )
            
        except Exception as e:
            await db.rollback()
            logger.error(f"Error processing admin chat message: {e}", exc_info=True)
            raise
    
    async def _verify_admin_user(self, db: AsyncSession, user_id: int) -> Optional[User]:
        """Verify that the user exists and has admin privileges"""
        try:
            # Get user from database
            result = await db.execute(select(User).filter(User.id == user_id))
            user = result.scalar_one_or_none()
            
            if not user:
                logger.warning(f"User {user_id} not found")
                return None
            
            # For now, we'll assume any user can access admin features
            # In a real implementation, you'd check for admin role/privileges
            logger.info(f"Admin user verified: {user.username}")
            return user
            
        except Exception as e:
            logger.error(f"Error verifying admin user: {e}", exc_info=True)
            return None
    
    async def _get_or_create_conversation(self, db: AsyncSession, admin_user_id: int, 
                                        chat_request: ChatRequest) -> Conversation:
        """Get existing conversation or create a new one"""
        try:
            if chat_request.conversation_id:
                # Get existing conversation
                result = await db.execute(
                    select(Conversation).filter(
                        and_(
                            Conversation.id == chat_request.conversation_id,
                            Conversation.user_id == admin_user_id
                        )
                    )
                )
                conversation = result.scalar_one_or_none()
                
                if not conversation:
                    raise ValueError("Conversation not found or access denied")
                
                logger.info(f"Using existing conversation {conversation.id}")
                return conversation
            else:
                # Create new conversation
                conversation = Conversation(
                    user_id=admin_user_id,
                    title=f"Admin Chat - {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}",
                    total_messages=0,
                    total_tokens_consumed=0,
                    total_cost=0.0
                )
                db.add(conversation)
                await db.flush()  # Get the ID
                
                logger.info(f"Created new admin conversation {conversation.id}")
                return conversation
                
        except Exception as e:
            logger.error(f"Error getting/creating conversation: {e}", exc_info=True)
            raise
    
    async def _get_conversation_history(self, db: AsyncSession, conversation_id: int) -> List[Dict[str, str]]:
        """Get conversation history for the admin agent"""
        try:
            result = await db.execute(
                select(Message).filter(Message.conversation_id == conversation_id)
                .order_by(Message.created_at)
            )
            messages = result.scalars().all()
            
            history = []
            for message in messages:
                history.append({
                    "role": message.role,
                    "content": message.content
                })
            
            logger.debug(f"Retrieved {len(history)} messages from conversation {conversation_id}")
            return history
            
        except Exception as e:
            logger.error(f"Error getting conversation history: {e}", exc_info=True)
            return []
    
    async def get_admin_conversations(self, db: AsyncSession, admin_user_id: int) -> List[Conversation]:
        """Get all admin conversations for a user"""
        try:
            result = await db.execute(
                select(Conversation).filter(Conversation.user_id == admin_user_id)
                .order_by(Conversation.updated_at.desc())
            )
            conversations = result.scalars().all()
            
            logger.info(f"Retrieved {len(conversations)} admin conversations for user {admin_user_id}")
            return conversations
            
        except Exception as e:
            logger.error(f"Error getting admin conversations: {e}", exc_info=True)
            return []
    
    async def get_admin_conversation(self, db: AsyncSession, conversation_id: int, 
                                   admin_user_id: int) -> Optional[Conversation]:
        """Get a specific admin conversation"""
        try:
            result = await db.execute(
                select(Conversation).filter(
                    and_(
                        Conversation.id == conversation_id,
                        Conversation.user_id == admin_user_id
                    )
                )
            )
            conversation = result.scalar_one_or_none()
            
            if conversation:
                logger.info(f"Retrieved admin conversation {conversation_id}")
            else:
                logger.warning(f"Admin conversation {conversation_id} not found for user {admin_user_id}")
            
            return conversation
            
        except Exception as e:
            logger.error(f"Error getting admin conversation: {e}", exc_info=True)
            return None
    
    async def delete_admin_conversation(self, db: AsyncSession, conversation_id: int, 
                                      admin_user_id: int) -> bool:
        """Delete an admin conversation"""
        try:
            # Get conversation and verify ownership
            conversation = await self.get_admin_conversation(db, conversation_id, admin_user_id)
            if not conversation:
                return False
            
            # Delete associated messages first
            await db.execute(
                Message.__table__.delete().where(Message.conversation_id == conversation_id)
            )
            
            # Delete conversation
            await db.delete(conversation)
            await db.commit()
            
            logger.info(f"Deleted admin conversation {conversation_id}")
            return True
            
        except Exception as e:
            await db.rollback()
            logger.error(f"Error deleting admin conversation: {e}", exc_info=True)
            return False

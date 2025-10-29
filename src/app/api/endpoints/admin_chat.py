from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.core.auth import get_current_user
from app.core.logging import get_logger
from app.models.chat import User
from app.schemas.chat import (
    ChatRequest, ChatResponse, Conversation, ConversationCreate, 
    ConversationWithAnalytics, ConversationAnalyticsInfo, UserTokenUsageSummary,
    ToolUsageInfo, ConversationSummary
)
from app.services.admin_chat_service import AdminChatService
from app.core.config import settings

# Get logger for admin chat endpoints
logger = get_logger(__name__)

router = APIRouter()
admin_chat_service = AdminChatService()


@router.post("/admin/chat", response_model=ChatResponse)
async def admin_chat(
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Send an admin chat message and get a response"""
    logger.info(f"Admin chat request received from user {current_user.id}: {chat_request.message[:50]}...")
    try:
        response = await admin_chat_service.process_admin_chat_message(db, current_user.id, chat_request)
        logger.info(f"Admin chat response generated successfully for user {current_user.id}")
        return response
    except ValueError as e:
        logger.warning(f"Validation error in admin chat request from user {current_user.id}: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"Error processing admin chat message for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error processing admin chat message: {str(e)}")


@router.post("/admin/conversations", response_model=Conversation)
async def create_admin_conversation(
    conversation: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new admin conversation"""
    logger.info(f"Creating new admin conversation for user {current_user.id} with title: {conversation.title}")
    try:
        # For admin conversations, we'll create them through the chat service
        # This endpoint is mainly for compatibility
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Use admin chat endpoint to create conversations")
    except Exception as e:
        logger.error(f"Error creating admin conversation for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error creating admin conversation: {str(e)}")


@router.get("/admin/conversations", response_model=List[Conversation])
async def get_admin_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all admin conversations for the current user"""
    logger.info(f"Retrieving admin conversations for user {current_user.id}")
    try:
        conversations = await admin_chat_service.get_admin_conversations(db, current_user.id)
        logger.info(f"Retrieved {len(conversations)} admin conversations for user {current_user.id}")
        return conversations
    except Exception as e:
        logger.error(f"Error retrieving admin conversations for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving admin conversations: {str(e)}")


@router.get("/admin/conversations/{conversation_id}", response_model=Conversation)
async def get_admin_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific admin conversation by ID"""
    logger.info(f"Retrieving admin conversation {conversation_id} for user {current_user.id}")
    try:
        conversation = await admin_chat_service.get_admin_conversation(db, conversation_id, current_user.id)
        if not conversation:
            logger.warning(f"Admin conversation {conversation_id} not found for user {current_user.id}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin conversation not found")
        logger.info(f"Admin conversation {conversation_id} retrieved successfully for user {current_user.id}")
        return conversation
    except HTTPException:
        logger.warning(f"HTTP exception raised for admin conversation {conversation_id} and user {current_user.id}")
        raise
    except Exception as e:
        logger.error(f"Error retrieving admin conversation {conversation_id} for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving admin conversation: {str(e)}")


@router.get("/admin/conversations/{conversation_id}/with-analytics", response_model=ConversationWithAnalytics)
async def get_admin_conversation_with_analytics(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific admin conversation with analytics"""
    logger.info(f"Retrieving admin conversation {conversation_id} with analytics for user {current_user.id}")
    try:
        conversation = await admin_chat_service.get_admin_conversation(db, conversation_id, current_user.id)
        if not conversation:
            logger.warning(f"Admin conversation {conversation_id} not found for user {current_user.id}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin conversation not found")
        
        # For now, return basic conversation with analytics
        # In a full implementation, you'd calculate analytics here
        conversation_with_analytics = ConversationWithAnalytics(
            id=conversation.id,
            user_id=conversation.user_id,
            title=conversation.title,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
            total_messages=conversation.total_messages,
            total_tokens_consumed=conversation.total_tokens_consumed,
            total_cost=conversation.total_cost,
            primary_model_used=conversation.primary_model_used,
            tools_used=conversation.tools_used,
            conversation_summary=conversation.conversation_summary,
            is_archived=conversation.is_archived,
            analytics=ConversationAnalyticsInfo(
                conversation_id=conversation.id,
                total_messages=conversation.total_messages,
                total_tokens=conversation.total_tokens_consumed,
                total_cost=conversation.total_cost,
                avg_response_time_ms=0,  # Calculate from messages
                tool_usage_count=len(conversation.tools_used) if conversation.tools_used else 0,
                error_rate=0.0,  # Calculate from messages
                user_satisfaction_score=None
            )
        )
        
        logger.info(f"Admin conversation {conversation_id} with analytics retrieved successfully for user {current_user.id}")
        return conversation_with_analytics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving admin conversation {conversation_id} with analytics for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving admin conversation with analytics: {str(e)}")


@router.get("/admin/conversations/{conversation_id}/analytics", response_model=ConversationAnalyticsInfo)
async def get_admin_conversation_analytics(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get analytics for a specific admin conversation"""
    logger.info(f"Retrieving analytics for admin conversation {conversation_id} for user {current_user.id}")
    try:
        conversation = await admin_chat_service.get_admin_conversation(db, conversation_id, current_user.id)
        if not conversation:
            logger.warning(f"Admin conversation {conversation_id} not found for user {current_user.id}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin conversation not found")
        
        # Calculate analytics from conversation data
        analytics = ConversationAnalyticsInfo(
            conversation_id=conversation.id,
            total_messages=conversation.total_messages,
            total_tokens=conversation.total_tokens_consumed,
            total_cost=conversation.total_cost,
            avg_response_time_ms=0,  # Calculate from messages
            tool_usage_count=len(conversation.tools_used) if conversation.tools_used else 0,
            error_rate=0.0,  # Calculate from messages
            user_satisfaction_score=None
        )
        
        logger.info(f"Analytics for admin conversation {conversation_id} retrieved successfully for user {current_user.id}")
        return analytics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving analytics for admin conversation {conversation_id} for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving admin conversation analytics: {str(e)}")


@router.get("/admin/usage/summary", response_model=UserTokenUsageSummary)
async def get_admin_usage_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get admin usage summary for the current user"""
    logger.info(f"Retrieving admin usage summary for user {current_user.id}")
    try:
        # For now, return basic usage summary
        # In a full implementation, you'd calculate this from token_usage table
        usage_summary = UserTokenUsageSummary(
            user_id=current_user.id,
            total_conversations=0,
            total_messages=0,
            total_tokens_consumed=0,
            total_cost=0.0,
            avg_tokens_per_message=0,
            avg_cost_per_message=0.0,
            most_used_model="gpt-4o",
            usage_by_model={},
            usage_by_day={},
            tool_usage_summary=[]
        )
        
        logger.info(f"Admin usage summary retrieved successfully for user {current_user.id}")
        return usage_summary
        
    except Exception as e:
        logger.error(f"Error retrieving admin usage summary for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving admin usage summary: {str(e)}")


@router.get("/admin/tools/usage", response_model=List[ToolUsageInfo])
async def get_admin_tool_usage_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get admin tool usage summary for the current user"""
    logger.info(f"Retrieving admin tool usage summary for user {current_user.id}")
    try:
        # For now, return basic tool usage summary
        # In a full implementation, you'd calculate this from message metadata
        tool_usage = [
            ToolUsageInfo(
                tool_name="admin_user_management",
                usage_count=0,
                success_rate=1.0,
                avg_response_time_ms=0,
                last_used=None
            ),
            ToolUsageInfo(
                tool_name="admin_system_analytics",
                usage_count=0,
                success_rate=1.0,
                avg_response_time_ms=0,
                last_used=None
            ),
            ToolUsageInfo(
                tool_name="admin_database_management",
                usage_count=0,
                success_rate=1.0,
                avg_response_time_ms=0,
                last_used=None
            ),
            ToolUsageInfo(
                tool_name="admin_security",
                usage_count=0,
                success_rate=1.0,
                avg_response_time_ms=0,
                last_used=None
            ),
            ToolUsageInfo(
                tool_name="admin_ecommerce",
                usage_count=0,
                success_rate=1.0,
                avg_response_time_ms=0,
                last_used=None
            )
        ]
        
        logger.info(f"Admin tool usage summary retrieved successfully for user {current_user.id}")
        return tool_usage
        
    except Exception as e:
        logger.error(f"Error retrieving admin tool usage summary for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving admin tool usage summary: {str(e)}")


@router.get("/admin/conversations/summary", response_model=List[ConversationSummary])
async def get_admin_conversations_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get summary of all admin conversations for the current user"""
    logger.info(f"Retrieving admin conversations summary for user {current_user.id}")
    try:
        conversations = await admin_chat_service.get_admin_conversations(db, current_user.id)
        
        summaries = []
        for conversation in conversations:
            summary = ConversationSummary(
                id=conversation.id,
                title=conversation.title,
                created_at=conversation.created_at,
                updated_at=conversation.updated_at,
                total_messages=conversation.total_messages,
                total_tokens_consumed=conversation.total_tokens_consumed,
                total_cost=conversation.total_cost,
                primary_model_used=conversation.primary_model_used,
                is_archived=conversation.is_archived
            )
            summaries.append(summary)
        
        logger.info(f"Admin conversations summary retrieved successfully for user {current_user.id}")
        return summaries
        
    except Exception as e:
        logger.error(f"Error retrieving admin conversations summary for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving admin conversations summary: {str(e)}")


@router.delete("/admin/conversations/{conversation_id}")
async def delete_admin_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete an admin conversation"""
    logger.info(f"Deleting admin conversation {conversation_id} for user {current_user.id}")
    try:
        success = await admin_chat_service.delete_admin_conversation(db, conversation_id, current_user.id)
        if not success:
            logger.warning(f"Admin conversation {conversation_id} not found or access denied for user {current_user.id}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin conversation not found or access denied")
        
        logger.info(f"Admin conversation {conversation_id} deleted successfully for user {current_user.id}")
        return {"message": "Admin conversation deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting admin conversation {conversation_id} for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error deleting admin conversation: {str(e)}")


@router.get("/admin/models/available")
async def get_admin_available_models():
    """Get available models for admin chat"""
    logger.info("Retrieving available models for admin chat")
    try:
        # Return the same models as regular chat for now
        # In the future, you might want to restrict certain models for admin use
        models = {
            "models": [
                {
                    "id": "gpt-4o",
                    "name": "GPT-4 Omni",
                    "provider": "openai",
                    "description": "Most capable GPT-4 model for complex tasks",
                    "max_tokens": 128000,
                    "supports_tools": True
                },
                {
                    "id": "gpt-4o-mini",
                    "name": "GPT-4 Omni Mini",
                    "provider": "openai",
                    "description": "Faster and more cost-effective GPT-4 model",
                    "max_tokens": 128000,
                    "supports_tools": True
                },
                {
                    "id": "claude-3-sonnet",
                    "name": "Claude 3 Sonnet",
                    "provider": "anthropic",
                    "description": "Balanced performance and speed",
                    "max_tokens": 200000,
                    "supports_tools": True
                },
                {
                    "id": "claude-3-haiku",
                    "name": "Claude 3 Haiku",
                    "provider": "anthropic",
                    "description": "Fastest and most cost-effective Claude model",
                    "max_tokens": 200000,
                    "supports_tools": True
                }
            ],
            "default_model": "gpt-4o"
        }
        
        logger.info("Available models for admin chat retrieved successfully")
        return models
        
    except Exception as e:
        logger.error(f"Error retrieving available models for admin chat: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving available models: {str(e)}")

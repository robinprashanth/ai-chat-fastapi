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
from app.services.chat_service import ChatService
from app.core.config import settings

# Get logger for chat endpoints
logger = get_logger(__name__)

router = APIRouter()
chat_service = ChatService()


@router.post("/chat", response_model=ChatResponse)
async def chat(
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Send a chat message and get a response"""
    logger.info(f"Chat request received from user {current_user.id}: {chat_request.message[:50]}...")
    try:
        response = await chat_service.process_chat_message(db, current_user.id, chat_request)
        logger.info(f"Chat response generated successfully for user {current_user.id}")
        return response
    except ValueError as e:
        logger.warning(f"Validation error in chat request from user {current_user.id}: {e}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        logger.error(f"Error processing chat message for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error processing chat message: {str(e)}")


@router.post("/conversations", response_model=Conversation)
async def create_conversation(
    conversation: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new conversation"""
    logger.info(f"Creating new conversation for user {current_user.id} with title: {conversation.title}")
    try:
        new_conversation = await chat_service.create_conversation(db, current_user.id, conversation)
        logger.info(f"Conversation created successfully with ID {new_conversation.id} for user {current_user.id}")
        return new_conversation
    except Exception as e:
        logger.error(f"Error creating conversation for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error creating conversation: {str(e)}")


@router.get("/conversations", response_model=List[Conversation])
async def get_user_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all conversations for the current user"""
    logger.info(f"Retrieving conversations for user {current_user.id}")
    try:
        conversations = await chat_service.get_user_conversations(db, current_user.id)
        logger.info(f"Retrieved {len(conversations)} conversations for user {current_user.id}")
        return conversations
    except Exception as e:
        logger.error(f"Error retrieving conversations for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving conversations: {str(e)}")


@router.get("/conversations/{conversation_id}", response_model=Conversation)
async def get_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific conversation by ID"""
    logger.info(f"Retrieving conversation {conversation_id} for user {current_user.id}")
    try:
        conversation = await chat_service.get_conversation(db, conversation_id, current_user.id)
        if not conversation:
            logger.warning(f"Conversation {conversation_id} not found for user {current_user.id}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
        logger.info(f"Conversation {conversation_id} retrieved successfully for user {current_user.id}")
        return conversation
    except HTTPException:
        logger.warning(f"HTTP exception raised for conversation {conversation_id} and user {current_user.id}")
        raise
    except Exception as e:
        logger.error(f"Error retrieving conversation {conversation_id} for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving conversation: {str(e)}")


@router.get("/conversations/{conversation_id}/with-analytics", response_model=ConversationWithAnalytics)
async def get_conversation_with_analytics(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a conversation with detailed analytics and metadata"""
    logger.info(f"Retrieving conversation {conversation_id} with analytics for user {current_user.id}")
    try:
        # Get conversation
        conversation = await chat_service.get_conversation(db, conversation_id, current_user.id)
        if not conversation:
            logger.warning(f"Conversation {conversation_id} not found for user {current_user.id}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
        
        # Get analytics
        analytics = await chat_service.get_conversation_analytics(db, conversation_id, current_user.id)
        
        # Get token usage summary
        logger.debug(f"Fetching token usage for conversation {conversation_id}")
        token_usage_result = await db.execute(
            "SELECT model_name, provider, SUM(input_tokens) as input_tokens, SUM(output_tokens) as output_tokens, "
            "SUM(total_tokens) as total_tokens, SUM(input_cost) as input_cost, SUM(output_cost) as output_cost, "
            "SUM(total_cost) as total_cost FROM token_usage WHERE conversation_id = :conv_id GROUP BY model_name, provider",
            {"conv_id": conversation_id}
        )
        token_usage_summary = []
        for row in token_usage_result:
            token_usage_summary.append({
                "model_name": row[0],
                "provider": row[1],
                "input_tokens": row[2],
                "output_tokens": row[3],
                "total_tokens": row[4],
                "input_cost": float(row[5]) if row[5] else 0.0,
                "output_cost": float(row[6]) if row[6] else 0.0,
                "total_cost": float(row[7]) if row[7] else 0.0
            })
        
        # Get tool usage summary
        tool_usage_result = await db.execute(
            "SELECT tool_calls FROM messages WHERE conversation_id = :conv_id AND tool_calls IS NOT NULL",
            {"conv_id": conversation_id}
        )
        tool_usage_summary = {}
        for row in tool_usage_result:
            if row[0]:
                for tool_call in row[0]:
                    tool_name = tool_call.get("function", {}).get("name")
                    if tool_name:
                        if tool_name not in tool_usage_summary:
                            tool_usage_summary[tool_name] = {"calls": 0, "success_rate": 1.0}
                        tool_usage_summary[tool_name]["calls"] += 1
        
        # Get cost breakdown
        cost_breakdown = {
            "total_cost": conversation.total_cost or 0.0,
            "by_model": {},
            "by_tool": {},
            "by_message_type": {}
        }
        
        # Cost by model
        for usage in token_usage_summary:
            model = usage["model_name"]
            if model not in cost_breakdown["by_model"]:
                cost_breakdown["by_model"][model] = 0.0
            cost_breakdown["by_model"][model] += usage["total_cost"]
        
        # Cost by tool (estimate based on tool usage)
        for tool_name, usage in tool_usage_summary.items():
            # Estimate tool cost (this could be enhanced with actual tool cost tracking)
            estimated_cost = usage["calls"] * 0.001  # $0.001 per tool call
            cost_breakdown["by_tool"][tool_name] = estimated_cost
        
        # Cost by message type
        message_cost_result = await db.execute(
            "SELECT role, SUM(cost) as total_cost FROM messages WHERE conversation_id = :conv_id AND cost IS NOT NULL GROUP BY role",
            {"conv_id": conversation_id}
        )
        for row in message_cost_result:
            role = row[0]
            cost = float(row[1]) if row[1] else 0.0
            cost_breakdown["by_message_type"][role] = cost
        
        # Create enhanced conversation response
        enhanced_conversation = ConversationWithAnalytics(
            **conversation.__dict__,
            analytics=analytics.__dict__ if analytics else None,
            token_usage_summary=token_usage_summary,
            tool_usage_summary=tool_usage_summary,
            cost_breakdown=cost_breakdown
        )
        
        logger.info(f"Conversation {conversation_id} with analytics retrieved successfully for user {current_user.id}")
        return enhanced_conversation
        
    except HTTPException:
        logger.warning(f"HTTP exception raised for conversation {conversation_id} with analytics and user {current_user.id}")
        raise
    except Exception as e:
        logger.error(f"Error retrieving conversation {conversation_id} with analytics for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving conversation with analytics: {str(e)}")


@router.get("/conversations/{conversation_id}/analytics", response_model=ConversationAnalyticsInfo)
async def get_conversation_analytics(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get detailed analytics for a specific conversation"""
    logger.info(f"Retrieving analytics for conversation {conversation_id} for user {current_user.id}")
    try:
        analytics = await chat_service.get_conversation_analytics(db, conversation_id, current_user.id)
        if not analytics:
            logger.warning(f"Analytics not found for conversation {conversation_id} for user {current_user.id}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analytics not found for this conversation")
        logger.info(f"Analytics retrieved successfully for conversation {conversation_id} for user {current_user.id}")
        return analytics
    except HTTPException:
        logger.warning(f"HTTP exception raised for conversation {conversation_id} analytics and user {current_user.id}")
        raise
    except Exception as e:
        logger.error(f"Error retrieving analytics for conversation {conversation_id} for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving analytics: {str(e)}")


@router.get("/usage/summary", response_model=UserTokenUsageSummary)
async def get_user_usage_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get comprehensive usage summary for the current user"""
    logger.info(f"Retrieving usage summary for user {current_user.id}")
    try:
        usage_summary = await chat_service.get_user_usage_summary(db, current_user.id)
        
        # Get usage by month
        monthly_usage_result = await db.execute(
            "SELECT DATE_TRUNC('month', created_at) as month, SUM(total_tokens) as tokens, SUM(total_cost) as cost "
            "FROM token_usage WHERE user_id = :user_id GROUP BY DATE_TRUNC('month', created_at) ORDER BY month DESC",
            {"user_id": current_user.id}
        )
        usage_by_month = {}
        for row in monthly_usage_result:
            month = row[0].strftime("%Y-%m")
            usage_by_month[month] = {
                "tokens": row[1] or 0,
                "cost": float(row[2]) if row[2] else 0.0
            }
        
        # Get usage by conversation
        conversation_usage_result = await db.execute(
            "SELECT c.id, c.title, c.total_tokens_consumed, c.total_cost, c.created_at "
            "FROM conversations c WHERE c.user_id = :user_id ORDER BY c.updated_at DESC",
            {"user_id": current_user.id}
        )
        usage_by_conversation = {}
        for row in conversation_usage_result:
            conv_id = str(row[0])
            usage_by_conversation[conv_id] = {
                "title": row[1],
                "tokens": row[2] or 0,
                "cost": float(row[3]) if row[3] else 0.0,
                "created_at": row[4].isoformat() if row[4] else None
            }
        
        logger.info(f"Usage summary retrieved successfully for user {current_user.id}")
        return UserTokenUsageSummary(
            user_id=current_user.id,
            total_tokens=usage_summary["total_tokens"],
            total_cost=usage_summary["total_cost"],
            usage_by_model=usage_summary["usage_by_model"],
            usage_by_month=usage_by_month,
            usage_by_conversation=usage_by_conversation
        )
        
    except Exception as e:
        logger.error(f"Error retrieving usage summary for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving usage summary: {str(e)}")


@router.get("/tools/usage", response_model=List[ToolUsageInfo])
async def get_tool_usage_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get summary of tool usage across all conversations"""
    logger.info(f"Retrieving tool usage summary for user {current_user.id}")
    try:
        tool_usage_result = await db.execute(
            "SELECT tool_calls FROM messages WHERE user_id = :user_id AND tool_calls IS NOT NULL",
            {"user_id": current_user.id}
        )
        
        tool_stats = {}
        for row in tool_usage_result:
            if row[0]:
                for tool_call in row[0]:
                    tool_name = tool_call.get("function", {}).get("name")
                    if tool_name:
                        if tool_name not in tool_stats:
                            tool_stats[tool_name] = {
                                "calls": 0,
                                "total_tokens": 0,
                                "total_cost": 0.0,
                                "last_used": None
                            }
                        tool_stats[tool_name]["calls"] += 1
        
        # Get token usage and cost for tool calls
        for tool_name in tool_stats:
            tool_token_result = await db.execute(
                "SELECT SUM(tokens_consumed) as tokens, SUM(cost) as cost, MAX(created_at) as last_used "
                "FROM messages WHERE user_id = :user_id AND tool_calls IS NOT NULL AND tool_calls::text LIKE :tool_pattern",
                {"user_id": current_user.id, "tool_pattern": f"%{tool_name}%"}
            )
            row = tool_token_result.first()
            if row:
                tool_stats[tool_name]["total_tokens"] = row[0] or 0
                tool_stats[tool_name]["total_cost"] = float(row[1]) if row[1] else 0.0
                tool_stats[tool_name]["last_used"] = row[2]
        
        # Convert to response format
        tool_usage_list = []
        for tool_name, stats in tool_stats.items():
            tool_usage_list.append(ToolUsageInfo(
                tool_name=tool_name,
                total_calls=stats["calls"],
                success_rate=1.0,  # Could be enhanced with actual success tracking
                average_response_time_ms=100.0,  # Could be enhanced with actual timing
                total_tokens_consumed=stats["total_tokens"],
                total_cost=stats["total_cost"],
                last_used=stats["last_used"]
            ))
        
        logger.info(f"Tool usage summary retrieved successfully for user {current_user.id}")
        return tool_usage_list
        
    except Exception as e:
        logger.error(f"Error retrieving tool usage for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving tool usage: {str(e)}")


@router.get("/conversations/summary", response_model=List[ConversationSummary])
async def get_conversations_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get summary information for all conversations"""
    logger.info(f"Retrieving conversations summary for user {current_user.id}")
    try:
        conversations = await chat_service.get_user_conversations(db, current_user.id)
        
        summary_list = []
        for conv in conversations:
            summary_list.append(ConversationSummary(
                id=conv.id,
                title=conv.title,
                created_at=conv.created_at,
                updated_at=conv.updated_at,
                total_messages=conv.total_messages or 0,
                total_tokens=conv.total_tokens_consumed or 0,
                total_cost=conv.total_cost or 0.0,
                primary_model=conv.primary_model_used,
                tools_used=conv.tools_used or [],
                summary=conv.conversation_summary
            ))
        
        logger.info(f"Conversations summary retrieved successfully for user {current_user.id}")
        return summary_list
        
    except Exception as e:
        logger.error(f"Error retrieving conversations summary for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving conversations summary: {str(e)}")


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a conversation and all its messages"""
    logger.info(f"Deleting conversation {conversation_id} for user {current_user.id}")
    try:
        success = await chat_service.delete_conversation(db, conversation_id, current_user.id)
        if not success:
            logger.warning(f"Conversation {conversation_id} not found for user {current_user.id}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
        logger.info(f"Conversation {conversation_id} deleted successfully for user {current_user.id}")
        return {"message": "Conversation deleted successfully"}
    except HTTPException:
        logger.warning(f"HTTP exception raised for conversation {conversation_id} deletion and user {current_user.id}")
        raise
    except Exception as e:
        logger.error(f"Error deleting conversation {conversation_id} for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error deleting conversation: {str(e)}")


@router.get("/models/available")
async def get_available_models():
    """Get list of available models with their capabilities and costs"""
    logger.info("Retrieving available models")
    try:
        return {
            "models": settings.available_models,
            "default_model": settings.default_model,
            "costs": {
                "openai": {
                    "gpt-4o": {"input": 0.005, "output": 0.015},
                    "gpt-4o-mini": {"input": 0.00015, "output": 0.0006}
                },
                "google": {
                    "gemini-1.5-pro": {"input": 0.00375, "output": 0.015},
                    "gemini-1.5-flash": {"input": 0.000075, "output": 0.0003}
                },
                "groq": {
                    "llama3-8b": {"input": 0.00005, "output": 0.00005},
                    "llama3-70b": {"input": 0.00059, "output": 0.00059}
                },
                "openrouter": {
                    "anthropic/claude-3.5-sonnet": {"input": 0.003, "output": 0.015},
                    "meta-llama/llama-3.1-8b-instruct": {"input": 0.0002, "output": 0.0002}
                }
            }
        }
    except Exception as e:
        logger.error(f"Error retrieving available models: {e}", exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error retrieving available models: {str(e)}")

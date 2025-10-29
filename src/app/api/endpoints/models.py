from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any
from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.chat import User, TokenUsage
from app.schemas.chat import ModelInfo, TokenUsageInfo, UserTokenUsageSummary
from app.llm import LLMProviderFactory
from sqlalchemy import select, func
from datetime import datetime, timedelta

router = APIRouter()


@router.get("/available", response_model=List[ModelInfo])
async def get_available_models():
    """Get list of available models with their configurations"""
    try:
        models = LLMProviderFactory.get_available_models()
        model_list = []
        
        for model_key, config in models.items():
            model_info = ModelInfo(
                model_key=model_key,
                provider=config["provider"],
                model=config["model"],
                max_tokens=config["max_tokens"],
                cost_per_1k_tokens=config["cost_per_1k_tokens"]
            )
            model_list.append(model_info)
        
        return model_list
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching models: {str(e)}")


@router.get("/default")
async def get_default_model():
    """Get the default model configuration"""
    try:
        default_model = LLMProviderFactory.get_default_model()
        models = LLMProviderFactory.get_available_models()
        
        if default_model in models:
            config = models[default_model]
            return {
                "default_model": default_model,
                "config": config
            }
        else:
            raise HTTPException(status_code=404, detail="Default model not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching default model: {str(e)}")


@router.get("/token-usage", response_model=List[TokenUsageInfo])
async def get_user_token_usage(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 100,
    offset: int = 0
):
    """Get token usage history for the current user"""
    try:
        result = await db.execute(
            select(TokenUsage)
            .filter(TokenUsage.user_id == current_user.id)
            .order_by(TokenUsage.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        
        token_usage_list = result.scalars().all()
        return token_usage_list
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching token usage: {str(e)}")


@router.get("/token-usage/summary", response_model=UserTokenUsageSummary)
async def get_user_token_usage_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    days: int = 30
):
    """Get token usage summary for the current user"""
    try:
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Get total usage in date range
        total_result = await db.execute(
            select(
                func.sum(TokenUsage.total_tokens).label("total_tokens"),
                func.sum(TokenUsage.total_cost).label("total_cost")
            )
            .filter(
                TokenUsage.user_id == current_user.id,
                TokenUsage.created_at >= start_date,
                TokenUsage.created_at <= end_date
            )
        )
        
        total_row = total_result.first()
        total_tokens = total_row.total_tokens or 0
        total_cost = total_row.total_cost or 0.0
        
        # Get usage by model
        model_result = await db.execute(
            select(
                TokenUsage.model_name,
                func.sum(TokenUsage.total_tokens).label("tokens"),
                func.sum(TokenUsage.total_cost).label("cost"),
                func.count().label("requests")
            )
            .filter(
                TokenUsage.user_id == current_user.id,
                TokenUsage.created_at >= start_date,
                TokenUsage.created_at <= end_date
            )
            .group_by(TokenUsage.model_name)
        )
        
        usage_by_model = {}
        for row in model_result:
            usage_by_model[row.model_name] = {
                "tokens": row.tokens,
                "cost": row.cost,
                "requests": row.requests
            }
        
        # Get usage by month
        month_result = await db.execute(
            select(
                func.date_trunc('month', TokenUsage.created_at).label("month"),
                func.sum(TokenUsage.total_tokens).label("tokens"),
                func.sum(TokenUsage.total_cost).label("cost")
            )
            .filter(
                TokenUsage.user_id == current_user.id,
                TokenUsage.created_at >= start_date,
                TokenUsage.created_at <= end_date
            )
            .group_by(func.date_trunc('month', TokenUsage.created_at))
            .order_by(func.date_trunc('month', TokenUsage.created_at))
        )
        
        usage_by_month = {}
        for row in month_result:
            month_key = row.month.strftime("%Y-%m")
            usage_by_month[month_key] = {
                "tokens": row.tokens,
                "cost": row.cost
            }
        
        return UserTokenUsageSummary(
            user_id=current_user.id,
            total_tokens=total_tokens,
            total_cost=total_cost,
            usage_by_model=usage_by_model,
            usage_by_month=usage_by_month
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching token usage summary: {str(e)}")


@router.get("/token-usage/conversation/{conversation_id}", response_model=List[TokenUsageInfo])
async def get_conversation_token_usage(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get token usage for a specific conversation"""
    try:
        result = await db.execute(
            select(TokenUsage)
            .filter(
                TokenUsage.user_id == current_user.id,
                TokenUsage.conversation_id == conversation_id
            )
            .order_by(TokenUsage.created_at.asc())
        )
        
        token_usage_list = result.scalars().all()
        return token_usage_list
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching conversation token usage: {str(e)}")

#!/usr/bin/env python3
"""
System Analytics Tool for Admin Operations
"""

import json
from typing import Dict, Any
from sqlalchemy import text, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta

from ..base_tool import BaseTool
from app.core.database import AsyncSessionLocal
from app.core.logging import get_logger

logger = get_logger("app.tools.admin.system_analytics")


class SystemAnalyticsTool(BaseTool):
    """Admin tool for system analytics and monitoring"""
    
    @property
    def name(self) -> str:
        return "admin_system_analytics"
    
    @property
    def description(self) -> str:
        return "Monitor system performance, usage statistics, and platform health for administrative purposes"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "get_system_overview",
                        "get_usage_statistics",
                        "get_performance_metrics",
                        "get_cost_analytics",
                        "get_model_usage",
                        "get_tool_usage",
                        "get_error_analytics",
                        "get_growth_metrics"
                    ],
                    "description": "The type of system analytics to perform"
                },
                "days": {
                    "type": "integer",
                    "description": "Number of days for time-based analytics",
                    "default": 30
                },
                "model_name": {
                    "type": "string",
                    "description": "Specific model name for filtering"
                },
                "tool_name": {
                    "type": "string",
                    "description": "Specific tool name for filtering"
                }
            },
            "required": ["action"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the system analytics operation"""
        logger.info(f"Executing system analytics operation: {arguments.get('action')}")
        
        try:
            import asyncio
            import concurrent.futures
            
            with concurrent.futures.ThreadPoolExecutor() as executor:
                def run_async():
                    new_loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(new_loop)
                    try:
                        return new_loop.run_until_complete(self._execute_async(arguments))
                    finally:
                        new_loop.close()
                
                future = executor.submit(run_async)
                return future.result()
        except Exception as e:
            logger.error(f"Error executing system analytics: {e}", exc_info=True)
            return f"Error executing system analytics: {str(e)}"
    
    async def _execute_async(self, arguments: Dict[str, Any]) -> str:
        """Execute the async system analytics operation"""
        action = arguments.get("action")
        
        try:
            async with AsyncSessionLocal() as session:
                if action == "get_system_overview":
                    return await self._get_system_overview(session, arguments)
                elif action == "get_usage_statistics":
                    return await self._get_usage_statistics(session, arguments)
                elif action == "get_performance_metrics":
                    return await self._get_performance_metrics(session, arguments)
                elif action == "get_cost_analytics":
                    return await self._get_cost_analytics(session, arguments)
                elif action == "get_model_usage":
                    return await self._get_model_usage(session, arguments)
                elif action == "get_tool_usage":
                    return await self._get_tool_usage(session, arguments)
                elif action == "get_error_analytics":
                    return await self._get_error_analytics(session, arguments)
                elif action == "get_growth_metrics":
                    return await self._get_growth_metrics(session, arguments)
                else:
                    return f"Unknown action: {action}"
        except Exception as e:
            logger.error(f"Database error in system analytics: {e}", exc_info=True)
            return f"Database error: {str(e)}"
    
    async def _get_system_overview(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get overall system overview and key metrics"""
        days = arguments.get("days", 30)
        
        # Get user statistics
        user_result = await session.execute(
            text("""
                SELECT 
                    COUNT(*) as total_users,
                    COUNT(CASE WHEN created_at >= NOW() - INTERVAL ':days days' THEN 1 END) as new_users,
                    COUNT(CASE WHEN c.id IS NOT NULL THEN 1 END) as total_customers,
                    COUNT(CASE WHEN s.id IS NOT NULL THEN 1 END) as total_sellers
                FROM users u
                LEFT JOIN customers c ON u.id = c.user_id
                LEFT JOIN sellers s ON u.id = s.user_id
            """),
            {"days": days}
        )
        user_stats = user_result.fetchone()
        
        # Get conversation statistics
        conv_result = await session.execute(
            text("""
                SELECT 
                    COUNT(*) as total_conversations,
                    COUNT(CASE WHEN created_at >= NOW() - INTERVAL ':days days' THEN 1 END) as new_conversations,
                    SUM(total_messages) as total_messages,
                    SUM(total_tokens_consumed) as total_tokens,
                    SUM(total_cost) as total_cost
                FROM conversations
            """),
            {"days": days}
        )
        conv_stats = conv_result.fetchone()
        
        # Get token usage statistics
        token_result = await session.execute(
            text("""
                SELECT 
                    COUNT(*) as total_requests,
                    COUNT(CASE WHEN created_at >= NOW() - INTERVAL ':days days' THEN 1 END) as recent_requests,
                    SUM(total_tokens) as total_tokens,
                    SUM(total_cost) as total_cost,
                    AVG(response_time_ms) as avg_response_time
                FROM token_usage
            """),
            {"days": days}
        )
        token_stats = token_result.fetchone()
        
        return json.dumps({
            "period_days": days,
            "user_statistics": {
                "total_users": user_stats[0] or 0,
                "new_users": user_stats[1] or 0,
                "total_customers": user_stats[2] or 0,
                "total_sellers": user_stats[3] or 0
            },
            "conversation_statistics": {
                "total_conversations": conv_stats[0] or 0,
                "new_conversations": conv_stats[1] or 0,
                "total_messages": conv_stats[2] or 0,
                "total_tokens": conv_stats[3] or 0,
                "total_cost": float(conv_stats[4]) if conv_stats[4] else 0
            },
            "token_usage_statistics": {
                "total_requests": token_stats[0] or 0,
                "recent_requests": token_stats[1] or 0,
                "total_tokens": token_stats[2] or 0,
                "total_cost": float(token_stats[3]) if token_stats[3] else 0,
                "avg_response_time_ms": float(token_stats[4]) if token_stats[4] else 0
            }
        }, indent=2)
    
    async def _get_usage_statistics(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get detailed usage statistics"""
        days = arguments.get("days", 30)
        
        # Get daily usage breakdown
        daily_result = await session.execute(
            text("""
                SELECT 
                    DATE(created_at) as date,
                    COUNT(*) as requests,
                    SUM(total_tokens) as tokens,
                    SUM(total_cost) as cost,
                    COUNT(DISTINCT user_id) as unique_users
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
                GROUP BY DATE(created_at)
                ORDER BY date DESC
            """),
            {"days": days}
        )
        
        daily_stats = daily_result.fetchall()
        
        # Get hourly usage pattern
        hourly_result = await session.execute(
            text("""
                SELECT 
                    EXTRACT(HOUR FROM created_at) as hour,
                    COUNT(*) as requests,
                    AVG(total_tokens) as avg_tokens
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
                GROUP BY EXTRACT(HOUR FROM created_at)
                ORDER BY hour
            """),
            {"days": days}
        )
        
        hourly_stats = hourly_result.fetchall()
        
        return json.dumps({
            "period_days": days,
            "daily_usage": [{
                "date": str(stat[0]),
                "requests": stat[1],
                "tokens": stat[2] or 0,
                "cost": float(stat[3]) if stat[3] else 0,
                "unique_users": stat[4]
            } for stat in daily_stats],
            "hourly_pattern": [{
                "hour": int(stat[0]),
                "requests": stat[1],
                "avg_tokens": float(stat[2]) if stat[2] else 0
            } for stat in hourly_stats]
        }, indent=2)
    
    async def _get_performance_metrics(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get system performance metrics"""
        days = arguments.get("days", 30)
        
        # Get response time statistics
        perf_result = await session.execute(
            text("""
                SELECT 
                    AVG(response_time_ms) as avg_response_time,
                    MIN(response_time_ms) as min_response_time,
                    MAX(response_time_ms) as max_response_time,
                    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY response_time_ms) as median_response_time,
                    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY response_time_ms) as p95_response_time,
                    COUNT(CASE WHEN success = false THEN 1 END) as failed_requests,
                    COUNT(*) as total_requests
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
            """),
            {"days": days}
        )
        
        perf_stats = perf_result.fetchone()
        
        # Get error rate by model
        error_result = await session.execute(
            text("""
                SELECT 
                    model_name,
                    COUNT(*) as total_requests,
                    COUNT(CASE WHEN success = false THEN 1 END) as failed_requests,
                    AVG(response_time_ms) as avg_response_time
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
                GROUP BY model_name
                ORDER BY total_requests DESC
            """),
            {"days": days}
        )
        
        error_stats = error_result.fetchall()
        
        return json.dumps({
            "period_days": days,
            "overall_performance": {
                "avg_response_time_ms": float(perf_stats[0]) if perf_stats[0] else 0,
                "min_response_time_ms": float(perf_stats[1]) if perf_stats[1] else 0,
                "max_response_time_ms": float(perf_stats[2]) if perf_stats[2] else 0,
                "median_response_time_ms": float(perf_stats[3]) if perf_stats[3] else 0,
                "p95_response_time_ms": float(perf_stats[4]) if perf_stats[4] else 0,
                "error_rate_percent": (perf_stats[5] / perf_stats[6] * 100) if perf_stats[6] > 0 else 0,
                "total_requests": perf_stats[6] or 0,
                "failed_requests": perf_stats[5] or 0
            },
            "model_performance": [{
                "model_name": stat[0],
                "total_requests": stat[1],
                "failed_requests": stat[2],
                "error_rate_percent": (stat[2] / stat[1] * 100) if stat[1] > 0 else 0,
                "avg_response_time_ms": float(stat[3]) if stat[3] else 0
            } for stat in error_stats]
        }, indent=2)
    
    async def _get_cost_analytics(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get cost analytics and breakdown"""
        days = arguments.get("days", 30)
        
        # Get overall cost statistics
        cost_result = await session.execute(
            text("""
                SELECT 
                    SUM(total_cost) as total_cost,
                    SUM(input_cost) as input_cost,
                    SUM(output_cost) as output_cost,
                    AVG(total_cost) as avg_cost_per_request,
                    COUNT(*) as total_requests
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
            """),
            {"days": days}
        )
        
        cost_stats = cost_result.fetchone()
        
        # Get cost breakdown by model
        model_cost_result = await session.execute(
            text("""
                SELECT 
                    model_name,
                    COUNT(*) as requests,
                    SUM(total_cost) as total_cost,
                    AVG(total_cost) as avg_cost_per_request,
                    SUM(total_tokens) as total_tokens
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
                GROUP BY model_name
                ORDER BY total_cost DESC
            """),
            {"days": days}
        )
        
        model_costs = model_cost_result.fetchall()
        
        # Get daily cost trend
        daily_cost_result = await session.execute(
            text("""
                SELECT 
                    DATE(created_at) as date,
                    SUM(total_cost) as daily_cost,
                    COUNT(*) as requests,
                    COUNT(DISTINCT user_id) as unique_users
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
                GROUP BY DATE(created_at)
                ORDER BY date DESC
            """),
            {"days": days}
        )
        
        daily_costs = daily_cost_result.fetchall()
        
        return json.dumps({
            "period_days": days,
            "overall_cost": {
                "total_cost": float(cost_stats[0]) if cost_stats[0] else 0,
                "input_cost": float(cost_stats[1]) if cost_stats[1] else 0,
                "output_cost": float(cost_stats[2]) if cost_stats[2] else 0,
                "avg_cost_per_request": float(cost_stats[3]) if cost_stats[3] else 0,
                "total_requests": cost_stats[4] or 0
            },
            "model_cost_breakdown": [{
                "model_name": cost[0],
                "requests": cost[1],
                "total_cost": float(cost[2]) if cost[2] else 0,
                "avg_cost_per_request": float(cost[3]) if cost[3] else 0,
                "total_tokens": cost[4] or 0
            } for cost in model_costs],
            "daily_cost_trend": [{
                "date": str(cost[0]),
                "daily_cost": float(cost[1]) if cost[1] else 0,
                "requests": cost[2],
                "unique_users": cost[3]
            } for cost in daily_costs]
        }, indent=2)
    
    async def _get_model_usage(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get model usage statistics"""
        days = arguments.get("days", 30)
        model_name = arguments.get("model_name")
        
        query = """
            SELECT 
                model_name,
                provider,
                COUNT(*) as total_requests,
                SUM(total_tokens) as total_tokens,
                SUM(total_cost) as total_cost,
                AVG(response_time_ms) as avg_response_time,
                COUNT(CASE WHEN success = false THEN 1 END) as failed_requests
            FROM token_usage 
            WHERE created_at >= NOW() - INTERVAL ':days days'
        """
        params = {"days": days}
        
        if model_name:
            query += " AND model_name = :model_name"
            params["model_name"] = model_name
        
        query += " GROUP BY model_name, provider ORDER BY total_requests DESC"
        
        result = await session.execute(text(query), params)
        model_stats = result.fetchall()
        
        return json.dumps([{
            "model_name": stat[0],
            "provider": stat[1],
            "total_requests": stat[2],
            "total_tokens": stat[3] or 0,
            "total_cost": float(stat[4]) if stat[4] else 0,
            "avg_response_time_ms": float(stat[5]) if stat[5] else 0,
            "failed_requests": stat[6],
            "success_rate_percent": ((stat[2] - stat[6]) / stat[2] * 100) if stat[2] > 0 else 0
        } for stat in model_stats], indent=2)
    
    async def _get_tool_usage(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get tool usage statistics"""
        days = arguments.get("days", 30)
        tool_name = arguments.get("tool_name")
        
        # Get tool usage from message metadata
        query = """
            SELECT 
                tool_name,
                COUNT(*) as usage_count,
                COUNT(DISTINCT conversation_id) as conversations_with_tool,
                COUNT(DISTINCT user_id) as users_using_tool
            FROM (
                SELECT 
                    m.conversation_id,
                    c.user_id,
                    jsonb_array_elements(m.tool_calls)->>'function'->>'name' as tool_name
                FROM messages m
                JOIN conversations c ON m.conversation_id = c.id
                WHERE m.tool_calls IS NOT NULL 
                AND m.created_at >= NOW() - INTERVAL ':days days'
            ) tool_usage
        """
        params = {"days": days}
        
        if tool_name:
            query += " WHERE tool_name = :tool_name"
            params["tool_name"] = tool_name
        
        query += " GROUP BY tool_name ORDER BY usage_count DESC"
        
        result = await session.execute(text(query), params)
        tool_stats = result.fetchall()
        
        return json.dumps([{
            "tool_name": stat[0],
            "usage_count": stat[1],
            "conversations_with_tool": stat[2],
            "users_using_tool": stat[3]
        } for stat in tool_stats], indent=2)
    
    async def _get_error_analytics(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get error analytics and troubleshooting data"""
        days = arguments.get("days", 30)
        
        # Get error statistics
        error_result = await session.execute(
            text("""
                SELECT 
                    COUNT(CASE WHEN success = false THEN 1 END) as total_errors,
                    COUNT(*) as total_requests,
                    COUNT(CASE WHEN error_details IS NOT NULL THEN 1 END) as detailed_errors
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
            """),
            {"days": days}
        )
        
        error_stats = error_result.fetchone()
        
        # Get error breakdown by model
        model_error_result = await session.execute(
            text("""
                SELECT 
                    model_name,
                    COUNT(CASE WHEN success = false THEN 1 END) as errors,
                    COUNT(*) as total_requests,
                    AVG(response_time_ms) as avg_response_time
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
                GROUP BY model_name
                HAVING COUNT(CASE WHEN success = false THEN 1 END) > 0
                ORDER BY errors DESC
            """),
            {"days": days}
        )
        
        model_errors = model_error_result.fetchall()
        
        # Get recent errors with details
        recent_errors_result = await session.execute(
            text("""
                SELECT 
                    model_name,
                    error_details,
                    created_at,
                    response_time_ms
                FROM token_usage 
                WHERE success = false 
                AND created_at >= NOW() - INTERVAL ':days days'
                ORDER BY created_at DESC
                LIMIT 20
            """),
            {"days": days}
        )
        
        recent_errors = recent_errors_result.fetchall()
        
        return json.dumps({
            "period_days": days,
            "error_summary": {
                "total_errors": error_stats[0] or 0,
                "total_requests": error_stats[1] or 0,
                "error_rate_percent": (error_stats[0] / error_stats[1] * 100) if error_stats[1] > 0 else 0,
                "detailed_errors": error_stats[2] or 0
            },
            "model_error_breakdown": [{
                "model_name": error[0],
                "errors": error[1],
                "total_requests": error[2],
                "error_rate_percent": (error[1] / error[2] * 100) if error[2] > 0 else 0,
                "avg_response_time_ms": float(error[3]) if error[3] else 0
            } for error in model_errors],
            "recent_errors": [{
                "model_name": error[0],
                "error_details": error[1],
                "created_at": error[2].isoformat() if error[2] else None,
                "response_time_ms": float(error[3]) if error[3] else 0
            } for error in recent_errors]
        }, indent=2)
    
    async def _get_growth_metrics(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get growth metrics and trends"""
        days = arguments.get("days", 30)
        
        # Get user growth
        user_growth_result = await session.execute(
            text("""
                SELECT 
                    DATE(created_at) as date,
                    COUNT(*) as new_users,
                    COUNT(CASE WHEN c.id IS NOT NULL THEN 1 END) as new_customers,
                    COUNT(CASE WHEN s.id IS NOT NULL THEN 1 END) as new_sellers
                FROM users u
                LEFT JOIN customers c ON u.id = c.user_id
                LEFT JOIN sellers s ON u.id = s.user_id
                WHERE created_at >= NOW() - INTERVAL ':days days'
                GROUP BY DATE(created_at)
                ORDER BY date DESC
            """),
            {"days": days}
        )
        
        user_growth = user_growth_result.fetchall()
        
        # Get usage growth
        usage_growth_result = await session.execute(
            text("""
                SELECT 
                    DATE(created_at) as date,
                    COUNT(*) as requests,
                    SUM(total_tokens) as tokens,
                    SUM(total_cost) as cost,
                    COUNT(DISTINCT user_id) as active_users
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
                GROUP BY DATE(created_at)
                ORDER BY date DESC
            """),
            {"days": days}
        )
        
        usage_growth = usage_growth_result.fetchall()
        
        return json.dumps({
            "period_days": days,
            "user_growth": [{
                "date": str(growth[0]),
                "new_users": growth[1],
                "new_customers": growth[2],
                "new_sellers": growth[3]
            } for growth in user_growth],
            "usage_growth": [{
                "date": str(growth[0]),
                "requests": growth[1],
                "tokens": growth[2] or 0,
                "cost": float(growth[3]) if growth[3] else 0,
                "active_users": growth[4]
            } for growth in usage_growth]
        }, indent=2)

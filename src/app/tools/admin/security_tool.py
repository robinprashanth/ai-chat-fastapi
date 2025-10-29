#!/usr/bin/env python3
"""
Security Tool for Admin Operations
"""

import json
from typing import Dict, Any
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ..base_tool import BaseTool
from app.core.database import AsyncSessionLocal
from app.core.logging import get_logger

logger = get_logger("app.tools.admin.security")


class SecurityTool(BaseTool):
    """Admin tool for security monitoring and analysis"""
    
    @property
    def name(self) -> str:
        return "admin_security"
    
    @property
    def description(self) -> str:
        return "Monitor security events, user sessions, and access patterns for administrative purposes"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "get_security_overview",
                        "get_user_sessions",
                        "get_failed_logins",
                        "get_access_patterns"
                    ],
                    "description": "The type of security operation to perform"
                },
                "days": {
                    "type": "integer",
                    "description": "Number of days for time-based analysis",
                    "default": 7
                }
            },
            "required": ["action"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the security operation"""
        logger.info(f"Executing security operation: {arguments.get('action')}")
        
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
            logger.error(f"Error executing security operation: {e}", exc_info=True)
            return f"Error executing security operation: {str(e)}"
    
    async def _execute_async(self, arguments: Dict[str, Any]) -> str:
        """Execute the async security operation"""
        action = arguments.get("action")
        
        try:
            async with AsyncSessionLocal() as session:
                if action == "get_security_overview":
                    return await self._get_security_overview(session, arguments)
                elif action == "get_user_sessions":
                    return await self._get_user_sessions(session, arguments)
                elif action == "get_failed_logins":
                    return await self._get_failed_logins(session, arguments)
                elif action == "get_access_patterns":
                    return await self._get_access_patterns(session, arguments)
                else:
                    return f"Unknown action: {action}"
        except Exception as e:
            logger.error(f"Database error in security operation: {e}", exc_info=True)
            return f"Database error: {str(e)}"
    
    async def _get_security_overview(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get security overview and statistics"""
        days = arguments.get("days", 7)
        
        # Get recent user activity
        activity_result = await session.execute(
            text("""
                SELECT 
                    COUNT(DISTINCT user_id) as active_users,
                    COUNT(*) as total_requests
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
            """),
            {"days": days}
        )
        activity_stats = activity_result.fetchone()
        
        # Get user creation stats
        user_result = await session.execute(
            text("""
                SELECT COUNT(*) as new_users
                FROM users 
                WHERE created_at >= NOW() - INTERVAL ':days days'
            """),
            {"days": days}
        )
        user_stats = user_result.fetchone()
        
        return json.dumps({
            "period_days": days,
            "security_overview": {
                "active_users": activity_stats[0] or 0,
                "total_requests": activity_stats[1] or 0,
                "new_users": user_stats[0] or 0
            }
        }, indent=2)
    
    async def _get_user_sessions(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get user session information"""
        days = arguments.get("days", 7)
        
        result = await session.execute(
            text("""
                SELECT 
                    user_id,
                    COUNT(*) as request_count,
                    MAX(created_at) as last_activity,
                    MIN(created_at) as first_activity
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
                GROUP BY user_id
                ORDER BY request_count DESC
                LIMIT 20
            """),
            {"days": days}
        )
        
        sessions = result.fetchall()
        return json.dumps([{
            "user_id": session[0],
            "request_count": session[1],
            "last_activity": session[2].isoformat() if session[2] else None,
            "first_activity": session[3].isoformat() if session[3] else None
        } for session in sessions], indent=2)
    
    async def _get_failed_logins(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get failed login attempts"""
        days = arguments.get("days", 7)
        
        result = await session.execute(
            text("""
                SELECT 
                    user_id,
                    COUNT(*) as failed_attempts,
                    MAX(created_at) as last_attempt
                FROM token_usage 
                WHERE success = false 
                AND created_at >= NOW() - INTERVAL ':days days'
                GROUP BY user_id
                ORDER BY failed_attempts DESC
                LIMIT 20
            """),
            {"days": days}
        )
        
        failed_logins = result.fetchall()
        return json.dumps([{
            "user_id": login[0],
            "failed_attempts": login[1],
            "last_attempt": login[2].isoformat() if login[2] else None
        } for login in failed_logins], indent=2)
    
    async def _get_access_patterns(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get access patterns and usage trends"""
        days = arguments.get("days", 7)
        
        # Get hourly access patterns
        hourly_result = await session.execute(
            text("""
                SELECT 
                    EXTRACT(HOUR FROM created_at) as hour,
                    COUNT(*) as requests,
                    COUNT(DISTINCT user_id) as unique_users
                FROM token_usage 
                WHERE created_at >= NOW() - INTERVAL ':days days'
                GROUP BY EXTRACT(HOUR FROM created_at)
                ORDER BY hour
            """),
            {"days": days}
        )
        
        hourly_patterns = hourly_result.fetchall()
        
        return json.dumps({
            "period_days": days,
            "hourly_access_patterns": [{
                "hour": int(pattern[0]),
                "requests": pattern[1],
                "unique_users": pattern[2]
            } for pattern in hourly_patterns]
        }, indent=2)

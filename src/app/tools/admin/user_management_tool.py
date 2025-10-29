#!/usr/bin/env python3
"""
User Management Tool for Admin Operations
"""

import json
from typing import Dict, Any, List
from sqlalchemy import text, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..base_tool import BaseTool
from app.core.database import AsyncSessionLocal
from app.core.logging import get_logger
from app.models.chat import User
from app.models.ecommerce import Customer, Seller, UserRole

logger = get_logger("app.tools.admin.user_management")


class UserManagementTool(BaseTool):
    """Admin tool for user management operations"""
    
    @property
    def name(self) -> str:
        return "admin_user_management"
    
    @property
    def description(self) -> str:
        return "Manage users, roles, and user accounts for administrative purposes"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "list_users",
                        "get_user_details",
                        "list_customers",
                        "list_sellers",
                        "get_user_analytics",
                        "search_users",
                        "get_user_activity"
                    ],
                    "description": "The type of user management operation to perform"
                },
                "user_id": {
                    "type": "integer",
                    "description": "User ID for user-specific operations"
                },
                "username": {
                    "type": "string",
                    "description": "Username for searching or filtering"
                },
                "email": {
                    "type": "string",
                    "description": "Email for searching or filtering"
                },
                "role": {
                    "type": "string",
                    "enum": ["customer", "seller", "admin"],
                    "description": "User role filter"
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of results to return",
                    "default": 20
                },
                "offset": {
                    "type": "integer",
                    "description": "Number of results to skip",
                    "default": 0
                }
            },
            "required": ["action"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the user management operation"""
        logger.info(f"Executing user management operation: {arguments.get('action')}")
        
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
            logger.error(f"Error executing user management operation: {e}", exc_info=True)
            return f"Error executing user management operation: {str(e)}"
    
    async def _execute_async(self, arguments: Dict[str, Any]) -> str:
        """Execute the async user management operation"""
        action = arguments.get("action")
        
        try:
            async with AsyncSessionLocal() as session:
                if action == "list_users":
                    return await self._list_users(session, arguments)
                elif action == "get_user_details":
                    return await self._get_user_details(session, arguments)
                elif action == "list_customers":
                    return await self._list_customers(session, arguments)
                elif action == "list_sellers":
                    return await self._list_sellers(session, arguments)
                elif action == "get_user_analytics":
                    return await self._get_user_analytics(session, arguments)
                elif action == "search_users":
                    return await self._search_users(session, arguments)
                elif action == "get_user_activity":
                    return await self._get_user_activity(session, arguments)
                else:
                    return f"Unknown action: {action}"
        except Exception as e:
            logger.error(f"Database error in user management: {e}", exc_info=True)
            return f"Database error: {str(e)}"
    
    async def _list_users(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """List all users with basic information"""
        limit = arguments.get("limit", 20)
        offset = arguments.get("offset", 0)
        
        result = await session.execute(
            text("""
                SELECT 
                    u.id, u.username, u.email, u.created_at,
                    CASE 
                        WHEN c.id IS NOT NULL THEN 'customer'
                        WHEN s.id IS NOT NULL THEN 'seller'
                        ELSE 'user'
                    END as role
                FROM users u
                LEFT JOIN customers c ON u.id = c.user_id
                LEFT JOIN sellers s ON u.id = s.user_id
                ORDER BY u.created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {"limit": limit, "offset": offset}
        )
        
        users = result.fetchall()
        return json.dumps([{
            "user_id": user[0],
            "username": user[1],
            "email": user[2],
            "created_at": user[3].isoformat() if user[3] else None,
            "role": user[4]
        } for user in users], indent=2)
    
    async def _get_user_details(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get detailed information about a specific user"""
        user_id = arguments.get("user_id")
        if not user_id:
            return "User ID is required for get_user_details"
        
        # Get user basic info
        user_result = await session.execute(
            text("""
                SELECT 
                    u.id, u.username, u.email, u.created_at,
                    CASE 
                        WHEN c.id IS NOT NULL THEN 'customer'
                        WHEN s.id IS NOT NULL THEN 'seller'
                        ELSE 'user'
                    END as role
                FROM users u
                LEFT JOIN customers c ON u.id = c.user_id
                LEFT JOIN sellers s ON u.id = s.user_id
                WHERE u.id = :user_id
            """),
            {"user_id": user_id}
        )
        
        user = user_result.fetchone()
        if not user:
            return f"User with ID {user_id} not found"
        
        # Get additional role-specific information
        role_info = {}
        if user[4] == "customer":
            customer_result = await session.execute(
                text("""
                    SELECT first_name, last_name, phone, date_of_birth, 
                           marketing_consent, created_at
                    FROM customers 
                    WHERE user_id = :user_id
                """),
                {"user_id": user_id}
            )
            customer = customer_result.fetchone()
            if customer:
                role_info = {
                    "first_name": customer[0],
                    "last_name": customer[1],
                    "phone": customer[2],
                    "date_of_birth": customer[3].isoformat() if customer[3] else None,
                    "marketing_consent": customer[4],
                    "customer_since": customer[5].isoformat() if customer[5] else None
                }
        
        elif user[4] == "seller":
            seller_result = await session.execute(
                text("""
                    SELECT business_name, business_email, business_phone,
                           is_verified, is_active, rating, total_sales,
                           total_orders, created_at
                    FROM sellers 
                    WHERE user_id = :user_id
                """),
                {"user_id": user_id}
            )
            seller = seller_result.fetchone()
            if seller:
                role_info = {
                    "business_name": seller[0],
                    "business_email": seller[1],
                    "business_phone": seller[2],
                    "is_verified": seller[3],
                    "is_active": seller[4],
                    "rating": float(seller[5]) if seller[5] else 0,
                    "total_sales": float(seller[6]) if seller[6] else 0,
                    "total_orders": seller[7],
                    "seller_since": seller[8].isoformat() if seller[8] else None
                }
        
        return json.dumps({
            "user_id": user[0],
            "username": user[1],
            "email": user[2],
            "created_at": user[3].isoformat() if user[3] else None,
            "role": user[4],
            "role_info": role_info
        }, indent=2)
    
    async def _list_customers(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """List all customers with detailed information"""
        limit = arguments.get("limit", 20)
        offset = arguments.get("offset", 0)
        
        result = await session.execute(
            text("""
                SELECT 
                    u.id, u.username, u.email, u.created_at,
                    c.first_name, c.last_name, c.phone, c.marketing_consent,
                    c.created_at as customer_since
                FROM users u
                JOIN customers c ON u.id = c.user_id
                ORDER BY c.created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {"limit": limit, "offset": offset}
        )
        
        customers = result.fetchall()
        return json.dumps([{
            "user_id": customer[0],
            "username": customer[1],
            "email": customer[2],
            "account_created": customer[3].isoformat() if customer[3] else None,
            "first_name": customer[4],
            "last_name": customer[5],
            "phone": customer[6],
            "marketing_consent": customer[7],
            "customer_since": customer[8].isoformat() if customer[8] else None
        } for customer in customers], indent=2)
    
    async def _list_sellers(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """List all sellers with detailed information"""
        limit = arguments.get("limit", 20)
        offset = arguments.get("offset", 0)
        
        result = await session.execute(
            text("""
                SELECT 
                    u.id, u.username, u.email, u.created_at,
                    s.business_name, s.business_email, s.business_phone,
                    s.is_verified, s.is_active, s.rating, s.total_sales,
                    s.total_orders, s.created_at as seller_since
                FROM users u
                JOIN sellers s ON u.id = s.user_id
                ORDER BY s.created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {"limit": limit, "offset": offset}
        )
        
        sellers = result.fetchall()
        return json.dumps([{
            "user_id": seller[0],
            "username": seller[1],
            "email": seller[2],
            "account_created": seller[3].isoformat() if seller[3] else None,
            "business_name": seller[4],
            "business_email": seller[5],
            "business_phone": seller[6],
            "is_verified": seller[7],
            "is_active": seller[8],
            "rating": float(seller[9]) if seller[9] else 0,
            "total_sales": float(seller[10]) if seller[10] else 0,
            "total_orders": seller[11],
            "seller_since": seller[12].isoformat() if seller[12] else None
        } for seller in sellers], indent=2)
    
    async def _get_user_analytics(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get user analytics and statistics"""
        result = await session.execute(
            text("""
                SELECT 
                    COUNT(*) as total_users,
                    COUNT(CASE WHEN c.id IS NOT NULL THEN 1 END) as total_customers,
                    COUNT(CASE WHEN s.id IS NOT NULL THEN 1 END) as total_sellers,
                    COUNT(CASE WHEN c.id IS NULL AND s.id IS NULL THEN 1 END) as basic_users,
                    AVG(CASE WHEN c.id IS NOT NULL THEN 
                        EXTRACT(EPOCH FROM (NOW() - c.created_at)) / 86400 
                    END) as avg_customer_age_days,
                    AVG(CASE WHEN s.id IS NOT NULL THEN 
                        EXTRACT(EPOCH FROM (NOW() - s.created_at)) / 86400 
                    END) as avg_seller_age_days
                FROM users u
                LEFT JOIN customers c ON u.id = c.user_id
                LEFT JOIN sellers s ON u.id = s.user_id
            """)
        )
        
        analytics = result.fetchone()
        return json.dumps({
            "total_users": analytics[0] or 0,
            "total_customers": analytics[1] or 0,
            "total_sellers": analytics[2] or 0,
            "basic_users": analytics[3] or 0,
            "avg_customer_age_days": float(analytics[4]) if analytics[4] else 0,
            "avg_seller_age_days": float(analytics[5]) if analytics[5] else 0
        }, indent=2)
    
    async def _search_users(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Search users by username, email, or role"""
        username = arguments.get("username", "")
        email = arguments.get("email", "")
        role = arguments.get("role", "")
        limit = arguments.get("limit", 20)
        
        query = """
            SELECT 
                u.id, u.username, u.email, u.created_at,
                CASE 
                    WHEN c.id IS NOT NULL THEN 'customer'
                    WHEN s.id IS NOT NULL THEN 'seller'
                    ELSE 'user'
                END as role
            FROM users u
            LEFT JOIN customers c ON u.id = c.user_id
            LEFT JOIN sellers s ON u.id = s.user_id
            WHERE 1=1
        """
        params = {"limit": limit}
        
        if username:
            query += " AND u.username ILIKE :username"
            params["username"] = f"%{username}%"
        
        if email:
            query += " AND u.email ILIKE :email"
            params["email"] = f"%{email}%"
        
        if role:
            if role == "customer":
                query += " AND c.id IS NOT NULL"
            elif role == "seller":
                query += " AND s.id IS NOT NULL"
            elif role == "user":
                query += " AND c.id IS NULL AND s.id IS NULL"
        
        query += " ORDER BY u.created_at DESC LIMIT :limit"
        
        result = await session.execute(text(query), params)
        users = result.fetchall()
        
        return json.dumps([{
            "user_id": user[0],
            "username": user[1],
            "email": user[2],
            "created_at": user[3].isoformat() if user[3] else None,
            "role": user[4]
        } for user in users], indent=2)
    
    async def _get_user_activity(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get user activity statistics"""
        user_id = arguments.get("user_id")
        if not user_id:
            return "User ID is required for get_user_activity"
        
        # Get conversation activity
        conv_result = await session.execute(
            text("""
                SELECT 
                    COUNT(*) as total_conversations,
                    SUM(total_messages) as total_messages,
                    SUM(total_tokens_consumed) as total_tokens,
                    SUM(total_cost) as total_cost,
                    MAX(updated_at) as last_activity
                FROM conversations 
                WHERE user_id = :user_id
            """),
            {"user_id": user_id}
        )
        
        conv_stats = conv_result.fetchone()
        
        # Get token usage
        token_result = await session.execute(
            text("""
                SELECT 
                    COUNT(*) as total_requests,
                    SUM(total_tokens) as total_tokens,
                    SUM(total_cost) as total_cost,
                    MAX(created_at) as last_request
                FROM token_usage 
                WHERE user_id = :user_id
            """),
            {"user_id": user_id}
        )
        
        token_stats = token_result.fetchone()
        
        return json.dumps({
            "user_id": user_id,
            "conversation_stats": {
                "total_conversations": conv_stats[0] or 0,
                "total_messages": conv_stats[1] or 0,
                "total_tokens": conv_stats[2] or 0,
                "total_cost": float(conv_stats[3]) if conv_stats[3] else 0,
                "last_activity": conv_stats[4].isoformat() if conv_stats[4] else None
            },
            "token_usage_stats": {
                "total_requests": token_stats[0] or 0,
                "total_tokens": token_stats[1] or 0,
                "total_cost": float(token_stats[2]) if token_stats[2] else 0,
                "last_request": token_stats[3].isoformat() if token_stats[3] else None
            }
        }, indent=2)

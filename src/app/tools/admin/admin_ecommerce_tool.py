#!/usr/bin/env python3
"""
Admin E-commerce Tool for Administrative Operations
"""

import json
from typing import Dict, Any
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ..base_tool import BaseTool
from app.core.database import AsyncSessionLocal
from app.core.logging import get_logger

logger = get_logger("app.tools.admin.admin_ecommerce")


class AdminEcommerceTool(BaseTool):
    """Admin tool for enhanced e-commerce analytics and management"""
    
    @property
    def name(self) -> str:
        return "admin_ecommerce"
    
    @property
    def description(self) -> str:
        return "Enhanced e-commerce analytics and management for administrative purposes"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "get_ecommerce_overview",
                        "get_seller_performance",
                        "get_customer_insights",
                        "get_inventory_alerts",
                        "get_revenue_analysis",
                        "get_product_performance",
                        "get_seller_info",
                        "get_seller_products",
                        "get_customer_info",
                        "get_customer_orders",
                        "get_product_info",
                        "get_order_details",
                        "get_order_history",
                        "get_customer_addresses",
                        "get_product_reviews",
                        "get_inventory_logs",
                        "get_coupon_info"
                    ],
                    "description": "The type of admin e-commerce operation to perform"
                },
                "days": {
                    "type": "integer",
                    "description": "Number of days for time-based analysis",
                    "default": 30
                },
                "seller_id": {
                    "type": "integer",
                    "description": "Specific seller ID for analysis"
                },
                "seller_name": {
                    "type": "string",
                    "description": "Business name of the seller (alternative to seller_id)"
                },
                "customer_id": {
                    "type": "integer",
                    "description": "Specific customer ID for analysis"
                },
                "customer_name": {
                    "type": "string",
                    "description": "Customer name (first_name or last_name) for search"
                },
                "product_id": {
                    "type": "integer",
                    "description": "Specific product ID for analysis"
                },
                "product_sku": {
                    "type": "string",
                    "description": "Product SKU for search"
                },
                "order_id": {
                    "type": "integer",
                    "description": "Specific order ID for analysis"
                },
                "order_number": {
                    "type": "string",
                    "description": "Order number for search"
                },
                "limit": {
                    "type": "integer",
                    "description": "Number of items to return (for pagination)",
                    "default": 50
                },
                "offset": {
                    "type": "integer",
                    "description": "Number of items to skip (for pagination)",
                    "default": 0
                }
            },
            "required": ["action"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the admin e-commerce operation"""
        logger.info(f"Executing admin e-commerce operation: {arguments.get('action')}")
        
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
            logger.error(f"Error executing admin e-commerce operation: {e}", exc_info=True)
            return f"Error executing admin e-commerce operation: {str(e)}"
    
    async def _execute_async(self, arguments: Dict[str, Any]) -> str:
        """Execute the async admin e-commerce operation"""
        action = arguments.get("action")
        
        try:
            async with AsyncSessionLocal() as session:
                if action == "get_ecommerce_overview":
                    return await self._get_ecommerce_overview(session, arguments)
                elif action == "get_seller_performance":
                    return await self._get_seller_performance(session, arguments)
                elif action == "get_customer_insights":
                    return await self._get_customer_insights(session, arguments)
                elif action == "get_inventory_alerts":
                    return await self._get_inventory_alerts(session, arguments)
                elif action == "get_revenue_analysis":
                    return await self._get_revenue_analysis(session, arguments)
                elif action == "get_product_performance":
                    return await self._get_product_performance(session, arguments)
                elif action == "get_seller_info":
                    return await self._get_seller_info(session, arguments)
                elif action == "get_seller_products":
                    return await self._get_seller_products(session, arguments)
                elif action == "get_customer_info":
                    return await self._get_customer_info(session, arguments)
                elif action == "get_customer_orders":
                    return await self._get_customer_orders(session, arguments)
                elif action == "get_product_info":
                    return await self._get_product_info(session, arguments)
                elif action == "get_order_details":
                    return await self._get_order_details(session, arguments)
                elif action == "get_order_history":
                    return await self._get_order_history(session, arguments)
                elif action == "get_customer_addresses":
                    return await self._get_customer_addresses(session, arguments)
                elif action == "get_product_reviews":
                    return await self._get_product_reviews(session, arguments)
                elif action == "get_inventory_logs":
                    return await self._get_inventory_logs(session, arguments)
                elif action == "get_coupon_info":
                    return await self._get_coupon_info(session, arguments)
                else:
                    return f"Unknown action: {action}"
        except Exception as e:
            logger.error(f"Database error in admin e-commerce: {e}", exc_info=True)
            return f"Database error: {str(e)}"
    
    async def _get_ecommerce_overview(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get comprehensive e-commerce overview"""
        days = arguments.get("days", 30)
        
        # Get overall statistics
        overview_result = await session.execute(
            text("""
                SELECT 
                    (SELECT COUNT(*) FROM products) as total_products,
                    (SELECT COUNT(*) FROM sellers) as total_sellers,
                    (SELECT COUNT(*) FROM customers) as total_customers,
                    COUNT(DISTINCT o.id) as total_orders,
                    SUM(o.total_amount) as total_revenue,
                    AVG(o.total_amount) as avg_order_value
                FROM orders o
                WHERE o.created_at >= NOW() - INTERVAL ':days days'
            """),
            {"days": days}
        )
        overview_stats = overview_result.fetchone()
        
        return json.dumps({
            "period_days": days,
            "ecommerce_overview": {
                "total_products": overview_stats[0] or 0,
                "total_sellers": overview_stats[1] or 0,
                "total_customers": overview_stats[2] or 0,
                "total_orders": overview_stats[3] or 0,
                "total_revenue": float(overview_stats[4]) if overview_stats[4] else 0,
                "avg_order_value": float(overview_stats[5]) if overview_stats[5] else 0
            }
        }, indent=2)
    
    async def _get_seller_performance(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get seller performance analytics"""
        days = arguments.get("days", 30)
        seller_id = arguments.get("seller_id")
        seller_name = arguments.get("seller_name")
        
        query = """
            SELECT 
                s.id,
                s.business_name,
                COUNT(DISTINCT p.id) as product_count,
                COUNT(DISTINCT o.id) as order_count,
                SUM(o.total_amount) as total_revenue,
                AVG(o.total_amount) as avg_order_value,
                s.rating,
                s.is_verified,
                s.is_active,
                s.total_sales
            FROM sellers s
            LEFT JOIN products p ON s.id = p.seller_id
            LEFT JOIN orders o ON s.id = o.seller_id AND o.created_at >= NOW() - INTERVAL ':days days'
        """
        params = {"days": days}
        
        if seller_id:
            query += " WHERE s.id = :seller_id"
            params["seller_id"] = seller_id
        elif seller_name:
            query += " WHERE LOWER(s.business_name) LIKE LOWER(:seller_name)"
            params["seller_name"] = f"%{seller_name}%"
        
        query += " GROUP BY s.id, s.business_name, s.rating, s.is_verified, s.is_active, s.total_sales ORDER BY total_revenue DESC"
        
        result = await session.execute(text(query), params)
        sellers = result.fetchall()
        
        return json.dumps([{
            "seller_id": seller[0],
            "business_name": seller[1],
            "product_count": seller[2] or 0,
            "order_count": seller[3] or 0,
            "total_revenue": float(seller[4]) if seller[4] else 0,
            "avg_order_value": float(seller[5]) if seller[5] else 0,
            "rating": float(seller[6]) if seller[6] else 0,
            "is_verified": seller[7],
            "is_active": seller[8],
            "total_sales": float(seller[9]) if seller[9] else 0
        } for seller in sellers], indent=2)
    
    async def _get_customer_insights(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get customer insights and behavior analysis"""
        days = arguments.get("days", 30)
        
        result = await session.execute(
            text("""
                SELECT 
                    c.id,
                    c.first_name,
                    c.last_name,
                    COUNT(DISTINCT o.id) as order_count,
                    SUM(o.total_amount) as total_spent,
                    AVG(o.total_amount) as avg_order_value,
                    MAX(o.created_at) as last_order_date
                FROM customers c
                LEFT JOIN orders o ON c.id = o.customer_id AND o.created_at >= NOW() - INTERVAL ':days days'
                GROUP BY c.id, c.first_name, c.last_name
                ORDER BY total_spent DESC
                LIMIT 20
            """),
            {"days": days}
        )
        
        customers = result.fetchall()
        return json.dumps([{
            "customer_id": customer[0],
            "first_name": customer[1],
            "last_name": customer[2],
            "order_count": customer[3] or 0,
            "total_spent": float(customer[4]) if customer[4] else 0,
            "avg_order_value": float(customer[5]) if customer[5] else 0,
            "last_order_date": customer[6].isoformat() if customer[6] else None
        } for customer in customers], indent=2)
    
    async def _get_inventory_alerts(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get inventory alerts and low stock warnings"""
        result = await session.execute(
            text("""
                SELECT 
                    p.id,
                    p.name,
                    p.sku,
                    p.stock_quantity,
                    p.min_stock_level,
                    s.business_name as seller_name,
                    c.name as category_name
                FROM products p
                LEFT JOIN sellers s ON p.seller_id = s.id
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.stock_quantity <= p.min_stock_level AND p.status = 'active'
                ORDER BY p.stock_quantity ASC
            """)
        )
        
        alerts = result.fetchall()
        return json.dumps([{
            "product_id": alert[0],
            "product_name": alert[1],
            "sku": alert[2],
            "stock_quantity": alert[3],
            "min_stock_level": alert[4],
            "seller_name": alert[5],
            "category_name": alert[6],
            "stock_status": "critical" if alert[3] == 0 else "low"
        } for alert in alerts], indent=2)
    
    async def _get_revenue_analysis(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get detailed revenue analysis"""
        days = arguments.get("days", 30)
        
        # Get daily revenue trend
        daily_result = await session.execute(
            text("""
                SELECT 
                    DATE(o.created_at) as date,
                    COUNT(DISTINCT o.id) as orders,
                    SUM(o.total_amount) as revenue,
                    COUNT(DISTINCT o.customer_id) as unique_customers
                FROM orders o
                WHERE o.created_at >= NOW() - INTERVAL ':days days'
                GROUP BY DATE(o.created_at)
                ORDER BY date DESC
            """),
            {"days": days}
        )
        
        daily_revenue = daily_result.fetchall()
        
        return json.dumps({
            "period_days": days,
            "daily_revenue": [{
                "date": str(revenue[0]),
                "orders": revenue[1],
                "revenue": float(revenue[2]) if revenue[2] else 0,
                "unique_customers": revenue[3]
            } for revenue in daily_revenue]
        }, indent=2)
    
    async def _get_product_performance(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get product performance analytics"""
        days = arguments.get("days", 30)
        
        result = await session.execute(
            text("""
                SELECT 
                    p.id,
                    p.name,
                    p.sku,
                    p.price,
                    p.stock_quantity,
                    p.view_count,
                    p.sold_count,
                    p.rating,
                    s.business_name as seller_name,
                    c.name as category_name
                FROM products p
                LEFT JOIN sellers s ON p.seller_id = s.id
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.status = 'active'
                ORDER BY p.sold_count DESC, p.rating DESC
                LIMIT 20
            """)
        )
        
        products = result.fetchall()
        return json.dumps([{
            "product_id": product[0],
            "product_name": product[1],
            "sku": product[2],
            "price": float(product[3]) if product[3] else 0,
            "stock_quantity": product[4],
            "view_count": product[5],
            "sold_count": product[6],
            "rating": float(product[7]) if product[7] else 0,
            "seller_name": product[8],
            "category_name": product[9]
        } for product in products], indent=2)
    
    async def _get_seller_info(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get detailed information about a specific seller"""
        seller_id = arguments.get("seller_id")
        seller_name = arguments.get("seller_name")
        
        if not seller_id and not seller_name:
            return json.dumps({"error": "Either seller_id or seller_name is required for get_seller_info action"}, indent=2)
        
        # Build the WHERE clause based on provided parameters
        where_clause = ""
        params = {}
        
        if seller_id:
            where_clause = "WHERE s.id = :seller_id"
            params["seller_id"] = seller_id
        elif seller_name:
            where_clause = "WHERE LOWER(s.business_name) LIKE LOWER(:seller_name)"
            params["seller_name"] = f"%{seller_name}%"
        
        # Get seller basic information
        seller_result = await session.execute(
            text(f"""
                SELECT 
                    s.id,
                    s.business_name,
                    s.business_description,
                    s.business_email,
                    s.business_phone,
                    s.tax_id,
                    s.business_license,
                    s.is_verified,
                    s.is_active,
                    s.rating,
                    s.total_sales,
                    s.total_orders,
                    s.commission_rate,
                    s.created_at,
                    s.updated_at,
                    COUNT(DISTINCT p.id) as total_products,
                    COUNT(DISTINCT o.id) as total_orders_count,
                    SUM(o.total_amount) as total_revenue,
                    AVG(o.total_amount) as avg_order_value
                FROM sellers s
                LEFT JOIN products p ON s.id = p.seller_id
                LEFT JOIN orders o ON s.id = o.seller_id
                {where_clause}
                GROUP BY s.id, s.business_name, s.business_description, s.business_email, 
                         s.business_phone, s.tax_id, s.business_license, s.is_verified, 
                         s.is_active, s.rating, s.total_sales, s.total_orders, 
                         s.commission_rate, s.created_at, s.updated_at
            """),
            params
        )
        
        seller_data = seller_result.fetchone()
        
        if not seller_data:
            search_term = seller_id if seller_id else seller_name
            return json.dumps({"error": f"Seller '{search_term}' not found"}, indent=2)
        
        # Get seller's recent activity
        activity_result = await session.execute(
            text(f"""
                SELECT 
                    'order' as activity_type,
                    o.id as activity_id,
                    o.total_amount as amount,
                    o.created_at as activity_date,
                    CAST(o.status AS VARCHAR) as status
                FROM orders o
                WHERE o.seller_id = :seller_id
                UNION ALL
                SELECT 
                    'product' as activity_type,
                    p.id as activity_id,
                    p.price as amount,
                    p.created_at as activity_date,
                    CAST(p.status AS VARCHAR) as status
                FROM products p
                WHERE p.seller_id = :seller_id
                ORDER BY activity_date DESC
                LIMIT 10
            """),
            {"seller_id": seller_data[0]}  # Use the actual seller ID from the query result
        )
        
        activities = activity_result.fetchall()
        
        return json.dumps({
            "seller_info": {
                "seller_id": seller_data[0],
                "business_name": seller_data[1],
                "business_description": seller_data[2],
                "business_email": seller_data[3],
                "business_phone": seller_data[4],
                "tax_id": seller_data[5],
                "business_license": seller_data[6],
                "is_verified": seller_data[7],
                "is_active": seller_data[8],
                "rating": float(seller_data[9]) if seller_data[9] else 0,
                "total_sales": float(seller_data[10]) if seller_data[10] else 0,
                "total_orders": seller_data[11] or 0,
                "commission_rate": float(seller_data[12]) if seller_data[12] else 0.15,
                "created_at": seller_data[13].isoformat() if seller_data[13] else None,
                "updated_at": seller_data[14].isoformat() if seller_data[14] else None,
                "total_products": seller_data[15] or 0,
                "total_orders_count": seller_data[16] or 0,
                "total_revenue": float(seller_data[17]) if seller_data[17] else 0,
                "avg_order_value": float(seller_data[18]) if seller_data[18] else 0
            },
            "recent_activities": [{
                "activity_type": activity[0],
                "activity_id": activity[1],
                "amount": float(activity[2]) if activity[2] else 0,
                "activity_date": activity[3].isoformat() if activity[3] else None,
                "status": activity[4]
            } for activity in activities]
        }, indent=2)
    
    async def _get_seller_products(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get all products listed by a specific seller"""
        seller_id = arguments.get("seller_id")
        seller_name = arguments.get("seller_name")
        limit = arguments.get("limit", 50)
        offset = arguments.get("offset", 0)
        
        if not seller_id and not seller_name:
            return json.dumps({"error": "Either seller_id or seller_name is required for get_seller_products action"}, indent=2)
        
        # If seller_name is provided, first get the seller_id
        actual_seller_id = seller_id
        if seller_name and not seller_id:
            seller_lookup_result = await session.execute(
                text("""
                    SELECT id FROM sellers 
                    WHERE LOWER(business_name) LIKE LOWER(:seller_name)
                    LIMIT 1
                """),
                {"seller_name": f"%{seller_name}%"}
            )
            seller_lookup = seller_lookup_result.fetchone()
            if not seller_lookup:
                return json.dumps({"error": f"Seller '{seller_name}' not found"}, indent=2)
            actual_seller_id = seller_lookup[0]
        
        # Get seller's products with detailed information
        products_result = await session.execute(
            text("""
                SELECT 
                    p.id,
                    p.name,
                    p.description,
                    p.sku,
                    p.price,
                    p.stock_quantity,
                    p.min_stock_level,
                    p.view_count,
                    p.sold_count,
                    p.rating,
                    p.status,
                    p.created_at,
                    p.updated_at,
                    c.name as category_name,
                    c.description as category_description
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.seller_id = :seller_id
                ORDER BY p.created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {"seller_id": actual_seller_id, "limit": limit, "offset": offset}
        )
        
        products = products_result.fetchall()
        
        # Get total count for pagination
        count_result = await session.execute(
            text("""
                SELECT COUNT(*) as total_count
                FROM products p
                WHERE p.seller_id = :seller_id
            """),
            {"seller_id": actual_seller_id}
        )
        
        total_count = count_result.fetchone()[0]
        
        # Get product performance summary
        summary_result = await session.execute(
            text("""
                SELECT 
                    COUNT(*) as total_products,
                    SUM(p.stock_quantity) as total_stock,
                    SUM(p.view_count) as total_views,
                    SUM(p.sold_count) as total_sold,
                    AVG(p.rating) as avg_rating,
                    SUM(p.price * p.sold_count) as total_revenue
                FROM products p
                WHERE p.seller_id = :seller_id AND p.status = 'active'
            """),
            {"seller_id": actual_seller_id}
        )
        
        summary = summary_result.fetchone()
        
        return json.dumps({
            "seller_id": actual_seller_id,
            "seller_name": seller_name if seller_name else None,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total_count": total_count,
                "has_more": (offset + limit) < total_count
            },
            "summary": {
                "total_products": summary[0] or 0,
                "total_stock": summary[1] or 0,
                "total_views": summary[2] or 0,
                "total_sold": summary[3] or 0,
                "avg_rating": float(summary[4]) if summary[4] else 0,
                "total_revenue": float(summary[5]) if summary[5] else 0
            },
            "products": [{
                "product_id": product[0],
                "name": product[1],
                "description": product[2],
                "sku": product[3],
                "price": float(product[4]) if product[4] else 0,
                "stock_quantity": product[5],
                "min_stock_level": product[6],
                "view_count": product[7],
                "sold_count": product[8],
                "rating": float(product[9]) if product[9] else 0,
                "status": product[10],
                "created_at": product[11].isoformat() if product[11] else None,
                "updated_at": product[12].isoformat() if product[12] else None,
                "category_name": product[13],
                "category_description": product[14],
                "stock_status": "out_of_stock" if product[5] == 0 else "low_stock" if product[5] <= product[6] else "in_stock"
            } for product in products]
        }, indent=2)
    
    async def _get_customer_info(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get detailed information about a specific customer"""
        customer_id = arguments.get("customer_id")
        customer_name = arguments.get("customer_name")
        
        if not customer_id and not customer_name:
            return json.dumps({"error": "Either customer_id or customer_name is required for get_customer_info action"}, indent=2)
        
        # Build the WHERE clause based on provided parameters
        where_clause = ""
        params = {}
        
        if customer_id:
            where_clause = "WHERE c.id = :customer_id"
            params["customer_id"] = customer_id
        elif customer_name:
            where_clause = "WHERE LOWER(c.first_name) LIKE LOWER(:customer_name) OR LOWER(c.last_name) LIKE LOWER(:customer_name)"
            params["customer_name"] = f"%{customer_name}%"
        
        # Get customer basic information
        customer_result = await session.execute(
            text(f"""
                SELECT 
                    c.id,
                    c.first_name,
                    c.last_name,
                    c.phone,
                    c.date_of_birth,
                    c.gender,
                    c.preferences,
                    c.marketing_consent,
                    c.created_at,
                    c.updated_at,
                    COUNT(DISTINCT o.id) as total_orders,
                    SUM(o.total_amount) as total_spent,
                    AVG(o.total_amount) as avg_order_value,
                    MAX(o.created_at) as last_order_date
                FROM customers c
                LEFT JOIN orders o ON c.id = o.customer_id
                {where_clause}
                GROUP BY c.id, c.first_name, c.last_name, c.phone, c.date_of_birth, 
                         c.gender, c.preferences, c.marketing_consent, c.created_at, c.updated_at
            """),
            params
        )
        
        customer_data = customer_result.fetchone()
        
        if not customer_data:
            search_term = customer_id if customer_id else customer_name
            return json.dumps({"error": f"Customer '{search_term}' not found"}, indent=2)
        
        return json.dumps({
            "customer_info": {
                "customer_id": customer_data[0],
                "first_name": customer_data[1],
                "last_name": customer_data[2],
                "phone": customer_data[3],
                "date_of_birth": customer_data[4].isoformat() if customer_data[4] else None,
                "gender": customer_data[5],
                "preferences": customer_data[6],
                "marketing_consent": customer_data[7],
                "created_at": customer_data[8].isoformat() if customer_data[8] else None,
                "updated_at": customer_data[9].isoformat() if customer_data[9] else None,
                "total_orders": customer_data[10] or 0,
                "total_spent": float(customer_data[11]) if customer_data[11] else 0,
                "avg_order_value": float(customer_data[12]) if customer_data[12] else 0,
                "last_order_date": customer_data[13].isoformat() if customer_data[13] else None
            }
        }, indent=2)
    
    async def _get_customer_orders(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get all orders for a specific customer"""
        customer_id = arguments.get("customer_id")
        customer_name = arguments.get("customer_name")
        limit = arguments.get("limit", 50)
        offset = arguments.get("offset", 0)
        
        if not customer_id and not customer_name:
            return json.dumps({"error": "Either customer_id or customer_name is required for get_customer_orders action"}, indent=2)
        
        # If customer_name is provided, first get the customer_id
        actual_customer_id = customer_id
        if customer_name and not customer_id:
            customer_lookup_result = await session.execute(
                text("""
                    SELECT id FROM customers 
                    WHERE LOWER(first_name) LIKE LOWER(:customer_name) OR LOWER(last_name) LIKE LOWER(:customer_name)
                    LIMIT 1
                """),
                {"customer_name": f"%{customer_name}%"}
            )
            customer_lookup = customer_lookup_result.fetchone()
            if not customer_lookup:
                return json.dumps({"error": f"Customer '{customer_name}' not found"}, indent=2)
            actual_customer_id = customer_lookup[0]
        
        # Get customer's orders with detailed information
        orders_result = await session.execute(
            text("""
                SELECT 
                    o.id,
                    o.order_number,
                    o.status,
                    o.payment_status,
                    o.total_amount,
                    o.subtotal,
                    o.tax_amount,
                    o.shipping_amount,
                    o.discount_amount,
                    o.payment_method,
                    o.shipping_method,
                    o.tracking_number,
                    o.customer_notes,
                    o.created_at,
                    o.updated_at,
                    s.business_name as seller_name,
                    COUNT(oi.id) as item_count
                FROM orders o
                LEFT JOIN sellers s ON o.seller_id = s.id
                LEFT JOIN order_items oi ON o.id = oi.order_id
                WHERE o.customer_id = :customer_id
                GROUP BY o.id, o.order_number, o.status, o.payment_status, o.total_amount,
                         o.subtotal, o.tax_amount, o.shipping_amount, o.discount_amount,
                         o.payment_method, o.shipping_method, o.tracking_number, o.customer_notes,
                         o.created_at, o.updated_at, s.business_name
                ORDER BY o.created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {"customer_id": actual_customer_id, "limit": limit, "offset": offset}
        )
        
        orders = orders_result.fetchall()
        
        # Get total count for pagination
        count_result = await session.execute(
            text("""
                SELECT COUNT(*) as total_count
                FROM orders o
                WHERE o.customer_id = :customer_id
            """),
            {"customer_id": actual_customer_id}
        )
        
        total_count = count_result.fetchone()[0]
        
        return json.dumps({
            "customer_id": actual_customer_id,
            "customer_name": customer_name if customer_name else None,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total_count": total_count,
                "has_more": (offset + limit) < total_count
            },
            "orders": [{
                "order_id": order[0],
                "order_number": order[1],
                "status": order[2],
                "payment_status": order[3],
                "total_amount": float(order[4]) if order[4] else 0,
                "subtotal": float(order[5]) if order[5] else 0,
                "tax_amount": float(order[6]) if order[6] else 0,
                "shipping_amount": float(order[7]) if order[7] else 0,
                "discount_amount": float(order[8]) if order[8] else 0,
                "payment_method": order[9],
                "shipping_method": order[10],
                "tracking_number": order[11],
                "customer_notes": order[12],
                "created_at": order[13].isoformat() if order[13] else None,
                "updated_at": order[14].isoformat() if order[14] else None,
                "seller_name": order[15],
                "item_count": order[16]
            } for order in orders]
        }, indent=2)
    
    async def _get_product_info(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get detailed information about a specific product"""
        product_id = arguments.get("product_id")
        product_sku = arguments.get("product_sku")
        
        if not product_id and not product_sku:
            return json.dumps({"error": "Either product_id or product_sku is required for get_product_info action"}, indent=2)
        
        # Build the WHERE clause based on provided parameters
        where_clause = ""
        params = {}
        
        if product_id:
            where_clause = "WHERE p.id = :product_id"
            params["product_id"] = product_id
        elif product_sku:
            where_clause = "WHERE p.sku = :product_sku"
            params["product_sku"] = product_sku
        
        # Get product basic information
        product_result = await session.execute(
            text(f"""
                SELECT 
                    p.id,
                    p.name,
                    p.description,
                    p.short_description,
                    p.sku,
                    p.barcode,
                    p.price,
                    p.compare_price,
                    p.cost_price,
                    p.stock_quantity,
                    p.min_stock_level,
                    p.max_stock_level,
                    p.is_track_inventory,
                    p.status,
                    p.is_featured,
                    p.is_bestseller,
                    p.is_new,
                    p.weight,
                    p.dimensions,
                    p.attributes,
                    p.meta_title,
                    p.meta_description,
                    p.meta_keywords,
                    p.slug,
                    p.view_count,
                    p.sold_count,
                    p.rating,
                    p.review_count,
                    p.created_at,
                    p.updated_at,
                    s.business_name as seller_name,
                    c.name as category_name,
                    c.description as category_description
                FROM products p
                LEFT JOIN sellers s ON p.seller_id = s.id
                LEFT JOIN categories c ON p.category_id = c.id
                {where_clause}
            """),
            params
        )
        
        product_data = product_result.fetchone()
        
        if not product_data:
            search_term = product_id if product_id else product_sku
            return json.dumps({"error": f"Product '{search_term}' not found"}, indent=2)
        
        # Get product images
        images_result = await session.execute(
            text("""
                SELECT 
                    id,
                    image_url,
                    alt_text,
                    is_primary,
                    sort_order
                FROM product_images
                WHERE product_id = :product_id
                ORDER BY is_primary DESC, sort_order ASC
            """),
            {"product_id": product_data[0]}
        )
        
        images = images_result.fetchall()
        
        # Get product variants
        variants_result = await session.execute(
            text("""
                SELECT 
                    id,
                    name,
                    sku,
                    price,
                    stock_quantity,
                    attributes
                FROM product_variants
                WHERE product_id = :product_id
                ORDER BY name ASC
            """),
            {"product_id": product_data[0]}
        )
        
        variants = variants_result.fetchall()
        
        return json.dumps({
            "product_info": {
                "product_id": product_data[0],
                "name": product_data[1],
                "description": product_data[2],
                "short_description": product_data[3],
                "sku": product_data[4],
                "barcode": product_data[5],
                "price": float(product_data[6]) if product_data[6] else 0,
                "compare_price": float(product_data[7]) if product_data[7] else 0,
                "cost_price": float(product_data[8]) if product_data[8] else 0,
                "stock_quantity": product_data[9],
                "min_stock_level": product_data[10],
                "max_stock_level": product_data[11],
                "is_track_inventory": product_data[12],
                "status": product_data[13],
                "is_featured": product_data[14],
                "is_bestseller": product_data[15],
                "is_new": product_data[16],
                "weight": float(product_data[17]) if product_data[17] else 0,
                "dimensions": product_data[18],
                "attributes": product_data[19],
                "meta_title": product_data[20],
                "meta_description": product_data[21],
                "meta_keywords": product_data[22],
                "slug": product_data[23],
                "view_count": product_data[24],
                "sold_count": product_data[25],
                "rating": float(product_data[26]) if product_data[26] else 0,
                "review_count": product_data[27],
                "created_at": product_data[28].isoformat() if product_data[28] else None,
                "updated_at": product_data[29].isoformat() if product_data[29] else None,
                "seller_name": product_data[30],
                "category_name": product_data[31],
                "category_description": product_data[32],
                "stock_status": "out_of_stock" if product_data[9] == 0 else "low_stock" if product_data[9] <= product_data[10] else "in_stock"
            },
            "images": [{
                "image_id": image[0],
                "image_url": image[1],
                "alt_text": image[2],
                "is_primary": image[3],
                "sort_order": image[4]
            } for image in images],
            "variants": [{
                "variant_id": variant[0],
                "name": variant[1],
                "sku": variant[2],
                "price": float(variant[3]) if variant[3] else 0,
                "stock_quantity": variant[4],
                "attributes": variant[5]
            } for variant in variants]
        }, indent=2)
    
    async def _get_order_details(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get detailed information about a specific order"""
        order_id = arguments.get("order_id")
        order_number = arguments.get("order_number")
        
        if not order_id and not order_number:
            return json.dumps({"error": "Either order_id or order_number is required for get_order_details action"}, indent=2)
        
        # Build the WHERE clause based on provided parameters
        where_clause = ""
        params = {}
        
        if order_id:
            where_clause = "WHERE o.id = :order_id"
            params["order_id"] = order_id
        elif order_number:
            where_clause = "WHERE o.order_number = :order_number"
            params["order_number"] = order_number
        
        # Get order basic information
        order_result = await session.execute(
            text(f"""
                SELECT 
                    o.id,
                    o.order_number,
                    o.status,
                    o.payment_status,
                    o.subtotal,
                    o.tax_amount,
                    o.shipping_amount,
                    o.discount_amount,
                    o.total_amount,
                    o.payment_method,
                    o.payment_transaction_id,
                    o.shipping_method,
                    o.tracking_number,
                    o.estimated_delivery,
                    o.actual_delivery,
                    o.customer_notes,
                    o.internal_notes,
                    o.created_at,
                    o.updated_at,
                    c.first_name as customer_first_name,
                    c.last_name as customer_last_name,
                    c.phone as customer_phone,
                    s.business_name as seller_name,
                    s.business_email as seller_email
                FROM orders o
                LEFT JOIN customers c ON o.customer_id = c.id
                LEFT JOIN sellers s ON o.seller_id = s.id
                {where_clause}
            """),
            params
        )
        
        order_data = order_result.fetchone()
        
        if not order_data:
            search_term = order_id if order_id else order_number
            return json.dumps({"error": f"Order '{search_term}' not found"}, indent=2)
        
        # Get order items
        items_result = await session.execute(
            text("""
                SELECT 
                    oi.id,
                    oi.product_name,
                    oi.sku,
                    oi.quantity,
                    oi.unit_price,
                    oi.total_price,
                    oi.attributes,
                    p.id as product_id,
                    pv.name as variant_name
                FROM order_items oi
                LEFT JOIN products p ON oi.product_id = p.id
                LEFT JOIN product_variants pv ON oi.variant_id = pv.id
                WHERE oi.order_id = :order_id
                ORDER BY oi.id ASC
            """),
            {"order_id": order_data[0]}
        )
        
        items = items_result.fetchall()
        
        return json.dumps({
            "order_info": {
                "order_id": order_data[0],
                "order_number": order_data[1],
                "status": order_data[2],
                "payment_status": order_data[3],
                "subtotal": float(order_data[4]) if order_data[4] else 0,
                "tax_amount": float(order_data[5]) if order_data[5] else 0,
                "shipping_amount": float(order_data[6]) if order_data[6] else 0,
                "discount_amount": float(order_data[7]) if order_data[7] else 0,
                "total_amount": float(order_data[8]) if order_data[8] else 0,
                "payment_method": order_data[9],
                "payment_transaction_id": order_data[10],
                "shipping_method": order_data[11],
                "tracking_number": order_data[12],
                "estimated_delivery": order_data[13].isoformat() if order_data[13] else None,
                "actual_delivery": order_data[14].isoformat() if order_data[14] else None,
                "customer_notes": order_data[15],
                "internal_notes": order_data[16],
                "created_at": order_data[17].isoformat() if order_data[17] else None,
                "updated_at": order_data[18].isoformat() if order_data[18] else None,
                "customer_first_name": order_data[19],
                "customer_last_name": order_data[20],
                "customer_phone": order_data[21],
                "seller_name": order_data[22],
                "seller_email": order_data[23]
            },
            "order_items": [{
                "item_id": item[0],
                "product_name": item[1],
                "sku": item[2],
                "quantity": item[3],
                "unit_price": float(item[4]) if item[4] else 0,
                "total_price": float(item[5]) if item[5] else 0,
                "attributes": item[6],
                "product_id": item[7],
                "variant_name": item[8]
            } for item in items]
        }, indent=2)
    
    async def _get_order_history(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get order history with filtering options"""
        days = arguments.get("days", 30)
        limit = arguments.get("limit", 50)
        offset = arguments.get("offset", 0)
        
        result = await session.execute(
            text("""
                SELECT 
                    o.id,
                    o.order_number,
                    o.status,
                    o.payment_status,
                    o.total_amount,
                    o.created_at,
                    o.updated_at,
                    c.first_name as customer_first_name,
                    c.last_name as customer_last_name,
                    s.business_name as seller_name,
                    COUNT(oi.id) as item_count
                FROM orders o
                LEFT JOIN customers c ON o.customer_id = c.id
                LEFT JOIN sellers s ON o.seller_id = s.id
                LEFT JOIN order_items oi ON o.id = oi.order_id
                WHERE o.created_at >= NOW() - INTERVAL ':days days'
                GROUP BY o.id, o.order_number, o.status, o.payment_status, o.total_amount,
                         o.created_at, o.updated_at, c.first_name, c.last_name, s.business_name
                ORDER BY o.created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {"days": days, "limit": limit, "offset": offset}
        )
        
        orders = result.fetchall()
        
        # Get total count for pagination
        count_result = await session.execute(
            text("""
                SELECT COUNT(*) as total_count
                FROM orders o
                WHERE o.created_at >= NOW() - INTERVAL ':days days'
            """),
            {"days": days}
        )
        
        total_count = count_result.fetchone()[0]
        
        return json.dumps({
            "period_days": days,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total_count": total_count,
                "has_more": (offset + limit) < total_count
            },
            "orders": [{
                "order_id": order[0],
                "order_number": order[1],
                "status": order[2],
                "payment_status": order[3],
                "total_amount": float(order[4]) if order[4] else 0,
                "created_at": order[5].isoformat() if order[5] else None,
                "updated_at": order[6].isoformat() if order[6] else None,
                "customer_first_name": order[7],
                "customer_last_name": order[8],
                "seller_name": order[9],
                "item_count": order[10]
            } for order in orders]
        }, indent=2)
    
    async def _get_customer_addresses(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get addresses for a specific customer"""
        customer_id = arguments.get("customer_id")
        customer_name = arguments.get("customer_name")
        
        if not customer_id and not customer_name:
            return json.dumps({"error": "Either customer_id or customer_name is required for get_customer_addresses action"}, indent=2)
        
        # If customer_name is provided, first get the customer_id
        actual_customer_id = customer_id
        if customer_name and not customer_id:
            customer_lookup_result = await session.execute(
                text("""
                    SELECT id FROM customers 
                    WHERE LOWER(first_name) LIKE LOWER(:customer_name) OR LOWER(last_name) LIKE LOWER(:customer_name)
                    LIMIT 1
                """),
                {"customer_name": f"%{customer_name}%"}
            )
            customer_lookup = customer_lookup_result.fetchone()
            if not customer_lookup:
                return json.dumps({"error": f"Customer '{customer_name}' not found"}, indent=2)
            actual_customer_id = customer_lookup[0]
        
        # Get customer's addresses
        addresses_result = await session.execute(
            text("""
                SELECT 
                    id,
                    address_type,
                    first_name,
                    last_name,
                    company,
                    address_line1,
                    address_line2,
                    city,
                    state,
                    postal_code,
                    country,
                    phone,
                    is_default,
                    is_active,
                    created_at,
                    updated_at
                FROM addresses
                WHERE customer_id = :customer_id
                ORDER BY is_default DESC, created_at DESC
            """),
            {"customer_id": actual_customer_id}
        )
        
        addresses = addresses_result.fetchall()
        
        return json.dumps({
            "customer_id": actual_customer_id,
            "customer_name": customer_name if customer_name else None,
            "addresses": [{
                "address_id": address[0],
                "address_type": address[1],
                "first_name": address[2],
                "last_name": address[3],
                "company": address[4],
                "address_line1": address[5],
                "address_line2": address[6],
                "city": address[7],
                "state": address[8],
                "postal_code": address[9],
                "country": address[10],
                "phone": address[11],
                "is_default": address[12],
                "is_active": address[13],
                "created_at": address[14].isoformat() if address[14] else None,
                "updated_at": address[15].isoformat() if address[15] else None
            } for address in addresses]
        }, indent=2)
    
    async def _get_product_reviews(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get reviews for a specific product"""
        product_id = arguments.get("product_id")
        product_sku = arguments.get("product_sku")
        limit = arguments.get("limit", 50)
        offset = arguments.get("offset", 0)
        
        if not product_id and not product_sku:
            return json.dumps({"error": "Either product_id or product_sku is required for get_product_reviews action"}, indent=2)
        
        # If product_sku is provided, first get the product_id
        actual_product_id = product_id
        if product_sku and not product_id:
            product_lookup_result = await session.execute(
                text("""
                    SELECT id FROM products 
                    WHERE sku = :product_sku
                    LIMIT 1
                """),
                {"product_sku": product_sku}
            )
            product_lookup = product_lookup_result.fetchone()
            if not product_lookup:
                return json.dumps({"error": f"Product with SKU '{product_sku}' not found"}, indent=2)
            actual_product_id = product_lookup[0]
        
        # Get product reviews
        reviews_result = await session.execute(
            text("""
                SELECT 
                    pr.id,
                    pr.rating,
                    pr.title,
                    pr.comment,
                    pr.is_verified_purchase,
                    pr.is_helpful,
                    pr.is_approved,
                    pr.created_at,
                    pr.updated_at,
                    c.first_name as customer_first_name,
                    c.last_name as customer_last_name,
                    o.order_number
                FROM product_reviews pr
                LEFT JOIN customers c ON pr.customer_id = c.id
                LEFT JOIN orders o ON pr.order_id = o.id
                WHERE pr.product_id = :product_id
                ORDER BY pr.created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {"product_id": actual_product_id, "limit": limit, "offset": offset}
        )
        
        reviews = reviews_result.fetchall()
        
        # Get total count for pagination
        count_result = await session.execute(
            text("""
                SELECT COUNT(*) as total_count
                FROM product_reviews pr
                WHERE pr.product_id = :product_id
            """),
            {"product_id": actual_product_id}
        )
        
        total_count = count_result.fetchone()[0]
        
        return json.dumps({
            "product_id": actual_product_id,
            "product_sku": product_sku if product_sku else None,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total_count": total_count,
                "has_more": (offset + limit) < total_count
            },
            "reviews": [{
                "review_id": review[0],
                "rating": review[1],
                "title": review[2],
                "comment": review[3],
                "is_verified_purchase": review[4],
                "is_helpful": review[5],
                "is_approved": review[6],
                "created_at": review[7].isoformat() if review[7] else None,
                "updated_at": review[8].isoformat() if review[8] else None,
                "customer_first_name": review[9],
                "customer_last_name": review[10],
                "order_number": review[11]
            } for review in reviews]
        }, indent=2)
    
    async def _get_inventory_logs(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get inventory movement logs"""
        days = arguments.get("days", 30)
        limit = arguments.get("limit", 50)
        offset = arguments.get("offset", 0)
        
        result = await session.execute(
            text("""
                SELECT 
                    il.id,
                    il.movement_type,
                    il.quantity,
                    il.previous_quantity,
                    il.new_quantity,
                    il.reference_type,
                    il.reference_id,
                    il.notes,
                    il.created_at,
                    p.name as product_name,
                    p.sku as product_sku,
                    pv.name as variant_name,
                    pv.sku as variant_sku
                FROM inventory_logs il
                LEFT JOIN products p ON il.product_id = p.id
                LEFT JOIN product_variants pv ON il.variant_id = pv.id
                WHERE il.created_at >= NOW() - INTERVAL ':days days'
                ORDER BY il.created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {"days": days, "limit": limit, "offset": offset}
        )
        
        logs = result.fetchall()
        
        # Get total count for pagination
        count_result = await session.execute(
            text("""
                SELECT COUNT(*) as total_count
                FROM inventory_logs il
                WHERE il.created_at >= NOW() - INTERVAL ':days days'
            """),
            {"days": days}
        )
        
        total_count = count_result.fetchone()[0]
        
        return json.dumps({
            "period_days": days,
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total_count": total_count,
                "has_more": (offset + limit) < total_count
            },
            "inventory_logs": [{
                "log_id": log[0],
                "movement_type": log[1],
                "quantity": log[2],
                "previous_quantity": log[3],
                "new_quantity": log[4],
                "reference_type": log[5],
                "reference_id": log[6],
                "notes": log[7],
                "created_at": log[8].isoformat() if log[8] else None,
                "product_name": log[9],
                "product_sku": log[10],
                "variant_name": log[11],
                "variant_sku": log[12]
            } for log in logs]
        }, indent=2)
    
    async def _get_coupon_info(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get coupon information and usage statistics"""
        limit = arguments.get("limit", 50)
        offset = arguments.get("offset", 0)
        
        result = await session.execute(
            text("""
                SELECT 
                    id,
                    code,
                    name,
                    description,
                    discount_type,
                    discount_value,
                    minimum_order_amount,
                    maximum_discount,
                    usage_limit,
                    used_count,
                    usage_limit_per_customer,
                    is_active,
                    valid_from,
                    valid_until,
                    created_at,
                    updated_at
                FROM coupons
                ORDER BY created_at DESC
                LIMIT :limit OFFSET :offset
            """),
            {"limit": limit, "offset": offset}
        )
        
        coupons = result.fetchall()
        
        # Get total count for pagination
        count_result = await session.execute(
            text("SELECT COUNT(*) as total_count FROM coupons")
        )
        
        total_count = count_result.fetchone()[0]
        
        return json.dumps({
            "pagination": {
                "limit": limit,
                "offset": offset,
                "total_count": total_count,
                "has_more": (offset + limit) < total_count
            },
            "coupons": [{
                "coupon_id": coupon[0],
                "code": coupon[1],
                "name": coupon[2],
                "description": coupon[3],
                "discount_type": coupon[4],
                "discount_value": float(coupon[5]) if coupon[5] else 0,
                "minimum_order_amount": float(coupon[6]) if coupon[6] else 0,
                "maximum_discount": float(coupon[7]) if coupon[7] else 0,
                "usage_limit": coupon[8],
                "used_count": coupon[9],
                "usage_limit_per_customer": coupon[10],
                "is_active": coupon[11],
                "valid_from": coupon[12].isoformat() if coupon[12] else None,
                "valid_until": coupon[13].isoformat() if coupon[13] else None,
                "created_at": coupon[14].isoformat() if coupon[14] else None,
                "updated_at": coupon[15].isoformat() if coupon[15] else None,
                "usage_percentage": (coupon[9] / coupon[8] * 100) if coupon[8] and coupon[8] > 0 else 0
            } for coupon in coupons]
        }, indent=2)

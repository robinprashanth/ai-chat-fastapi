#!/usr/bin/env python3
"""
E-commerce data analysis tool for AI agents
"""

import asyncio
import json
from typing import Dict, Any, List, Optional
from decimal import Decimal
from datetime import datetime, timedelta
from sqlalchemy import text, func, and_, or_
from sqlalchemy.orm import joinedload

from .base_tool import BaseTool
from app.core.database import AsyncSessionLocal
from app.core.logging import get_logger
from app.models.ecommerce import (
    Product, Seller, Customer, Order, OrderItem, ProductReview, 
    Category, ProductVariant, ProductImage, WishlistItem, CartItem,
    Coupon, Address, ProductStatus, OrderStatus, PaymentStatus
)

# Set up logger for e-commerce tool
logger = get_logger("app.tools.ecommerce")


class EcommerceTool(BaseTool):
    """E-commerce data analysis tool"""
    
    @property
    def name(self) -> str:
        return "ecommerce_analytics"
    
    @property
    def description(self) -> str:
        return "Analyze e-commerce data including products, sellers, customers, orders, and business metrics"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "get_product_details",
                        "get_seller_products", 
                        "get_customer_orders",
                        "get_order_details",
                        "get_product_reviews",
                        "get_category_products",
                        "get_inventory_status",
                        "get_sales_analytics",
                        "get_customer_analytics",
                        "get_seller_analytics",
                        "get_product_analytics",
                        "get_order_analytics",
                        "get_revenue_analytics",
                        "get_popular_products",
                        "get_low_stock_products",
                        "get_customer_wishlist",
                        "get_customer_cart",
                        "get_active_coupons",
                        "get_product_variants",
                        "get_product_images"
                    ],
                    "description": "The type of e-commerce data analysis to perform"
                },
                "product_id": {
                    "type": "integer",
                    "description": "Product ID for product-specific queries"
                },
                "seller_id": {
                    "type": "integer", 
                    "description": "Seller ID for seller-specific queries"
                },
                "customer_id": {
                    "type": "integer",
                    "description": "Customer ID for customer-specific queries"
                },
                "order_id": {
                    "type": "integer",
                    "description": "Order ID for order-specific queries"
                },
                "category_id": {
                    "type": "integer",
                    "description": "Category ID for category-specific queries"
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of results to return",
                    "default": 10
                },
                "status": {
                    "type": "string",
                    "enum": ["ACTIVE", "INACTIVE", "OUT_OF_STOCK", "DISCONTINUED"],
                    "description": "Product status filter"
                },
                "min_price": {
                    "type": "number",
                    "description": "Minimum price filter"
                },
                "max_price": {
                    "type": "number", 
                    "description": "Maximum price filter"
                },
                "rating_min": {
                    "type": "integer",
                    "description": "Minimum rating filter (1-5)"
                },
                "days": {
                    "type": "integer",
                    "description": "Number of days for time-based analytics"
                }
            },
            "required": ["action"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the e-commerce analysis"""
        logger.info(f"Starting e-commerce analysis execution with arguments: {arguments}")
        logger.debug(f"Current event loop: {asyncio.get_event_loop() if asyncio.get_event_loop_policy()._loop_factory else 'No event loop'}")
        
        try:
            # Always run in a separate thread to avoid event loop conflicts
            import concurrent.futures
            logger.debug("Creating ThreadPoolExecutor for async execution")
            
            with concurrent.futures.ThreadPoolExecutor() as executor:
                def run_async():
                    logger.debug("Creating new event loop in thread")
                    new_loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(new_loop)
                    try:
                        logger.debug("Running async execution in new event loop")
                        result = new_loop.run_until_complete(self._execute_async(arguments))
                        logger.debug("Async execution completed successfully")
                        return result
                    except Exception as e:
                        logger.error(f"Error in async execution: {e}", exc_info=True)
                        raise
                    finally:
                        logger.debug("Closing event loop")
                        new_loop.close()
                
                logger.debug("Submitting async task to thread pool")
                future = executor.submit(run_async)
                result = future.result()
                logger.info("E-commerce analysis execution completed successfully")
                return result
        except Exception as e:
            logger.error(f"Error executing e-commerce analysis: {e}", exc_info=True)
            return f"Error executing e-commerce analysis: {str(e)}"
    
    async def _execute_async(self, arguments: Dict[str, Any]) -> str:
        """Execute the async e-commerce analysis"""
        action = arguments.get("action")
        logger.info(f"Executing async e-commerce analysis for action: {action}")
        logger.debug(f"Full arguments: {arguments}")
        
        try:
            logger.debug("Creating database session")
            async with AsyncSessionLocal() as session:
                logger.debug("Database session created successfully")
                try:
                    logger.debug(f"Executing action: {action}")
                    
                    if action == "get_product_details":
                        result = await self._get_product_details(session, arguments)
                    elif action == "get_seller_products":
                        result = await self._get_seller_products(session, arguments)
                    elif action == "get_customer_orders":
                        result = await self._get_customer_orders(session, arguments)
                    elif action == "get_order_details":
                        result = await self._get_order_details(session, arguments)
                    elif action == "get_product_reviews":
                        result = await self._get_product_reviews(session, arguments)
                    elif action == "get_category_products":
                        result = await self._get_category_products(session, arguments)
                    elif action == "get_inventory_status":
                        result = await self._get_inventory_status(session, arguments)
                    elif action == "get_sales_analytics":
                        result = await self._get_sales_analytics(session, arguments)
                    elif action == "get_customer_analytics":
                        result = await self._get_customer_analytics(session, arguments)
                    elif action == "get_seller_analytics":
                        result = await self._get_seller_analytics(session, arguments)
                    elif action == "get_product_analytics":
                        result = await self._get_product_analytics(session, arguments)
                    elif action == "get_order_analytics":
                        result = await self._get_order_analytics(session, arguments)
                    elif action == "get_revenue_analytics":
                        result = await self._get_revenue_analytics(session, arguments)
                    elif action == "get_popular_products":
                        result = await self._get_popular_products(session, arguments)
                    elif action == "get_low_stock_products":
                        result = await self._get_low_stock_products(session, arguments)
                    elif action == "get_customer_wishlist":
                        result = await self._get_customer_wishlist(session, arguments)
                    elif action == "get_customer_cart":
                        result = await self._get_customer_cart(session, arguments)
                    elif action == "get_active_coupons":
                        result = await self._get_active_coupons(session, arguments)
                    elif action == "get_product_variants":
                        result = await self._get_product_variants(session, arguments)
                    elif action == "get_product_images":
                        result = await self._get_product_images(session, arguments)
                    else:
                        logger.warning(f"Unknown action: {action}")
                        return f"Unknown action: {action}"
                    
                    logger.info(f"Action {action} executed successfully")
                    logger.debug(f"Result length: {len(result) if result else 0}")
                    return result
                        
                except Exception as e:
                    logger.error(f"Database query error for action {action}: {e}", exc_info=True)
                    return f"Database query error: {str(e)}"
        except Exception as e:
            logger.error(f"Database connection error: {e}", exc_info=True)
            return f"Database connection error: {str(e)}"
    
    async def _get_product_details(self, session, arguments: Dict[str, Any]) -> str:
        """Get detailed product information"""
        product_id = arguments.get("product_id")
        if not product_id:
            return "Product ID is required for get_product_details"
        
        result = await session.execute(
            text("""
                SELECT 
                    p.id, p.name, p.description, p.sku, p.price, p.compare_price, 
                    p.stock_quantity, p.status, p.rating, p.review_count, p.view_count,
                    p.sold_count, p.is_featured, p.is_bestseller, p.is_new,
                    c.name as category_name, s.business_name as seller_name,
                    p.created_at, p.updated_at
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN sellers s ON p.seller_id = s.id
                WHERE p.id = :product_id
            """),
            {"product_id": product_id}
        )
        
        product = result.fetchone()
        if not product:
            return f"Product with ID {product_id} not found"
        
        return json.dumps({
            "product_id": product[0],
            "name": product[1],
            "description": product[2],
            "sku": product[3],
            "price": float(product[4]) if product[4] else None,
            "compare_price": float(product[5]) if product[5] else None,
            "stock_quantity": product[6],
            "status": product[7],
            "rating": float(product[8]) if product[8] else 0,
            "review_count": product[9],
            "view_count": product[10],
            "sold_count": product[11],
            "is_featured": product[12],
            "is_bestseller": product[13],
            "is_new": product[14],
            "category_name": product[15],
            "seller_name": product[16],
            "created_at": product[17].isoformat() if product[17] else None,
            "updated_at": product[18].isoformat() if product[18] else None
        }, indent=2)
    
    async def _get_seller_products(self, session, arguments: Dict[str, Any]) -> str:
        """Get all products for a specific seller"""
        seller_id = arguments.get("seller_id")
        limit = arguments.get("limit", 10)
        
        if not seller_id:
            return "Seller ID is required for get_seller_products"
        
        result = await session.execute(
            text("""
                SELECT 
                    p.id, p.name, p.sku, p.price, p.stock_quantity, p.status,
                    p.rating, p.review_count, p.sold_count, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.seller_id = :seller_id
                ORDER BY p.created_at DESC
                LIMIT :limit
            """),
            {"seller_id": seller_id, "limit": limit}
        )
        
        products = result.fetchall()
        return json.dumps([{
            "product_id": p[0],
            "name": p[1],
            "sku": p[2],
            "price": float(p[3]) if p[3] else None,
            "stock_quantity": p[4],
            "status": p[5],
            "rating": float(p[6]) if p[6] else 0,
            "review_count": p[7],
            "sold_count": p[8],
            "category_name": p[9]
        } for p in products], indent=2)
    
    async def _get_customer_orders(self, session, arguments: Dict[str, Any]) -> str:
        """Get all orders for a specific customer"""
        customer_id = arguments.get("customer_id")
        limit = arguments.get("limit", 10)
        
        if not customer_id:
            return "Customer ID is required for get_customer_orders"
        
        result = await session.execute(
            text("""
                SELECT 
                    o.id, o.order_number, o.status, o.payment_status, 
                    o.total_amount, o.created_at, s.business_name as seller_name
                FROM orders o
                LEFT JOIN sellers s ON o.seller_id = s.id
                WHERE o.customer_id = :customer_id
                ORDER BY o.created_at DESC
                LIMIT :limit
            """),
            {"customer_id": customer_id, "limit": limit}
        )
        
        orders = result.fetchall()
        return json.dumps([{
            "order_id": o[0],
            "order_number": o[1],
            "status": o[2],
            "payment_status": o[3],
            "total_amount": float(o[4]) if o[4] else None,
            "created_at": o[5].isoformat() if o[5] else None,
            "seller_name": o[6]
        } for o in orders], indent=2)
    
    async def _get_order_details(self, session, arguments: Dict[str, Any]) -> str:
        """Get detailed order information including items"""
        order_id = arguments.get("order_id")
        
        if not order_id:
            return "Order ID is required for get_order_details"
        
        # Get order details
        order_result = await session.execute(
            text("""
                SELECT 
                    o.id, o.order_number, o.status, o.payment_status,
                    o.subtotal, o.tax_amount, o.shipping_amount, o.discount_amount, o.total_amount,
                    o.payment_method, o.shipping_method, o.created_at,
                    c.first_name, c.last_name, s.business_name
                FROM orders o
                LEFT JOIN customers c ON o.customer_id = c.id
                LEFT JOIN sellers s ON o.seller_id = s.id
                WHERE o.id = :order_id
            """),
            {"order_id": order_id}
        )
        
        order = order_result.fetchone()
        if not order:
            return f"Order with ID {order_id} not found"
        
        # Get order items
        items_result = await session.execute(
            text("""
                SELECT 
                    oi.id, oi.product_name, oi.sku, oi.quantity, 
                    oi.unit_price, oi.total_price, oi.attributes
                FROM order_items oi
                WHERE oi.order_id = :order_id
            """),
            {"order_id": order_id}
        )
        
        items = items_result.fetchall()
        
        return json.dumps({
            "order": {
                "order_id": order[0],
                "order_number": order[1],
                "status": order[2],
                "payment_status": order[3],
                "subtotal": float(order[4]) if order[4] else None,
                "tax_amount": float(order[5]) if order[5] else None,
                "shipping_amount": float(order[6]) if order[6] else None,
                "discount_amount": float(order[7]) if order[7] else None,
                "total_amount": float(order[8]) if order[8] else None,
                "payment_method": order[9],
                "shipping_method": order[10],
                "created_at": order[11].isoformat() if order[11] else None,
                "customer_name": f"{order[12]} {order[13]}" if order[12] and order[13] else None,
                "seller_name": order[14]
            },
            "items": [{
                "item_id": item[0],
                "product_name": item[1],
                "sku": item[2],
                "quantity": item[3],
                "unit_price": float(item[4]) if item[4] else None,
                "total_price": float(item[5]) if item[5] else None,
                "attributes": item[6]
            } for item in items]
        }, indent=2)
    
    async def _get_product_reviews(self, session, arguments: Dict[str, Any]) -> str:
        """Get reviews for a specific product"""
        product_id = arguments.get("product_id")
        limit = arguments.get("limit", 10)
        
        if not product_id:
            return "Product ID is required for get_product_reviews"
        
        result = await session.execute(
            text("""
                SELECT 
                    pr.id, pr.rating, pr.title, pr.comment, pr.is_verified_purchase,
                    pr.is_helpful, pr.created_at, c.first_name, c.last_name
                FROM product_reviews pr
                LEFT JOIN customers c ON pr.customer_id = c.id
                WHERE pr.product_id = :product_id AND pr.is_approved = true
                ORDER BY pr.created_at DESC
                LIMIT :limit
            """),
            {"product_id": product_id, "limit": limit}
        )
        
        reviews = result.fetchall()
        return json.dumps([{
            "review_id": r[0],
            "rating": r[1],
            "title": r[2],
            "comment": r[3],
            "is_verified_purchase": r[4],
            "is_helpful": r[5],
            "created_at": r[6].isoformat() if r[6] else None,
            "customer_name": f"{r[7]} {r[8]}" if r[7] and r[8] else "Anonymous"
        } for r in reviews], indent=2)
    
    async def _get_category_products(self, session, arguments: Dict[str, Any]) -> str:
        """Get products in a specific category"""
        category_id = arguments.get("category_id")
        limit = arguments.get("limit", 10)
        status = arguments.get("status")
        
        if not category_id:
            return "Category ID is required for get_category_products"
        
        query = """
            SELECT 
                p.id, p.name, p.sku, p.price, p.stock_quantity, p.status,
                p.rating, p.review_count, p.sold_count, s.business_name as seller_name
            FROM products p
            LEFT JOIN sellers s ON p.seller_id = s.id
            WHERE p.category_id = :category_id
        """
        params = {"category_id": category_id, "limit": limit}
        
        if status:
            query += " AND p.status = :status"
            params["status"] = status
        
        query += " ORDER BY p.created_at DESC LIMIT :limit"
        
        result = await session.execute(text(query), params)
        products = result.fetchall()
        
        return json.dumps([{
            "product_id": p[0],
            "name": p[1],
            "sku": p[2],
            "price": float(p[3]) if p[3] else None,
            "stock_quantity": p[4],
            "status": p[5],
            "rating": float(p[6]) if p[6] else 0,
            "review_count": p[7],
            "sold_count": p[8],
            "seller_name": p[9]
        } for p in products], indent=2)
    
    async def _get_inventory_status(self, session, arguments: Dict[str, Any]) -> str:
        """Get inventory status for all products"""
        limit = arguments.get("limit", 20)
        
        result = await session.execute(
            text("""
                SELECT 
                    p.id, p.name, p.sku, p.stock_quantity, p.min_stock_level,
                    p.status, c.name as category_name, s.business_name as seller_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN sellers s ON p.seller_id = s.id
                ORDER BY p.stock_quantity ASC
                LIMIT :limit
            """),
            {"limit": limit}
        )
        
        products = result.fetchall()
        return json.dumps([{
            "product_id": p[0],
            "name": p[1],
            "sku": p[2],
            "stock_quantity": p[3],
            "min_stock_level": p[4],
            "status": p[5],
            "category_name": p[6],
            "seller_name": p[7],
            "low_stock": p[3] <= p[4] if p[4] else False
        } for p in products], indent=2)
    
    async def _get_sales_analytics(self, session, arguments: Dict[str, Any]) -> str:
        """Get sales analytics"""
        days = arguments.get("days", 30)
        
        result = await session.execute(
            text(f"""
                SELECT
                    COUNT(*) as total_orders,
                    SUM(total_amount) as total_revenue,
                    AVG(total_amount) as avg_order_value,
                    COUNT(DISTINCT customer_id) as unique_customers
                FROM orders 
                WHERE created_at >= NOW() - INTERVAL '{days} days'
            """)
        )
        
        analytics = result.fetchone()
        return json.dumps({
            "period_days": days,
            "total_orders": analytics[0] or 0,
            "total_revenue": float(analytics[1]) if analytics[1] else 0,
            "avg_order_value": float(analytics[2]) if analytics[2] else 0,
            "unique_customers": analytics[3] or 0
        }, indent=2)
    
    async def _get_customer_analytics(self, session, arguments: Dict[str, Any]) -> str:
        """Get customer analytics"""
        logger.info("Starting customer analytics query")
        
        try:
            logger.debug("Executing customer analytics SQL query")
            result = await session.execute(
                text("""
                    SELECT 
                        COUNT(*) as total_customers,
                        COUNT(DISTINCT c.id) as customers_with_orders,
                        AVG(o.total_amount) as avg_customer_spend
                    FROM customers c
                    LEFT JOIN orders o ON c.id = o.customer_id
                """)
            )
            logger.debug("Customer analytics SQL query executed successfully")
            
            analytics = result.fetchone()
            logger.debug(f"Customer analytics results: {analytics}")
            
            result_data = {
                "total_customers": analytics[0] or 0,
                "customers_with_orders": analytics[1] or 0,
                "avg_customer_spend": float(analytics[2]) if analytics[2] else 0
            }
            
            logger.info("Customer analytics query completed successfully")
            return json.dumps(result_data, indent=2)
            
        except Exception as e:
            logger.error(f"Error in customer analytics query: {e}", exc_info=True)
            raise
    
    async def _get_seller_analytics(self, session, arguments: Dict[str, Any]) -> str:
        """Get seller analytics"""
        result = await session.execute(
            text("""
                SELECT 
                    COUNT(*) as total_sellers,
                    COUNT(CASE WHEN is_verified = true THEN 1 END) as verified_sellers,
                    COUNT(CASE WHEN is_active = true THEN 1 END) as active_sellers,
                    AVG(rating) as avg_seller_rating,
                    SUM(total_sales) as total_seller_sales
                FROM sellers
            """)
        )
        
        analytics = result.fetchone()
        return json.dumps({
            "total_sellers": analytics[0] or 0,
            "verified_sellers": analytics[1] or 0,
            "active_sellers": analytics[2] or 0,
            "avg_seller_rating": float(analytics[3]) if analytics[3] else 0,
            "total_seller_sales": float(analytics[4]) if analytics[4] else 0
        }, indent=2)
    
    async def _get_product_analytics(self, session, arguments: Dict[str, Any]) -> str:
        """Get product analytics"""
        logger.info("Starting product analytics query")
        logger.debug(f"Session object: {session}")
        logger.debug(f"Session bind: {session.bind}")
        
        try:
            logger.debug("Executing product analytics SQL query")
            result = await session.execute(
                text("""
                    SELECT
                        COUNT(*) as total_products,
                        COUNT(CASE WHEN status = 'ACTIVE' THEN 1 END) as active_products,
                        COUNT(CASE WHEN stock_quantity = 0 THEN 1 END) as out_of_stock_products,
                        COUNT(CASE WHEN is_featured = true THEN 1 END) as featured_products,
                        AVG(price) as avg_product_price,
                        AVG(rating) as avg_product_rating
                    FROM products
                """)
            )
            logger.debug("SQL query executed successfully")
            
            logger.debug("Fetching query results")
            analytics = result.fetchone()
            logger.debug(f"Query results: {analytics}")
            
            if analytics is None:
                logger.warning("No results returned from product analytics query")
                return json.dumps({
                    "total_products": 0,
                    "active_products": 0,
                    "out_of_stock_products": 0,
                    "featured_products": 0,
                    "avg_product_price": 0,
                    "avg_product_rating": 0
                }, indent=2)
            
            logger.debug("Processing analytics results")
            result_data = {
                "total_products": analytics[0] or 0,
                "active_products": analytics[1] or 0,
                "out_of_stock_products": analytics[2] or 0,
                "featured_products": analytics[3] or 0,
                "avg_product_price": float(analytics[4]) if analytics[4] else 0,
                "avg_product_rating": float(analytics[5]) if analytics[5] else 0
            }
            
            logger.info("Product analytics query completed successfully")
            logger.debug(f"Final result: {result_data}")
            
            return json.dumps(result_data, indent=2)
            
        except Exception as e:
            logger.error(f"Error in product analytics query: {e}", exc_info=True)
            logger.error(f"Session state: {session.is_active if hasattr(session, 'is_active') else 'Unknown'}")
            raise
    
    async def _get_order_analytics(self, session, arguments: Dict[str, Any]) -> str:
        """Get order analytics"""
        logger.info("Starting order analytics query")
        
        try:
            logger.debug("Executing order analytics SQL query")
            result = await session.execute(
                text("""
                    SELECT
                        COUNT(*) as total_orders,
                        COUNT(CASE WHEN status = 'PENDING' THEN 1 END) as pending_orders,
                        COUNT(CASE WHEN status = 'DELIVERED' THEN 1 END) as delivered_orders,
                        COUNT(CASE WHEN payment_status = 'PAID' THEN 1 END) as paid_orders,
                        AVG(total_amount) as avg_order_value,
                        SUM(total_amount) as total_revenue
                    FROM orders
                """)
            )
            logger.debug("Order analytics SQL query executed successfully")
            
            analytics = result.fetchone()
            logger.debug(f"Order analytics results: {analytics}")
            
            result_data = {
                "total_orders": analytics[0] or 0,
                "pending_orders": analytics[1] or 0,
                "delivered_orders": analytics[2] or 0,
                "paid_orders": analytics[3] or 0,
                "avg_order_value": float(analytics[4]) if analytics[4] else 0,
                "total_revenue": float(analytics[5]) if analytics[5] else 0
            }
            
            logger.info("Order analytics query completed successfully")
            return json.dumps(result_data, indent=2)
            
        except Exception as e:
            logger.error(f"Error in order analytics query: {e}", exc_info=True)
            raise
    
    async def _get_revenue_analytics(self, session, arguments: Dict[str, Any]) -> str:
        """Get revenue analytics"""
        days = arguments.get("days", 30)
        
        result = await session.execute(
            text(f"""
                SELECT
                    DATE(created_at) as date,
                    COUNT(*) as orders,
                    SUM(total_amount) as revenue
                FROM orders 
                WHERE created_at >= NOW() - INTERVAL '{days} days'
                GROUP BY DATE(created_at)
                ORDER BY date DESC
            """)
        )
        
        analytics = result.fetchall()
        return json.dumps([{
            "date": str(a[0]),
            "orders": a[1],
            "revenue": float(a[2]) if a[2] else 0
        } for a in analytics], indent=2)
    
    async def _get_popular_products(self, session, arguments: Dict[str, Any]) -> str:
        """Get popular products based on views, sales, and ratings"""
        limit = arguments.get("limit", 10)
        
        result = await session.execute(
            text("""
                SELECT
                    p.id, p.name, p.sku, p.price, p.view_count, p.sold_count,
                    p.rating, p.review_count, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.status = 'ACTIVE'
                ORDER BY (p.view_count + p.sold_count * 10 + p.rating * 100) DESC
                LIMIT :limit
            """),
            {"limit": limit}
        )
        
        products = result.fetchall()
        return json.dumps([{
            "product_id": p[0],
            "name": p[1],
            "sku": p[2],
            "price": float(p[3]) if p[3] else None,
            "view_count": p[4],
            "sold_count": p[5],
            "rating": float(p[6]) if p[6] else 0,
            "review_count": p[7],
            "category_name": p[8]
        } for p in products], indent=2)
    
    async def _get_low_stock_products(self, session, arguments: Dict[str, Any]) -> str:
        """Get products with low stock"""
        limit = arguments.get("limit", 10)
        
        result = await session.execute(
            text("""
                SELECT
                    p.id, p.name, p.sku, p.stock_quantity, p.min_stock_level,
                    c.name as category_name, s.business_name as seller_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN sellers s ON p.seller_id = s.id
                WHERE p.stock_quantity <= p.min_stock_level AND p.status = 'ACTIVE'
                ORDER BY p.stock_quantity ASC
                LIMIT :limit
            """),
            {"limit": limit}
        )
        
        products = result.fetchall()
        return json.dumps([{
            "product_id": p[0],
            "name": p[1],
            "sku": p[2],
            "stock_quantity": p[3],
            "min_stock_level": p[4],
            "category_name": p[5],
            "seller_name": p[6]
        } for p in products], indent=2)
    
    async def _get_customer_wishlist(self, session, arguments: Dict[str, Any]) -> str:
        """Get customer wishlist items"""
        customer_id = arguments.get("customer_id")
        limit = arguments.get("limit", 10)
        
        if not customer_id:
            return "Customer ID is required for get_customer_wishlist"
        
        result = await session.execute(
            text("""
                SELECT 
                    p.id, p.name, p.sku, p.price, p.rating, p.review_count,
                    wi.created_at as added_date
                FROM wishlist_items wi
                JOIN products p ON wi.product_id = p.id
                WHERE wi.customer_id = :customer_id
                ORDER BY wi.created_at DESC
                LIMIT :limit
            """),
            {"customer_id": customer_id, "limit": limit}
        )
        
        items = result.fetchall()
        return json.dumps([{
            "product_id": item[0],
            "name": item[1],
            "sku": item[2],
            "price": float(item[3]) if item[3] else None,
            "rating": float(item[4]) if item[4] else 0,
            "review_count": item[5],
            "added_date": item[6].isoformat() if item[6] else None
        } for item in items], indent=2)
    
    async def _get_customer_cart(self, session, arguments: Dict[str, Any]) -> str:
        """Get customer cart items"""
        customer_id = arguments.get("customer_id")
        limit = arguments.get("limit", 10)
        
        if not customer_id:
            return "Customer ID is required for get_customer_cart"
        
        result = await session.execute(
            text("""
                SELECT 
                    p.id, p.name, p.sku, p.price, ci.quantity,
                    pv.name as variant_name, ci.added_at
                FROM cart_items ci
                JOIN products p ON ci.product_id = p.id
                LEFT JOIN product_variants pv ON ci.variant_id = pv.id
                WHERE ci.customer_id = :customer_id
                ORDER BY ci.added_at DESC
                LIMIT :limit
            """),
            {"customer_id": customer_id, "limit": limit}
        )
        
        items = result.fetchall()
        return json.dumps([{
            "product_id": item[0],
            "name": item[1],
            "sku": item[2],
            "price": float(item[3]) if item[3] else None,
            "quantity": item[4],
            "variant_name": item[5],
            "added_at": item[6].isoformat() if item[6] else None
        } for item in items], indent=2)
    
    async def _get_active_coupons(self, session, arguments: Dict[str, Any]) -> str:
        """Get active coupons"""
        limit = arguments.get("limit", 10)
        
        result = await session.execute(
            text("""
                SELECT 
                    id, code, name, description, discount_type, discount_value,
                    minimum_order_amount, usage_limit, used_count, valid_until
                FROM coupons
                WHERE is_active = true AND (valid_until IS NULL OR valid_until > NOW())
                ORDER BY created_at DESC
                LIMIT :limit
            """),
            {"limit": limit}
        )
        
        coupons = result.fetchall()
        return json.dumps([{
            "coupon_id": c[0],
            "code": c[1],
            "name": c[2],
            "description": c[3],
            "discount_type": c[4],
            "discount_value": float(c[5]) if c[5] else None,
            "minimum_order_amount": float(c[6]) if c[6] else None,
            "usage_limit": c[7],
            "used_count": c[8],
            "valid_until": c[9].isoformat() if c[9] else None
        } for c in coupons], indent=2)
    
    async def _get_product_variants(self, session, arguments: Dict[str, Any]) -> str:
        """Get product variants"""
        product_id = arguments.get("product_id")
        
        if not product_id:
            return "Product ID is required for get_product_variants"
        
        result = await session.execute(
            text("""
                SELECT 
                    id, name, sku, price, stock_quantity, attributes
                FROM product_variants
                WHERE product_id = :product_id
                ORDER BY name
            """),
            {"product_id": product_id}
        )
        
        variants = result.fetchall()
        return json.dumps([{
            "variant_id": v[0],
            "name": v[1],
            "sku": v[2],
            "price": float(v[3]) if v[3] else None,
            "stock_quantity": v[4],
            "attributes": v[5]
        } for v in variants], indent=2)
    
    async def _get_product_images(self, session, arguments: Dict[str, Any]) -> str:
        """Get product images"""
        product_id = arguments.get("product_id")
        
        if not product_id:
            return "Product ID is required for get_product_images"
        
        result = await session.execute(
            text("""
                SELECT 
                    id, image_url, alt_text, is_primary, sort_order
                FROM product_images
                WHERE product_id = :product_id
                ORDER BY sort_order, is_primary DESC
            """),
            {"product_id": product_id}
        )
        
        images = result.fetchall()
        return json.dumps([{
            "image_id": img[0],
            "image_url": img[1],
            "alt_text": img[2],
            "is_primary": img[3],
            "sort_order": img[4]
        } for img in images], indent=2)

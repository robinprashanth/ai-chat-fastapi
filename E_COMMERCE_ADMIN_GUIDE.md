# E-Commerce Admin Tool - Complete Guide

## Overview

The enhanced Admin E-commerce Tool provides comprehensive administrative capabilities for managing an Amazon-like e-commerce platform. This tool offers 17 different operations covering all aspects of platform management from customer insights to inventory tracking.

## Available Operations

### 1. Platform Overview

-   **Action**: `get_ecommerce_overview`
-   **Purpose**: Get comprehensive platform statistics
-   **Parameters**: `days` (default: 30)
-   **Returns**: Total products, sellers, customers, orders, revenue, and average order value

### 2. Seller Management

#### Seller Performance Analytics

-   **Action**: `get_seller_performance`
-   **Purpose**: Analyze seller performance metrics
-   **Parameters**: `days`, `seller_id`, `seller_name`
-   **Returns**: Product count, order count, revenue, ratings, verification status

#### Detailed Seller Information

-   **Action**: `get_seller_info`
-   **Purpose**: Get comprehensive seller details
-   **Parameters**: `seller_id` OR `seller_name`
-   **Returns**: Business details, performance metrics, recent activities

#### Seller Products

-   **Action**: `get_seller_products`
-   **Purpose**: List all products by a specific seller
-   **Parameters**: `seller_id` OR `seller_name`, `limit`, `offset`
-   **Returns**: Product details with performance metrics and pagination

### 3. Customer Management

#### Customer Insights

-   **Action**: `get_customer_insights`
-   **Purpose**: Get customer behavior analysis
-   **Parameters**: `days` (default: 30)
-   **Returns**: Top customers by spending, order patterns, last order dates

#### Detailed Customer Information

-   **Action**: `get_customer_info`
-   **Purpose**: Get comprehensive customer details
-   **Parameters**: `customer_id` OR `customer_name`
-   **Returns**: Personal info, preferences, order history, spending patterns

#### Customer Orders

-   **Action**: `get_customer_orders`
-   **Purpose**: Get all orders for a specific customer
-   **Parameters**: `customer_id` OR `customer_name`, `limit`, `offset`
-   **Returns**: Order details with seller info and pagination

#### Customer Addresses

-   **Action**: `get_customer_addresses`
-   **Purpose**: Get customer address information
-   **Parameters**: `customer_id` OR `customer_name`
-   **Returns**: All addresses with type, default status, and activity status

### 4. Product Management

#### Product Performance

-   **Action**: `get_product_performance`
-   **Purpose**: Get top-performing products
-   **Parameters**: `days` (default: 30)
-   **Returns**: Product metrics, seller info, category info

#### Detailed Product Information

-   **Action**: `get_product_info`
-   **Purpose**: Get comprehensive product details
-   **Parameters**: `product_id` OR `product_sku`
-   **Returns**: Full product details, images, variants, seller info

#### Product Reviews

-   **Action**: `get_product_reviews`
-   **Purpose**: Get product reviews and ratings
-   **Parameters**: `product_id` OR `product_sku`, `limit`, `offset`
-   **Returns**: Review details with customer info and pagination

### 5. Order Management

#### Order Details

-   **Action**: `get_order_details`
-   **Purpose**: Get complete order information
-   **Parameters**: `order_id` OR `order_number`
-   **Returns**: Order details, items, customer info, seller info

#### Order History

-   **Action**: `get_order_history`
-   **Purpose**: Get order history with filtering
-   **Parameters**: `days`, `limit`, `offset`
-   **Returns**: Order list with customer and seller info, pagination

### 6. Inventory Management

#### Inventory Alerts

-   **Action**: `get_inventory_alerts`
-   **Purpose**: Get low stock and out-of-stock alerts
-   **Parameters**: None
-   **Returns**: Products with critical stock levels

#### Inventory Logs

-   **Action**: `get_inventory_logs`
-   **Purpose**: Get inventory movement history
-   **Parameters**: `days`, `limit`, `offset`
-   **Returns**: Stock movements with product and variant info

### 7. Revenue Analysis

#### Revenue Analysis

-   **Action**: `get_revenue_analysis`
-   **Purpose**: Get detailed revenue trends
-   **Parameters**: `days` (default: 30)
-   **Returns**: Daily revenue, orders, unique customers

### 8. Marketing & Promotions

#### Coupon Information

-   **Action**: `get_coupon_info`
-   **Purpose**: Get coupon details and usage statistics
-   **Parameters**: `limit`, `offset`
-   **Returns**: Coupon details, usage metrics, validity status

## Usage Examples

### Get Customer Information by Name

```json
{
    "action": "get_customer_info",
    "customer_name": "John"
}
```

### Get Seller Products with Pagination

```json
{
    "action": "get_seller_products",
    "seller_name": "TechStore",
    "limit": 20,
    "offset": 0
}
```

### Get Order Details by Order Number

```json
{
    "action": "get_order_details",
    "order_number": "ORD-2024-001"
}
```

### Get Product Information by SKU

```json
{
    "action": "get_product_info",
    "product_sku": "LAPTOP-001"
}
```

### Get Recent Order History

```json
{
    "action": "get_order_history",
    "days": 7,
    "limit": 10,
    "offset": 0
}
```

## Key Features

### 1. Flexible Search Parameters

-   Most operations support both ID and name-based searches
-   Customer operations: `customer_id` OR `customer_name`
-   Seller operations: `seller_id` OR `seller_name`
-   Product operations: `product_id` OR `product_sku`
-   Order operations: `order_id` OR `order_number`

### 2. Pagination Support

-   Operations returning lists support `limit` and `offset` parameters
-   Response includes pagination metadata
-   Default limit: 50 items

### 3. Time-based Filtering

-   Many operations support `days` parameter for time-based analysis
-   Default period: 30 days
-   Useful for trend analysis and recent activity

### 4. Rich Data Responses

-   All responses include calculated fields and status indicators
-   Stock status: "in_stock", "low_stock", "out_of_stock"
-   Usage percentages for coupons
-   Comprehensive metadata and timestamps

### 5. Error Handling

-   Comprehensive parameter validation
-   Clear error messages for missing or invalid parameters
-   Graceful handling of empty results

## Database Schema Coverage

The admin tool provides complete coverage of the e-commerce database schema:

### Core Entities

-   ✅ Customers (with addresses, preferences, order history)
-   ✅ Sellers (with business info, performance metrics)
-   ✅ Products (with images, variants, reviews, inventory)
-   ✅ Orders (with items, status tracking, payment info)
-   ✅ Categories (product categorization)

### Supporting Entities

-   ✅ Addresses (customer and seller addresses)
-   ✅ Product Images (with ordering and metadata)
-   ✅ Product Variants (size, color, etc.)
-   ✅ Order Items (detailed order line items)
-   ✅ Product Reviews (with customer and order info)
-   ✅ Inventory Logs (stock movement tracking)
-   ✅ Coupons (discount management)

### Analytics & Metrics

-   ✅ Revenue analysis and trends
-   ✅ Customer behavior insights
-   ✅ Seller performance metrics
-   ✅ Product performance tracking
-   ✅ Inventory alerts and monitoring

## PostgreSQL Compatibility

All SQL queries are optimized for PostgreSQL:

-   Uses PostgreSQL-specific functions like `NOW() - INTERVAL`
-   Proper handling of JSON fields
-   Optimized JOIN operations
-   Efficient aggregation queries
-   Proper parameter binding for security

## Performance Considerations

-   Queries use appropriate indexes (primary keys, foreign keys)
-   Pagination prevents large result sets
-   Time-based filtering reduces data volume
-   Efficient JOIN patterns avoid cartesian products
-   Proper GROUP BY clauses for aggregations

This comprehensive admin tool provides everything needed to effectively manage and monitor an e-commerce platform, from customer service to inventory management to business analytics.

# E-commerce Analytics Tool

The `EcommerceTool` provides comprehensive data analysis capabilities for e-commerce systems, allowing AI agents to query and analyze various aspects of the e-commerce database.

## Overview

This tool enables AI agents to:

-   Analyze product data and inventory
-   Get customer and seller analytics
-   Retrieve order information and sales metrics
-   Access product reviews, variants, and images
-   Monitor inventory status and low stock items
-   View customer wishlists and shopping carts
-   Check active coupons and promotions

## Available Actions

### 1. Product Analytics

-   **Action**: `get_product_analytics`
-   **Description**: Get overall product statistics including total products, active products, out-of-stock items, featured products, average price, and average rating
-   **Parameters**: None
-   **Example**:

```json
{
    "action": "get_product_analytics"
}
```

### 2. Seller Analytics

-   **Action**: `get_seller_analytics`
-   **Description**: Get seller statistics including total sellers, verified sellers, active sellers, average rating, and total sales
-   **Parameters**: None
-   **Example**:

```json
{
    "action": "get_seller_analytics"
}
```

### 3. Customer Analytics

-   **Action**: `get_customer_analytics`
-   **Description**: Get customer statistics including total customers, customers with orders, and average customer spend
-   **Parameters**: None
-   **Example**:

```json
{
    "action": "get_customer_analytics"
}
```

### 4. Order Analytics

-   **Action**: `get_order_analytics`
-   **Description**: Get order statistics including total orders, pending orders, delivered orders, paid orders, average order value, and total revenue
-   **Parameters**: None
-   **Example**:

```json
{
    "action": "get_order_analytics"
}
```

### 5. Sales Analytics

-   **Action**: `get_sales_analytics`
-   **Description**: Get sales analytics for a specific time period
-   **Parameters**:
    -   `days` (optional): Number of days to analyze (default: 30)
-   **Example**:

```json
{
    "action": "get_sales_analytics",
    "days": 30
}
```

### 6. Product Details

-   **Action**: `get_product_details`
-   **Description**: Get detailed information about a specific product
-   **Parameters**:
    -   `product_id` (required): ID of the product
-   **Example**:

```json
{
    "action": "get_product_details",
    "product_id": 1
}
```

### 7. Seller Products

-   **Action**: `get_seller_products`
-   **Description**: Get all products for a specific seller
-   **Parameters**:
    -   `seller_id` (required): ID of the seller
    -   `limit` (optional): Maximum number of results (default: 10)
-   **Example**:

```json
{
    "action": "get_seller_products",
    "seller_id": 1,
    "limit": 10
}
```

### 8. Customer Orders

-   **Action**: `get_customer_orders`
-   **Description**: Get all orders for a specific customer
-   **Parameters**:
    -   `customer_id` (required): ID of the customer
    -   `limit` (optional): Maximum number of results (default: 10)
-   **Example**:

```json
{
    "action": "get_customer_orders",
    "customer_id": 1,
    "limit": 10
}
```

### 9. Order Details

-   **Action**: `get_order_details`
-   **Description**: Get detailed order information including items
-   **Parameters**:
    -   `order_id` (required): ID of the order
-   **Example**:

```json
{
    "action": "get_order_details",
    "order_id": 1
}
```

### 10. Product Reviews

-   **Action**: `get_product_reviews`
-   **Description**: Get reviews for a specific product
-   **Parameters**:
    -   `product_id` (required): ID of the product
    -   `limit` (optional): Maximum number of results (default: 10)
-   **Example**:

```json
{
    "action": "get_product_reviews",
    "product_id": 1,
    "limit": 10
}
```

### 11. Category Products

-   **Action**: `get_category_products`
-   **Description**: Get products in a specific category
-   **Parameters**:
    -   `category_id` (required): ID of the category
    -   `limit` (optional): Maximum number of results (default: 10)
    -   `status` (optional): Product status filter ("active", "inactive", "out_of_stock", "discontinued")
-   **Example**:

```json
{
    "action": "get_category_products",
    "category_id": 6,
    "limit": 10,
    "status": "active"
}
```

### 12. Inventory Status

-   **Action**: `get_inventory_status`
-   **Description**: Get inventory status for all products
-   **Parameters**:
    -   `limit` (optional): Maximum number of results (default: 20)
-   **Example**:

```json
{
    "action": "get_inventory_status",
    "limit": 20
}
```

### 13. Popular Products

-   **Action**: `get_popular_products`
-   **Description**: Get popular products based on views, sales, and ratings
-   **Parameters**:
    -   `limit` (optional): Maximum number of results (default: 10)
-   **Example**:

```json
{
    "action": "get_popular_products",
    "limit": 10
}
```

### 14. Low Stock Products

-   **Action**: `get_low_stock_products`
-   **Description**: Get products with low stock
-   **Parameters**:
    -   `limit` (optional): Maximum number of results (default: 10)
-   **Example**:

```json
{
    "action": "get_low_stock_products",
    "limit": 10
}
```

### 15. Customer Wishlist

-   **Action**: `get_customer_wishlist`
-   **Description**: Get customer wishlist items
-   **Parameters**:
    -   `customer_id` (required): ID of the customer
    -   `limit` (optional): Maximum number of results (default: 10)
-   **Example**:

```json
{
    "action": "get_customer_wishlist",
    "customer_id": 1,
    "limit": 10
}
```

### 16. Customer Cart

-   **Action**: `get_customer_cart`
-   **Description**: Get customer cart items
-   **Parameters**:
    -   `customer_id` (required): ID of the customer
    -   `limit` (optional): Maximum number of results (default: 10)
-   **Example**:

```json
{
    "action": "get_customer_cart",
    "customer_id": 1,
    "limit": 10
}
```

### 17. Active Coupons

-   **Action**: `get_active_coupons`
-   **Description**: Get active coupons
-   **Parameters**:
    -   `limit` (optional): Maximum number of results (default: 10)
-   **Example**:

```json
{
    "action": "get_active_coupons",
    "limit": 10
}
```

### 18. Product Variants

-   **Action**: `get_product_variants`
-   **Description**: Get product variants
-   **Parameters**:
    -   `product_id` (required): ID of the product
-   **Example**:

```json
{
    "action": "get_product_variants",
    "product_id": 1
}
```

### 19. Product Images

-   **Action**: `get_product_images`
-   **Description**: Get product images
-   **Parameters**:
    -   `product_id` (required): ID of the product
-   **Example**:

```json
{
    "action": "get_product_images",
    "product_id": 1
}
```

### 20. Revenue Analytics

-   **Action**: `get_revenue_analytics`
-   **Description**: Get revenue analytics for a specific time period
-   **Parameters**:
    -   `days` (optional): Number of days to analyze (default: 30)
-   **Example**:

```json
{
    "action": "get_revenue_analytics",
    "days": 30
}
```

## Usage Examples

### Example 1: Get Product Analytics

```python
from app.tools.ecommerce_tool import EcommerceTool

tool = EcommerceTool()
result = tool.execute({"action": "get_product_analytics"})
print(result)
```

### Example 2: Get Seller Products

```python
result = tool.execute({
    "action": "get_seller_products",
    "seller_id": 1,
    "limit": 5
})
print(result)
```

### Example 3: Get Order Details

```python
result = tool.execute({
    "action": "get_order_details",
    "order_id": 1
})
print(result)
```

## Response Format

All responses are returned as JSON strings with the following structure:

### Single Object Response

```json
{
    "field1": "value1",
    "field2": "value2",
    "field3": 123.45
}
```

### Array Response

```json
[
    {
        "id": 1,
        "name": "Product Name",
        "price": 99.99
    },
    {
        "id": 2,
        "name": "Another Product",
        "price": 149.99
    }
]
```

### Complex Object Response

```json
{
    "order": {
        "order_id": 1,
        "order_number": "ORD-001-001",
        "status": "PENDING",
        "total_amount": 1089.98
    },
    "items": [
        {
            "item_id": 1,
            "product_name": "iPhone 15 Pro",
            "quantity": 1,
            "unit_price": 999.99
        }
    ]
}
```

## Error Handling

The tool returns error messages in the following format:

-   Database errors: `"Database error: {error_message}"`
-   Missing parameters: `"{parameter_name} is required for {action}"`
-   Unknown actions: `"Unknown action: {action}"`

## Integration with AI Agents

This tool is designed to be used with AI agents that can:

1. Parse the JSON responses
2. Extract relevant information
3. Provide insights and recommendations based on the data
4. Generate reports and summaries

## Database Schema

The tool works with the following e-commerce tables:

-   `products` - Product information
-   `sellers` - Seller information
-   `customers` - Customer information
-   `orders` - Order information
-   `order_items` - Order line items
-   `product_reviews` - Product reviews
-   `categories` - Product categories
-   `product_variants` - Product variants
-   `product_images` - Product images
-   `wishlist_items` - Customer wishlists
-   `cart_items` - Shopping cart items
-   `coupons` - Discount coupons
-   `addresses` - Customer and seller addresses

## Notes

-   All monetary values are returned as floats
-   Dates are returned in ISO format
-   Boolean values are returned as true/false
-   Enum values use uppercase (e.g., "ACTIVE", "PENDING", "PAID")
-   The tool handles async database operations internally
-   Results are limited to prevent performance issues

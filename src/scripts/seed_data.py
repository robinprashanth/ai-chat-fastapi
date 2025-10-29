#!/usr/bin/env python3
"""
Database seeding script for AI Chat API with E-commerce data
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime, timedelta
from decimal import Decimal
import random
from typing import List, Dict, Any

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from passlib.context import CryptContext

from app.core.database import engine, get_db
from app.models.chat import User, Conversation, Message, TokenUsage, ConversationAnalytics
from app.models.ecommerce import (
    Customer, Seller, Address, Category, Product, ProductImage, ProductVariant,
    Order, OrderItem, ProductReview, WishlistItem, CartItem, Coupon, InventoryLog,
    OrderStatus, PaymentStatus, ProductStatus
)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return pwd_context.hash(password)

# Sample data
USERS_DATA = [
    # Admin users
    {
        "username": "admin",
        "email": "admin@example.com",
        "password": "admin123",
        "role": "admin"
    },
    {
        "username": "superadmin",
        "email": "superadmin@example.com",
        "password": "super123",
        "role": "admin"
    },
    
    # Seller users
    {
        "username": "techstore",
        "email": "techstore@example.com",
        "password": "seller123",
        "role": "seller"
    },
    {
        "username": "fashionhub",
        "email": "fashionhub@example.com",
        "password": "seller123",
        "role": "seller"
    },
    {
        "username": "homegoods",
        "email": "homegoods@example.com",
        "password": "seller123",
        "role": "seller"
    },
    {
        "username": "bookstore",
        "email": "bookstore@example.com",
        "password": "seller123",
        "role": "seller"
    },
    {
        "username": "sportsworld",
        "email": "sportsworld@example.com",
        "password": "seller123",
        "role": "seller"
    },
    
    # Customer users
    {
        "username": "john_doe",
        "email": "john.doe@example.com",
        "password": "customer123",
        "role": "customer"
    },
    {
        "username": "jane_smith",
        "email": "jane.smith@example.com",
        "password": "customer123",
        "role": "customer"
    },
    {
        "username": "mike_wilson",
        "email": "mike.wilson@example.com",
        "password": "customer123",
        "role": "customer"
    },
    {
        "username": "sarah_jones",
        "email": "sarah.jones@example.com",
        "password": "customer123",
        "role": "customer"
    },
    {
        "username": "david_brown",
        "email": "david.brown@example.com",
        "password": "customer123",
        "role": "customer"
    },
    {
        "username": "lisa_garcia",
        "email": "lisa.garcia@example.com",
        "password": "customer123",
        "role": "customer"
    },
    {
        "username": "robert_lee",
        "email": "robert.lee@example.com",
        "password": "customer123",
        "role": "customer"
    },
    {
        "username": "emma_davis",
        "email": "emma.davis@example.com",
        "password": "customer123",
        "role": "customer"
    },
    {
        "username": "alex_taylor",
        "email": "alex.taylor@example.com",
        "password": "customer123",
        "role": "customer"
    },
    {
        "username": "sophia_martinez",
        "email": "sophia.martinez@example.com",
        "password": "customer123",
        "role": "customer"
    }
]

CATEGORIES_DATA = [
    {"name": "Electronics", "description": "Latest electronic gadgets and devices", "slug": "electronics"},
    {"name": "Fashion", "description": "Trendy clothing and accessories", "slug": "fashion"},
    {"name": "Home & Garden", "description": "Home improvement and garden supplies", "slug": "home-garden"},
    {"name": "Books", "description": "Books for all ages and interests", "slug": "books"},
    {"name": "Sports & Outdoors", "description": "Sports equipment and outdoor gear", "slug": "sports-outdoors"},
    {"name": "Health & Beauty", "description": "Health and beauty products", "slug": "health-beauty"},
    {"name": "Toys & Games", "description": "Fun toys and games for all ages", "slug": "toys-games"},
    {"name": "Automotive", "description": "Car parts and accessories", "slug": "automotive"}
]

SELLERS_DATA = [
    {
        "business_name": "TechStore Pro",
        "business_description": "Premium electronics and gadgets",
        "business_email": "contact@techstore.com",
        "business_phone": "+1-555-0101",
        "is_verified": True,
        "rating": 4.8
    },
    {
        "business_name": "Fashion Hub",
        "business_description": "Trendy fashion for everyone",
        "business_email": "hello@fashionhub.com",
        "business_phone": "+1-555-0102",
        "is_verified": True,
        "rating": 4.6
    },
    {
        "business_name": "HomeGoods Plus",
        "business_description": "Quality home and garden products",
        "business_email": "info@homegoods.com",
        "business_phone": "+1-555-0103",
        "is_verified": True,
        "rating": 4.7
    },
    {
        "business_name": "BookWorld",
        "business_description": "Books for every reader",
        "business_email": "books@bookworld.com",
        "business_phone": "+1-555-0104",
        "is_verified": True,
        "rating": 4.9
    },
    {
        "business_name": "SportsWorld",
        "business_description": "Professional sports equipment",
        "business_email": "sports@sportsworld.com",
        "business_phone": "+1-555-0105",
        "is_verified": True,
        "rating": 4.5
    }
]

PRODUCTS_DATA = [
    # Electronics
    {"name": "iPhone 15 Pro", "description": "Latest iPhone with advanced features", "price": 999.99, "category": "Electronics", "seller": "TechStore Pro"},
    {"name": "MacBook Air M2", "description": "Powerful laptop for professionals", "price": 1199.99, "category": "Electronics", "seller": "TechStore Pro"},
    {"name": "Samsung Galaxy S24", "description": "Android flagship smartphone", "price": 899.99, "category": "Electronics", "seller": "TechStore Pro"},
    {"name": "Sony WH-1000XM5", "description": "Premium noise-canceling headphones", "price": 349.99, "category": "Electronics", "seller": "TechStore Pro"},
    {"name": "iPad Air", "description": "Versatile tablet for work and play", "price": 599.99, "category": "Electronics", "seller": "TechStore Pro"},
    
    # Fashion
    {"name": "Classic Denim Jacket", "description": "Timeless denim jacket for all seasons", "price": 89.99, "category": "Fashion", "seller": "Fashion Hub"},
    {"name": "Leather Crossbody Bag", "description": "Stylish and practical leather bag", "price": 129.99, "category": "Fashion", "seller": "Fashion Hub"},
    {"name": "Premium Cotton T-Shirt", "description": "Comfortable and durable cotton t-shirt", "price": 29.99, "category": "Fashion", "seller": "Fashion Hub"},
    {"name": "Designer Sunglasses", "description": "Trendy sunglasses with UV protection", "price": 159.99, "category": "Fashion", "seller": "Fashion Hub"},
    {"name": "Running Shoes", "description": "Comfortable running shoes for athletes", "price": 119.99, "category": "Fashion", "seller": "Fashion Hub"},
    
    # Home & Garden
    {"name": "Smart Coffee Maker", "description": "WiFi-enabled coffee maker", "price": 199.99, "category": "Home & Garden", "seller": "HomeGoods Plus"},
    {"name": "Garden Tool Set", "description": "Complete set of essential garden tools", "price": 79.99, "category": "Home & Garden", "seller": "HomeGoods Plus"},
    {"name": "LED Desk Lamp", "description": "Adjustable LED desk lamp", "price": 49.99, "category": "Home & Garden", "seller": "HomeGoods Plus"},
    {"name": "Kitchen Mixer", "description": "Professional kitchen stand mixer", "price": 299.99, "category": "Home & Garden", "seller": "HomeGoods Plus"},
    {"name": "Outdoor Grill", "description": "Gas-powered outdoor grill", "price": 399.99, "category": "Home & Garden", "seller": "HomeGoods Plus"},
    
    # Books
    {"name": "The Great Gatsby", "description": "Classic American literature", "price": 12.99, "category": "Books", "seller": "BookWorld"},
    {"name": "Python Programming Guide", "description": "Complete guide to Python programming", "price": 34.99, "category": "Books", "seller": "BookWorld"},
    {"name": "Cookbook Collection", "description": "Collection of international recipes", "price": 24.99, "category": "Books", "seller": "BookWorld"},
    {"name": "Science Fiction Anthology", "description": "Best science fiction stories", "price": 18.99, "category": "Books", "seller": "BookWorld"},
    {"name": "Business Strategy", "description": "Modern business strategy guide", "price": 29.99, "category": "Books", "seller": "BookWorld"},
    
    # Sports & Outdoors
    {"name": "Yoga Mat", "description": "Premium non-slip yoga mat", "price": 39.99, "category": "Sports & Outdoors", "seller": "SportsWorld"},
    {"name": "Basketball", "description": "Official size basketball", "price": 24.99, "category": "Sports & Outdoors", "seller": "SportsWorld"},
    {"name": "Tennis Racket", "description": "Professional tennis racket", "price": 89.99, "category": "Sports & Outdoors", "seller": "SportsWorld"},
    {"name": "Hiking Backpack", "description": "Durable hiking backpack", "price": 79.99, "category": "Sports & Outdoors", "seller": "SportsWorld"},
    {"name": "Fitness Tracker", "description": "Smart fitness tracking device", "price": 149.99, "category": "Sports & Outdoors", "seller": "SportsWorld"}
]

async def create_users(db: AsyncSession) -> Dict[str, User]:
    """Create users and return a mapping of username to user object"""
    print("Creating users...")
    users_map = {}
    
    for user_data in USERS_DATA:
        # Check if user already exists
        existing_user = await db.execute(
            select(User).where(User.email == user_data["email"])
        )
        existing_user = existing_user.scalar_one_or_none()
        
        if existing_user:
            print(f"User {user_data['username']} already exists, using existing...")
            users_map[user_data["username"]] = existing_user
        else:
            user = User(
                username=user_data["username"],
                email=user_data["email"],
                hashed_password=hash_password(user_data["password"]),
                role=user_data["role"],
                is_active=True
            )
            db.add(user)
            await db.flush()  # Get the ID
            users_map[user_data["username"]] = user
            print(f"Created user: {user_data['username']} ({user_data['role']})")
    
    await db.commit()
    return users_map

async def create_categories(db: AsyncSession) -> Dict[str, Category]:
    """Create categories and return a mapping of name to category object"""
    print("Creating categories...")
    categories_map = {}
    
    for cat_data in CATEGORIES_DATA:
        # Check if category already exists
        existing_cat = await db.execute(
            select(Category).where(Category.slug == cat_data["slug"])
        )
        existing_cat = existing_cat.scalar_one_or_none()
        
        if existing_cat:
            print(f"Category {cat_data['name']} already exists, using existing...")
            categories_map[cat_data["name"]] = existing_cat
        else:
            category = Category(
                name=cat_data["name"],
                description=cat_data["description"],
                slug=cat_data["slug"],
                is_active=True
            )
            db.add(category)
            await db.flush()
            categories_map[cat_data["name"]] = category
            print(f"Created category: {cat_data['name']}")
    
    await db.commit()
    return categories_map

async def create_sellers(db: AsyncSession, users_map: Dict[str, User]) -> Dict[str, Seller]:
    """Create sellers and return a mapping of business name to seller object"""
    print("Creating sellers...")
    sellers_map = {}
    
    # Mapping of business names to usernames
    business_to_username = {
        "TechStore Pro": "techstore",
        "Fashion Hub": "fashionhub", 
        "HomeGoods Plus": "homegoods",
        "BookWorld": "bookstore",
        "SportsWorld": "sportsworld"
    }
    
    for seller_data in SELLERS_DATA:
        # Find the corresponding user using the mapping
        username = business_to_username.get(seller_data["business_name"])
        if not username:
            print(f"No username mapping found for seller {seller_data['business_name']}, skipping...")
            continue
            
        user = users_map.get(username)
        if not user:
            print(f"User not found for seller {seller_data['business_name']} (username: {username}), skipping...")
            continue
            
        # Check if seller already exists
        existing_seller = await db.execute(
            select(Seller).where(Seller.user_id == user.id)
        )
        existing_seller = existing_seller.scalar_one_or_none()
        
        if existing_seller:
            print(f"Seller {seller_data['business_name']} already exists, using existing...")
            sellers_map[seller_data["business_name"]] = existing_seller
        else:
            seller = Seller(
                user_id=user.id,
                business_name=seller_data["business_name"],
                business_description=seller_data["business_description"],
                business_email=seller_data["business_email"],
                business_phone=seller_data["business_phone"],
                is_verified=seller_data["is_verified"],
                rating=seller_data["rating"],
                is_active=True
            )
            db.add(seller)
            await db.flush()
            sellers_map[seller_data["business_name"]] = seller
            print(f"Created seller: {seller_data['business_name']}")
    
    await db.commit()
    return sellers_map

async def create_customers(db: AsyncSession, users_map: Dict[str, User]) -> Dict[str, Customer]:
    """Create customers and return a mapping of username to customer object"""
    print("Creating customers...")
    customers_map = {}
    
    customer_users = [u for u in users_map.values() if u.role == "customer"]
    
    for user in customer_users:
        # Check if customer already exists
        existing_customer = await db.execute(
            select(Customer).where(Customer.user_id == user.id)
        )
        existing_customer = existing_customer.scalar_one_or_none()
        
        if existing_customer:
            print(f"Customer for {user.username} already exists, using existing...")
            customers_map[user.username] = existing_customer
        else:
            customer = Customer(
                user_id=user.id,
                first_name=user.username.split('_')[0].title(),
                last_name=user.username.split('_')[1].title() if '_' in user.username else "Doe",
                phone=f"+1-555-{random.randint(1000, 9999)}",
                marketing_consent=random.choice([True, False])
            )
            db.add(customer)
            await db.flush()
            customers_map[user.username] = customer
            print(f"Created customer: {user.username}")
    
    await db.commit()
    return customers_map

async def create_addresses(db: AsyncSession, customers_map: Dict[str, Customer], sellers_map: Dict[str, Seller]):
    """Create addresses for customers and sellers"""
    print("Creating addresses...")
    
    # Sample addresses
    sample_addresses = [
        {
            "address_line1": "123 Main St",
            "city": "New York",
            "state": "NY",
            "postal_code": "10001",
            "country": "USA"
        },
        {
            "address_line1": "456 Oak Ave",
            "city": "Los Angeles",
            "state": "CA",
            "postal_code": "90210",
            "country": "USA"
        },
        {
            "address_line1": "789 Pine Rd",
            "city": "Chicago",
            "state": "IL",
            "postal_code": "60601",
            "country": "USA"
        },
        {
            "address_line1": "321 Elm St",
            "city": "Houston",
            "state": "TX",
            "postal_code": "77001",
            "country": "USA"
        },
        {
            "address_line1": "654 Maple Dr",
            "city": "Phoenix",
            "state": "AZ",
            "postal_code": "85001",
            "country": "USA"
        }
    ]
    
    # Create addresses for customers
    for customer in customers_map.values():
        for i, addr_data in enumerate(random.sample(sample_addresses, random.randint(1, 3))):
            address = Address(
                customer_id=customer.id,
                address_type="shipping" if i == 0 else "billing",
                first_name=customer.first_name,
                last_name=customer.last_name,
                address_line1=addr_data["address_line1"],
                city=addr_data["city"],
                state=addr_data["state"],
                postal_code=addr_data["postal_code"],
                country=addr_data["country"],
                is_default=(i == 0)
            )
            db.add(address)
    
    # Create addresses for sellers
    for seller in sellers_map.values():
        addr_data = random.choice(sample_addresses)
        address = Address(
            seller_id=seller.id,
            address_type="business",
            first_name=seller.business_name.split()[0],
            last_name="",
            company=seller.business_name,
            address_line1=addr_data["address_line1"],
            city=addr_data["city"],
            state=addr_data["state"],
            postal_code=addr_data["postal_code"],
            country=addr_data["country"],
            is_default=True
        )
        db.add(address)
    
    await db.commit()
    print("Created addresses")

async def create_products(db: AsyncSession, categories_map: Dict[str, Category], sellers_map: Dict[str, Seller]):
    """Create products"""
    print("Creating products...")
    
    for product_data in PRODUCTS_DATA:
        category = categories_map.get(product_data["category"])
        seller = sellers_map.get(product_data["seller"])
        
        if not category or not seller:
            print(f"Category or seller not found for {product_data['name']}, skipping...")
            continue
            
        # Check if product already exists
        existing_product = await db.execute(
            select(Product).where(Product.sku == f"SKU-{product_data['name'].replace(' ', '-').upper()}")
        )
        if existing_product.scalar_one_or_none():
            print(f"Product {product_data['name']} already exists, skipping...")
            continue
            
        product = Product(
            seller_id=seller.id,
            category_id=category.id,
            name=product_data["name"],
            description=product_data["description"],
            short_description=product_data["description"][:100] + "...",
            sku=f"SKU-{product_data['name'].replace(' ', '-').upper()}",
            price=Decimal(str(product_data["price"])),
            stock_quantity=random.randint(10, 100),
            status=ProductStatus.ACTIVE,
            slug=product_data["name"].lower().replace(" ", "-"),
            view_count=random.randint(0, 1000),
            sold_count=random.randint(0, 500)
        )
        db.add(product)
        await db.flush()
        
        # Create product image
        image = ProductImage(
            product_id=product.id,
            image_url=f"https://example.com/images/{product.slug}.jpg",
            alt_text=product.name,
            is_primary=True
        )
        db.add(image)
        
        print(f"Created product: {product_data['name']}")
    
    await db.commit()

async def create_orders_and_reviews(db: AsyncSession, customers_map: Dict[str, Customer], sellers_map: Dict[str, Seller]):
    """Create orders and reviews"""
    print("Creating orders and reviews...")
    
    # Get all products
    products_result = await db.execute(select(Product))
    products = products_result.scalars().all()
    
    if not products:
        print("No products found, skipping orders...")
        return
    
    customers = list(customers_map.values())
    sellers = list(sellers_map.values())
    
    # Check if we have customers and sellers
    if not customers:
        print("No customers found, skipping orders...")
        return
        
    if not sellers:
        print("No sellers found, skipping orders...")
        return
    
    # Create orders
    for i in range(20):
        customer = random.choice(customers)
        seller = random.choice(sellers)
        product = random.choice(products)
        
        # Get customer's default shipping and billing addresses
        customer_addresses_result = await db.execute(
            select(Address).where(Address.customer_id == customer.id)
        )
        customer_addresses = customer_addresses_result.scalars().all()
        
        shipping_address_id = None
        billing_address_id = None
        
        if customer_addresses:
            # Find shipping address
            shipping_address = next((addr for addr in customer_addresses if addr.address_type == "shipping"), None)
            if shipping_address:
                shipping_address_id = shipping_address.id
            
            # Find billing address
            billing_address = next((addr for addr in customer_addresses if addr.address_type == "billing"), None)
            if billing_address:
                billing_address_id = billing_address.id
            elif shipping_address_id:
                # Use shipping address as billing address if no billing address exists
                billing_address_id = shipping_address_id
        
        # Create order
        order = Order(
            order_number=f"ORD-{datetime.now().year}-{random.randint(10000, 99999)}",
            customer_id=customer.id,
            seller_id=seller.id,
            status=random.choice(list(OrderStatus)),
            payment_status=random.choice(list(PaymentStatus)),
            shipping_address_id=shipping_address_id,
            billing_address_id=billing_address_id,
            subtotal=Decimal(str(product.price)),
            tax_amount=Decimal(str(float(product.price) * 0.08)),
            shipping_amount=Decimal("9.99"),
            total_amount=Decimal(str(float(product.price) * 1.08 + 9.99)),
            payment_method=random.choice(["credit_card", "paypal", "stripe"]),
            shipping_method="standard"
        )
        db.add(order)
        await db.flush()
        
        # Create order item
        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            product_name=product.name,
            sku=product.sku,
            quantity=random.randint(1, 3),
            unit_price=product.price,
            total_price=product.price * random.randint(1, 3)
        )
        db.add(order_item)
        
        # Create review (50% chance)
        if random.choice([True, False]):
            review = ProductReview(
                product_id=product.id,
                customer_id=customer.id,
                order_id=order.id,
                rating=random.randint(3, 5),
                title=f"Great {product.name}",
                comment=f"I really enjoyed this {product.name}. Highly recommended!",
                is_verified_purchase=True,
                is_approved=True
            )
            db.add(review)
        
        print(f"Created order {order.order_number}")
    
    await db.commit()

async def create_wishlist_and_cart_items(db: AsyncSession, customers_map: Dict[str, Customer]):
    """Create wishlist and cart items"""
    print("Creating wishlist and cart items...")
    
    # Get all products
    products_result = await db.execute(select(Product))
    products = products_result.scalars().all()
    
    if not products:
        print("No products found, skipping wishlist/cart items...")
        return
    
    customers = list(customers_map.values())
    
    # Check if we have customers
    if not customers:
        print("No customers found, skipping wishlist/cart items...")
        return
    
    # Create wishlist items
    for customer in customers:
        for _ in range(random.randint(1, 5)):
            product = random.choice(products)
            wishlist_item = WishlistItem(
                customer_id=customer.id,
                product_id=product.id
            )
            db.add(wishlist_item)
    
    # Create cart items
    for customer in customers:
        for _ in range(random.randint(0, 3)):
            product = random.choice(products)
            cart_item = CartItem(
                customer_id=customer.id,
                product_id=product.id,
                quantity=random.randint(1, 3)
            )
            db.add(cart_item)
    
    await db.commit()
    print("Created wishlist and cart items")

async def create_coupons(db: AsyncSession):
    """Create sample coupons"""
    print("Creating coupons...")
    
    coupons_data = [
        {
            "code": "WELCOME10",
            "name": "Welcome Discount",
            "description": "10% off for new customers",
            "discount_type": "percentage",
            "discount_value": Decimal("10.00"),
            "minimum_order_amount": Decimal("50.00"),
            "usage_limit": 100
        },
        {
            "code": "SAVE20",
            "name": "Summer Sale",
            "description": "20% off on selected items",
            "discount_type": "percentage",
            "discount_value": Decimal("20.00"),
            "minimum_order_amount": Decimal("100.00"),
            "usage_limit": 50
        },
        {
            "code": "FREESHIP",
            "name": "Free Shipping",
            "description": "Free shipping on orders over $75",
            "discount_type": "fixed_amount",
            "discount_value": Decimal("9.99"),
            "minimum_order_amount": Decimal("75.00"),
            "usage_limit": 200
        }
    ]
    
    for coupon_data in coupons_data:
        # Check if coupon already exists
        existing_coupon = await db.execute(
            select(Coupon).where(Coupon.code == coupon_data["code"])
        )
        existing_coupon = existing_coupon.scalar_one_or_none()
        
        if existing_coupon:
            print(f"Coupon {coupon_data['code']} already exists, skipping...")
        else:
            coupon = Coupon(**coupon_data)
            db.add(coupon)
            print(f"Created coupon: {coupon_data['code']}")
    
    await db.commit()
    print("Created coupons")

async def main():
    """Main seeding function"""
    print("🚀 Starting database seeding...")
    print("=" * 50)
    
    async with engine.begin() as conn:
        # Create all tables if they don't exist
        from app.models.chat import Base
        from app.models.ecommerce import Base as EcommerceBase
        await conn.run_sync(Base.metadata.create_all)
        await conn.run_sync(EcommerceBase.metadata.create_all)
    
    async for db in get_db():
        try:
            # Create users
            users_map = await create_users(db)
            
            # Create categories
            categories_map = await create_categories(db)
            
            # Create sellers
            sellers_map = await create_sellers(db, users_map)
            
            # Create customers
            customers_map = await create_customers(db, users_map)
            
            # Create addresses
            await create_addresses(db, customers_map, sellers_map)
            
            # Create products
            await create_products(db, categories_map, sellers_map)
            
            # Create orders and reviews
            await create_orders_and_reviews(db, customers_map, sellers_map)
            
            # Create wishlist and cart items
            await create_wishlist_and_cart_items(db, customers_map)
            
            # Create coupons
            await create_coupons(db)
            
            # Create sample conversations
            # await create_sample_conversations(db, users_map)
            
            print("\n" + "=" * 50)
            print("✅ Database seeding completed successfully!")
            print("\n📊 Summary:")
            print(f"   • Users: {len(users_map)}")
            print(f"   • Categories: {len(categories_map)}")
            print(f"   • Sellers: {len(sellers_map)}")
            print(f"   • Customers: {len(customers_map)}")
            print(f"   • Products: {len(PRODUCTS_DATA)}")
            print(f"   • Orders: 20")
            print(f"   • Coupons: 3")
            print("\n🔑 Default passwords:")
            print("   • Admin users: admin123")
            print("   • Seller users: seller123")
            print("   • Customer users: customer123")
            print("\n🌐 You can now start your application!")
            
        except Exception as e:
            print(f"❌ Error during seeding: {e}")
            await db.rollback()
            raise
        finally:
            break

if __name__ == "__main__":
    asyncio.run(main())

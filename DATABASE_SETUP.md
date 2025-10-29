# Database Setup Guide

This guide explains how to set up the database for the AI Chat API, including running migrations and seeding initial data.

## Prerequisites

-   PostgreSQL database server running
-   Python 3.8+ with pip
-   Environment variables configured (see `env.example`)

## Quick Setup

The easiest way to set up the database is to use the comprehensive setup script:

```bash
python setup_database.py
```

This script will:

1. Check and install dependencies
2. Verify database connection
3. Run all migrations
4. Seed the database with initial users

## Manual Setup

If you prefer to run each step manually, follow these instructions:

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Migrations

#### Initialize Alembic (first time only)

```bash
python manage_migrations.py init
```

#### Create Initial Migration

```bash
python manage_migrations.py create-initial
```

#### Apply Migrations

```bash
python manage_migrations.py upgrade
```

### 3. Seed Database

```bash
python seed_users.py
```

## Migration Management

The `manage_migrations.py` script provides several useful commands:

```bash
# Show migration history
python manage_migrations.py history

# Show current migration
python manage_migrations.py current

# Create new migration
python manage_migrations.py create -m "Add new feature"

# Downgrade one migration
python manage_migrations.py downgrade

# Get help
python manage_migrations.py help
```

## Database Schema

The initial migration creates the following tables:

### Users Table

-   `id`: Primary key
-   `username`: Unique username
-   `email`: Unique email address
-   `full_name`: User's full name
-   `hashed_password`: Bcrypt hashed password
-   `is_active`: Account status
-   `is_superuser`: Admin privileges
-   `created_at`: Account creation timestamp
-   `updated_at`: Last update timestamp

### Conversations Table

-   `id`: Primary key
-   `user_id`: Foreign key to users table
-   `title`: Conversation title
-   `created_at`: Conversation creation timestamp
-   `updated_at`: Last update timestamp

### Messages Table

-   `id`: Primary key
-   `conversation_id`: Foreign key to conversations table
-   `role`: Message role (user, assistant, system)
-   `content`: Message content
-   `message_metadata`: JSON metadata for tool calls, function results, etc.
-   `created_at`: Message creation timestamp

## Initial Users

The seed script creates the following sample users:

| Username   | Email                  | Full Name     | Role         |
| ---------- | ---------------------- | ------------- | ------------ |
| admin      | admin@example.com      | Administrator | Superuser    |
| john_doe   | john.doe@example.com   | John Doe      | Regular User |
| jane_smith | jane.smith@example.com | Jane Smith    | Regular User |
| test_user  | test@example.com       | Test User     | Regular User |
| demo_user  | demo@example.com       | Demo User     | Regular User |

**Default password for all users: `password123`**

⚠️ **IMPORTANT**: Change these passwords in production!

## Environment Variables

Make sure these environment variables are set in your `.env` file:

```env
DATABASE_URL=postgresql://username:password@localhost/dbname
POSTGRES_USER=your_username
POSTGRES_PASSWORD=your_password
POSTGRES_DB=your_database_name
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

## Troubleshooting

### Common Issues

#### 1. "No module named 'alembic'"

```bash
pip install alembic
```

#### 2. "psycopg2-binary installation failed"

On Windows, you might need PostgreSQL development tools. Alternative solutions:

-   Use Docker (recommended)
-   Install PostgreSQL with development headers
-   Use a different database adapter

#### 3. "Database connection failed"

-   Check if PostgreSQL is running
-   Verify connection string in environment variables
-   Ensure database exists and is accessible
-   Check firewall settings

#### 4. "Migration already applied"

This is normal if you've run migrations before. The script will handle this gracefully.

### Getting Help

If you encounter issues:

1. Check the error messages for specific details
2. Verify your environment variables
3. Ensure PostgreSQL is running and accessible
4. Check the migration history: `python manage_migrations.py history`

## Production Considerations

-   Change default passwords immediately
-   Use strong, unique passwords for each user
-   Consider using environment-specific migration strategies
-   Backup your database before running migrations
-   Test migrations in a staging environment first

## File Structure

```
ai-chat-api/
├── alembic/                    # Migration files
│   ├── env.py                  # Alembic environment config
│   ├── script.py.mako          # Migration template
│   └── versions/               # Migration versions
│       └── 001_initial_schema.py
├── alembic.ini                 # Alembic configuration
├── manage_migrations.py        # Migration management script
├── setup_database.py           # Comprehensive setup script
├── seed_users.py               # User seeding script
└── DATABASE_SETUP.md           # This file
```

## Next Steps

After setting up the database:

1. Start the FastAPI application: `python run_local.py`
2. Test the API endpoints
3. Create additional users as needed
4. Monitor database performance and adjust indexes if necessary

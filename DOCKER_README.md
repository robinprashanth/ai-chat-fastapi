# Docker Setup for AI Chat FastAPI

This document explains how to run the AI Chat FastAPI application using Docker.

## Prerequisites

- Docker and Docker Compose installed
- API keys for the LLM providers you want to use

## Quick Start

### Option 1: Using Docker Compose (Recommended)

1. **Copy the environment template:**
   ```bash
   cp env.template .env
   ```

2. **Edit the `.env` file** and add your API keys:
   ```bash
   # Required: Add at least one API key
   OPENAI_API_KEY=your_actual_openai_api_key
   GOOGLE_API_KEY=your_actual_google_api_key
   # ... add other API keys as needed
   
   # Security: Change the secret key
   SECRET_KEY=your_secure_secret_key_here
   ```

3. **Start the services:**
   ```bash
   docker-compose up -d
   ```

4. **Access the API:**
   - API Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

### Option 2: Using Docker directly

1. **Set environment variables:**
   ```bash
   export OPENAI_API_KEY="your_actual_openai_api_key"
   export SECRET_KEY="your_secure_secret_key_here"
   # ... set other environment variables as needed
   ```

2. **Run the container:**
   ```bash
   docker run -p 8000:8000 \
     -e OPENAI_API_KEY="$OPENAI_API_KEY" \
     -e SECRET_KEY="$SECRET_KEY" \
     -e DATABASE_URL="postgresql://postgres:postgres@host.docker.internal:5432/ai_chat_db" \
     -e REDIS_URL="redis://host.docker.internal:6379" \
     fast-api-server
   ```

## Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `OPENAI_API_KEY` | OpenAI API key | No* | - |
| `ANTHROPIC_API_KEY` | Anthropic API key | No* | - |
| `GOOGLE_API_KEY` | Google Gemini API key | No* | - |
| `GROQ_API_KEY` | Groq API key | No* | - |
| `OPENROUTER_API_KEY` | OpenRouter API key | No* | - |
| `SECRET_KEY` | Secret key for JWT tokens | Yes | - |
| `DATABASE_URL` | PostgreSQL connection string | Yes | - |
| `REDIS_URL` | Redis connection string | Yes | - |
| `ALGORITHM` | JWT algorithm | No | HS256 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | JWT token expiry | No | 30 |
| `DEBUG` | Debug mode | No | True |

*At least one API key is required for the application to function.

## Services Included

When using `docker-compose up`, the following services are started:

- **PostgreSQL** (port 5432): Database for storing chat data
- **Redis** (port 6379): Caching and session storage
- **AI Chat API** (port 8000): The main FastAPI application

## Stopping the Services

```bash
docker-compose down
```

To also remove volumes (this will delete all data):
```bash
docker-compose down -v
```

## Troubleshooting

### Container won't start
- Check that all required environment variables are set
- Ensure ports 8000, 5432, and 6379 are available
- Check Docker logs: `docker-compose logs ai_chat_api`

### Database connection issues
- Ensure PostgreSQL container is healthy: `docker-compose ps`
- Check database logs: `docker-compose logs postgres`

### API key issues
- Verify your API keys are correct
- Check that the API keys have sufficient credits/quota
- Review the application logs for specific error messages

## Development

For development with hot reload:

```bash
docker-compose up
```

The application will automatically reload when you make changes to the source code.

## Production

For production deployment:

1. Set `DEBUG=False` in your environment variables
2. Use a strong `SECRET_KEY`
3. Configure proper database and Redis URLs
4. Consider using a reverse proxy (nginx) in front of the application
5. Set up proper logging and monitoring

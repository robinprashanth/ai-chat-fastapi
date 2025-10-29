from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from app.api.router import api_router
from app.core.config import settings
from app.core.database import engine
from app.core.logging import get_logger
from app.models.chat import Base

# Get logger for main application
logger = get_logger(__name__)

# Database tables will be created by Alembic migrations
# Base.metadata.create_all(bind=engine)  # Commented out - use migrations instead

logger.info("Starting AI Chat API application...")

# Create FastAPI app
app = FastAPI(
    title="AI Chat API",
    description="A FastAPI-based AI chat application with agent capabilities",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

logger.info("FastAPI application created successfully")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger.info("CORS middleware configured")

# Include API router
app.include_router(api_router, prefix="/api/v1")
logger.info("API router included with prefix /api/v1")

# Root endpoint
@app.get("/", response_class=HTMLResponse)
async def root():
    logger.info("Root endpoint accessed")
    return """
    <html>
        <head>
            <title>AI Chat API</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .container { max-width: 800px; margin: 0 auto; }
                .endpoint { background: #f5f5f5; padding: 15px; margin: 10px 0; border-radius: 5px; }
                .method { font-weight: bold; color: #007bff; }
                .url { font-family: monospace; background: #e9ecef; padding: 2px 6px; border-radius: 3px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🤖 AI Chat API</h1>
                <p>Welcome to the AI Chat API! This is a FastAPI-based application that provides ChatGPT-like functionality with agent capabilities.</p>
                
                <h2> Getting Started</h2>
                <p>To use this API:</p>
                <ol>
                    <li>Register a new user at <span class="url">POST /api/v1/auth/register</span></li>
                    <li>Login to get an access token at <span class="url">POST /api/v1/auth/login</span></li>
                    <li>Use the token to authenticate your requests</li>
                    <li>Start chatting at <span class="url">POST /api/v1/chat/chat</span></li>
                </ol>
                
                <h2>📚 API Documentation</h2>
                <div class="endpoint">
                    <p><span class="method">Interactive Docs:</span> <a href="/docs">Swagger UI</a></p>
                    <p><span class="method">Alternative Docs:</span> <a href="/redoc">ReDoc</a></p>
                </div>
                
                <h2>🔧 Key Features</h2>
                <ul>
                    <li><strong>AI Agents:</strong> Powered by OpenAI with tool usage capabilities</li>
                    <li><strong>Memory:</strong> Persistent conversation history</li>
                    <li><strong>Tools:</strong> Weather, web search, and calculation capabilities</li>
                    <li><strong>Authentication:</strong> JWT-based user management</li>
                    <li><strong>Real-time Chat:</strong> WebSocket support for live conversations</li>
                </ul>
                
                <h2>🛠️ Available Tools</h2>
                <ul>
                    <li><strong>Weather:</strong> Get current weather for any location</li>
                    <li><strong>Web Search:</strong> Search for current information</li>
                    <li><strong>Calculator:</strong> Perform mathematical calculations</li>
                </ul>
                
                <h2>📝 Example Usage</h2>
                <div class="endpoint">
                    <p><strong>Chat with tools:</strong></p>
                    <p><code>{"message": "What's the weather like in Paris?", "use_tools": true}</code></p>
                </div>
                
                <div class="endpoint">
                    <p><strong>Regular chat:</strong></p>
                    <p><code>{"message": "Tell me a joke about programming"}</code></p>
                </div>
            </div>
        </body>
    </html>
    """

# Health check endpoint
@app.get("/health")
async def health_check():
    logger.info("Health check endpoint accessed")
    return {"status": "healthy", "service": "AI Chat API"}

# Startup event
@app.on_event("startup")
async def startup_event():
    logger.info(" AI Chat API starting up...")
    logger.info(f"Environment: {'Development' if settings.debug else 'Production'}")
    logger.info(f"Database URL configured: {'Yes' if hasattr(settings, 'database_url') and settings.database_url else 'No'}")
    logger.info(f"Redis URL configured: {settings.redis_url}")
    logger.info(" AI Chat API startup completed")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("🛑 AI Chat API shutting down...")
    logger.info(" AI Chat API shutdown completed")

def main():
    """Main function to run the application."""
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )

if __name__ == "__main__":
    main()

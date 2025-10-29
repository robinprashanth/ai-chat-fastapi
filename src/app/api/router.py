from fastapi import APIRouter
from app.api.endpoints import chat, auth, scraping, crawl, admin_chat

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(scraping.router, prefix="/scraping", tags=["web-scraping"])
api_router.include_router(crawl.router, prefix="/crawl", tags=["web-crawling"])
api_router.include_router(admin_chat.router, prefix="/chat", tags=["admin-chat"])

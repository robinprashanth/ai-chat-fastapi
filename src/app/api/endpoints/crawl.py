"""
Crawl API endpoints for web crawling using crawl4ai
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel, HttpUrl
from app.core.database import get_db
from app.core.auth import get_current_user
from app.core.logging import get_logger
from app.models.chat import User
from app.services.crawl_service import CrawlService

# Get logger for crawl endpoints
logger = get_logger(__name__)

router = APIRouter()
crawl_service = CrawlService()


class CrawlRequest(BaseModel):
    """Request model for web crawling operations"""
    url: HttpUrl
    format_type: Optional[str] = "text"  # text, html, markdown, json, all


class CrawlMultipleRequest(BaseModel):
    """Request model for multiple URL crawling"""
    urls: List[HttpUrl]
    format_type: Optional[str] = "text"  # text, html, markdown, json, all


class CrawlResponse(BaseModel):
    """Response model for web crawling operations"""
    success: bool
    url: str
    title: Optional[str] = None
    content: Optional[str] = None
    data: Optional[dict] = None
    format: Optional[str] = None
    error: Optional[str] = None


class CrawlMultipleResponse(BaseModel):
    """Response model for multiple URL crawling"""
    success: bool
    urls: Optional[List[dict]] = None
    format: Optional[str] = None
    error: Optional[str] = None


@router.post("/crawl", response_model=CrawlResponse)
async def crawl_website(
    request: CrawlRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Crawl a single website using crawl4ai
    
    Available formats:
    - text: Plain text content
    - html: HTML content
    - markdown: Markdown content
    - json: Full structured data
    - all: Complete crawl data
    """
    logger.info(f"Website crawl request received from user {current_user.id} for URL: {request.url}")
    
    try:
        # Call the crawl service
        result = crawl_service.crawl_website(str(request.url), request.format_type)
        
        if result.get("success"):
            logger.info(f"Website crawl completed successfully for user {current_user.id}")
            
            return CrawlResponse(
                success=True,
                url=result.get("url", str(request.url)),
                title=result.get("title"),
                content=result.get("content"),
                data=result.get("data"),
                format=result.get("format")
            )
        else:
            logger.error(f"Website crawl failed for user {current_user.id}: {result.get('error')}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Unknown error occurred")
            )
        
    except Exception as e:
        logger.error(f"Error in website crawl for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during website crawl: {str(e)}"
        )


@router.post("/crawl/multiple", response_model=CrawlMultipleResponse)
async def crawl_multiple_websites(
    request: CrawlMultipleRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Crawl multiple websites using crawl4ai
    
    Available formats:
    - text: Plain text content for each URL
    - html: HTML content for each URL
    - markdown: Markdown content for each URL
    - json: Full structured data for each URL
    - all: Complete crawl data for each URL
    """
    logger.info(f"Multiple website crawl request received from user {current_user.id} for {len(request.urls)} URLs")
    
    try:
        # Call the crawl service
        result = crawl_service.crawl_multiple_websites([str(url) for url in request.urls], request.format_type)
        
        if result.get("success"):
            logger.info(f"Multiple website crawl completed successfully for user {current_user.id}")
            
            return CrawlMultipleResponse(
                success=True,
                urls=result.get("urls"),
                format=result.get("format")
            )
        else:
            logger.error(f"Multiple website crawl failed for user {current_user.id}: {result.get('error')}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Unknown error occurred")
            )
        
    except Exception as e:
        logger.error(f"Error in multiple website crawl for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during multiple website crawl: {str(e)}"
        )


@router.post("/crawl/links", response_model=dict)
async def extract_links(
    request: CrawlRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Extract all links from a website
    """
    logger.info(f"Link extraction request received from user {current_user.id} for URL: {request.url}")
    
    try:
        # Call the crawl service
        result = crawl_service.extract_links(str(request.url))
        
        if result.get("success"):
            logger.info(f"Link extraction completed successfully for user {current_user.id}")
            return result
        else:
            logger.error(f"Link extraction failed for user {current_user.id}: {result.get('error')}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Unknown error occurred")
            )
        
    except Exception as e:
        logger.error(f"Error in link extraction for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during link extraction: {str(e)}"
        )


@router.post("/crawl/metadata", response_model=dict)
async def extract_metadata(
    request: CrawlRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Extract metadata from a website (title, description, keywords, etc.)
    """
    logger.info(f"Metadata extraction request received from user {current_user.id} for URL: {request.url}")
    
    try:
        # Call the crawl service
        result = crawl_service.extract_metadata(str(request.url))
        
        if result.get("success"):
            logger.info(f"Metadata extraction completed successfully for user {current_user.id}")
            return result
        else:
            logger.error(f"Metadata extraction failed for user {current_user.id}: {result.get('error')}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Unknown error occurred")
            )
        
    except Exception as e:
        logger.error(f"Error in metadata extraction for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during metadata extraction: {str(e)}"
        )

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel, HttpUrl
from app.core.database import get_db
from app.core.auth import get_current_user
from app.core.logging import get_logger
from app.models.chat import User
from app.services.scraping_service import ScrapingService

# Get logger for scraping endpoints
logger = get_logger(__name__)

router = APIRouter()
scraping_service = ScrapingService()


class ScrapingRequest(BaseModel):
    """Request model for web scraping operations"""
    operation: str = "extract_content"  # Default operation
    url: HttpUrl
    urls: Optional[List[HttpUrl]] = None
    max_pages: Optional[int] = 10
    extract_type: Optional[str] = "text"  # all, text, html, markdown
    include_links: Optional[bool] = True
    include_images: Optional[bool] = True


class ScrapingResponse(BaseModel):
    """Response model for web scraping operations"""
    success: bool
    data: str
    operation: str
    url: str
    message: Optional[str] = None


@router.post("/scrape", response_model=ScrapingResponse)
async def scrape_website(
    request: ScrapingRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Scrape a website using crawl4ai
    
    Available operations:
    - extract_content: Extract text, HTML, or markdown content
    - extract_links: Extract all links from the page
    - extract_metadata: Extract metadata (title, description, etc.)
    - scrape_single: Comprehensive scraping with all information
    - scrape_multiple: Scrape multiple URLs (requires urls parameter)
    """
    logger.info(f"Web scraping request received from user {current_user.id} for operation: {request.operation}")
    
    try:
        # Prepare arguments for the crawl4ai tool
        arguments = {
            "operation": request.operation,
            "url": str(request.url),
            "max_pages": request.max_pages,
            "extract_type": request.extract_type,
            "include_links": request.include_links,
            "include_images": request.include_images
        }
        
        # Add URLs list for multiple scraping operations
        if request.operation == "scrape_multiple" and request.urls:
            arguments["urls"] = [str(url) for url in request.urls]
        
        logger.info(f"Executing crawl4ai tool with arguments: {arguments}")
        
        # Execute the scraping operation using the service
        if request.operation == "extract_content":
            result = scraping_service.extract_content(str(request.url), request.extract_type)
        elif request.operation == "extract_links":
            result = scraping_service.extract_links(str(request.url))
        elif request.operation == "extract_metadata":
            result = scraping_service.extract_metadata(str(request.url))
        elif request.operation == "scrape_single":
            result = scraping_service.scrape_website(str(request.url), request.extract_type, request.include_links, True)
        elif request.operation == "scrape_multiple":
            if request.urls:
                result = scraping_service.scrape_multiple_urls([str(url) for url in request.urls], request.extract_type)
            else:
                result = "Error: URLs list is required for multiple scraping"
        else:
            result = f"Error: Unknown operation '{request.operation}'"
        
        logger.info(f"Web scraping completed successfully for user {current_user.id}")
        
        return ScrapingResponse(
            success=True,
            data=result,
            operation=request.operation,
            url=str(request.url),
            message="Scraping completed successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in web scraping for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Error during web scraping: {str(e)}"
        )


@router.post("/scrape/content", response_model=ScrapingResponse)
async def extract_content(
    request: ScrapingRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Extract content from a website (text, HTML, or markdown)
    """
    logger.info(f"Content extraction request received from user {current_user.id} for URL: {request.url}")
    
    try:
        result = scraping_service.extract_content(str(request.url), request.extract_type or "text")
        
        logger.info(f"Content extraction completed successfully for user {current_user.id}")
        
        return ScrapingResponse(
            success=True,
            data=result,
            operation="extract_content",
            url=str(request.url),
            message=f"Content extracted successfully (type: {request.extract_type})"
        )
        
    except Exception as e:
        logger.error(f"Error in content extraction for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Error during content extraction: {str(e)}"
        )


@router.post("/scrape/links", response_model=ScrapingResponse)
async def extract_links(
    request: ScrapingRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Extract all links from a website
    """
    logger.info(f"Link extraction request received from user {current_user.id} for URL: {request.url}")
    
    try:
        result = scraping_service.extract_links(str(request.url))
        
        logger.info(f"Link extraction completed successfully for user {current_user.id}")
        
        return ScrapingResponse(
            success=True,
            data=result,
            operation="extract_links",
            url=str(request.url),
            message="Links extracted successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in link extraction for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Error during link extraction: {str(e)}"
        )


@router.post("/scrape/metadata", response_model=ScrapingResponse)
async def extract_metadata(
    request: ScrapingRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Extract metadata from a website (title, description, keywords, etc.)
    """
    logger.info(f"Metadata extraction request received from user {current_user.id} for URL: {request.url}")
    
    try:
        result = scraping_service.extract_metadata(str(request.url))
        
        logger.info(f"Metadata extraction completed successfully for user {current_user.id}")
        
        return ScrapingResponse(
            success=True,
            data=result,
            operation="extract_metadata",
            url=str(request.url),
            message="Metadata extracted successfully"
        )
        
    except Exception as e:
        logger.error(f"Error in metadata extraction for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Error during metadata extraction: {str(e)}"
        )


@router.post("/scrape/multiple", response_model=ScrapingResponse)
async def scrape_multiple_urls(
    request: ScrapingRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Scrape multiple URLs simultaneously
    """
    if not request.urls:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="URLs list is required for multiple scraping"
        )
    
    logger.info(f"Multiple URL scraping request received from user {current_user.id} for {len(request.urls)} URLs")
    
    try:
        result = scraping_service.scrape_multiple_urls([str(url) for url in request.urls], request.extract_type)
        
        logger.info(f"Multiple URL scraping completed successfully for user {current_user.id}")
        
        return ScrapingResponse(
            success=True,
            data=result,
            operation="scrape_multiple",
            url=f"Multiple URLs ({len(request.urls)} total)",
            message=f"Successfully scraped {len(request.urls)} URLs"
        )
        
    except Exception as e:
        logger.error(f"Error in multiple URL scraping for user {current_user.id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Error during multiple URL scraping: {str(e)}"
        )

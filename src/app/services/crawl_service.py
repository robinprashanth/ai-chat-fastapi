"""
Simple Crawl4AI Service for web scraping
Based on official crawl4ai documentation and examples
"""

import asyncio
import json
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse
from app.core.logging import get_logger

# Import crawl4ai
try:
    from crawl4ai import AsyncWebCrawler
    CRAWL4AI_AVAILABLE = True
except ImportError:
    CRAWL4AI_AVAILABLE = False
    print("Warning: crawl4ai not available")

logger = get_logger(__name__)


class CrawlService:
    """Simple service for web crawling using crawl4ai"""
    
    def __init__(self):
        self.logger = logger
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def _run_async_in_thread(self, coro):
        """Run an async coroutine in a separate thread to avoid event loop conflicts"""
        try:
            result = None
            exception = None
            
            def run_coro():
                nonlocal result, exception
                try:
                    # Create a new event loop for this thread
                    new_loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(new_loop)
                    result = new_loop.run_until_complete(coro)
                except Exception as e:
                    exception = e
                finally:
                    new_loop.close()
            
            # Run in a separate thread
            import threading
            thread = threading.Thread(target=run_coro)
            thread.start()
            thread.join(timeout=120)  # 2 minute timeout
            
            if thread.is_alive():
                self.logger.error("Thread execution timed out")
                return {"error": "Operation timed out"}
            
            if exception:
                raise exception
            
            return result
                
        except Exception as e:
            self.logger.error(f"Error in thread-based async execution: {str(e)}", exc_info=True)
            return {"error": str(e)}
    
    async def _crawl_single_url(self, url: str) -> Dict[str, Any]:
        """Crawl a single URL using crawl4ai"""
        try:
            self.logger.info(f"Crawling URL: {url}")
            
            async with AsyncWebCrawler() as crawler:
                # Simple crawl using the basic arun method
                result = await crawler.arun(url)
                
                # The result is a CrawlResultContainer, we need to get the first result
                if hasattr(result, '_results') and result._results:
                    crawl_result = result._results[0]
                else:
                    # Fallback: try to access result directly
                    crawl_result = result
                
                # Extract the data we need from the CrawlResult
                crawl_data = {
                    "url": url,
                    "success": True,
                    "title": getattr(crawl_result, 'title', ''),
                    "text": getattr(crawl_result, 'text', '') or getattr(crawl_result, 'markdown', ''),  # Use markdown as text fallback
                    "html": getattr(crawl_result, 'html', ''),
                    "markdown": getattr(crawl_result, 'markdown', ''),
                    "links": list(getattr(crawl_result, 'links', [])) if hasattr(crawl_result, 'links') else [],
                    "metadata": {
                        "title": getattr(crawl_result, 'title', ''),
                        "description": getattr(crawl_result, 'description', ''),
                        "keywords": getattr(crawl_result, 'keywords', ''),
                        "author": getattr(crawl_result, 'author', ''),
                        "language": getattr(crawl_result, 'language', ''),
                    }
                }
                
                self.logger.info(f"Successfully crawled URL: {url}")
                return crawl_data
                
        except Exception as e:
            self.logger.error(f"Error crawling URL {url}: {str(e)}", exc_info=True)
            return {
                "url": url,
                "success": False,
                "error": str(e)
            }
    
    async def _crawl_multiple_urls(self, urls: List[str]) -> List[Dict[str, Any]]:
        """Crawl multiple URLs using crawl4ai"""
        try:
            self.logger.info(f"Crawling {len(urls)} URLs")
            
            async with AsyncWebCrawler() as crawler:
                # Use arun_many for multiple URLs
                results = await crawler.arun_many(urls)
                
                crawl_data = []
                for url, result in zip(urls, results):
                    # The result is a CrawlResultContainer, we need to get the first result
                    if hasattr(result, '_results') and result._results:
                        crawl_result = result._results[0]
                    else:
                        # Fallback: try to access result directly
                        crawl_result = result
                    
                    data = {
                        "url": url,
                        "success": True,
                        "title": getattr(crawl_result, 'title', ''),
                        "text": getattr(crawl_result, 'text', '') or getattr(crawl_result, 'markdown', ''),  # Use markdown as text fallback
                        "html": getattr(crawl_result, 'html', ''),
                        "markdown": getattr(crawl_result, 'markdown', ''),
                        "links": list(getattr(crawl_result, 'links', [])) if hasattr(crawl_result, 'links') else [],
                        "metadata": {
                            "title": getattr(crawl_result, 'title', ''),
                            "description": getattr(crawl_result, 'description', ''),
                            "keywords": getattr(crawl_result, 'keywords', ''),
                            "author": getattr(crawl_result, 'author', ''),
                            "language": getattr(crawl_result, 'language', ''),
                        }
                    }
                    crawl_data.append(data)
                
                self.logger.info(f"Successfully crawled {len(urls)} URLs")
                return crawl_data
                
        except Exception as e:
            self.logger.error(f"Error crawling multiple URLs: {str(e)}", exc_info=True)
            return [{"url": url, "success": False, "error": str(e)} for url in urls]
    
    def crawl_website(self, url: str, format_type: str = "text") -> Dict[str, Any]:
        """
        Crawl a single website and return formatted data
        
        Args:
            url: The URL to crawl
            format_type: "text", "html", "markdown", "json", or "all"
        
        Returns:
            Dictionary with crawled data
        """
        try:
            if not CRAWL4AI_AVAILABLE:
                return {
                    "success": False,
                    "error": "crawl4ai is not available"
                }
            
            if not self._is_valid_url(url):
                return {
                    "success": False,
                    "error": "Invalid URL format"
                }
            
            self.logger.info(f"Crawling website: {url} (format: {format_type})")
            
            # Run the async crawl in a thread
            result = self._run_async_in_thread(self._crawl_single_url(url))
            
            if "error" in result:
                return {
                    "success": False,
                    "error": result["error"]
                }
            
            # Format the response based on requested format
            if format_type == "text":
                return {
                    "success": True,
                    "url": url,
                    "title": result.get("title", ""),
                    "content": result.get("text", ""),
                    "format": "text"
                }
            elif format_type == "html":
                return {
                    "success": True,
                    "url": url,
                    "title": result.get("title", ""),
                    "content": result.get("html", ""),
                    "format": "html"
                }
            elif format_type == "markdown":
                return {
                    "success": True,
                    "url": url,
                    "title": result.get("title", ""),
                    "content": result.get("markdown", ""),
                    "format": "markdown"
                }
            elif format_type == "json":
                return {
                    "success": True,
                    "url": url,
                    "data": result,
                    "format": "json"
                }
            elif format_type == "all":
                return {
                    "success": True,
                    "url": url,
                    "data": result,
                    "format": "all"
                }
            else:
                return {
                    "success": False,
                    "error": f"Unsupported format type: {format_type}"
                }
                
        except Exception as e:
            self.logger.error(f"Error in crawl_website: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    def crawl_multiple_websites(self, urls: List[str], format_type: str = "text") -> Dict[str, Any]:
        """
        Crawl multiple websites and return formatted data
        
        Args:
            urls: List of URLs to crawl
            format_type: "text", "html", "markdown", "json", or "all"
        
        Returns:
            Dictionary with crawled data for all URLs
        """
        try:
            if not CRAWL4AI_AVAILABLE:
                return {
                    "success": False,
                    "error": "crawl4ai is not available"
                }
            
            # Validate URLs
            valid_urls = []
            for url in urls:
                if self._is_valid_url(url):
                    valid_urls.append(url)
                else:
                    return {
                        "success": False,
                        "error": f"Invalid URL format: {url}"
                    }
            
            if not valid_urls:
                return {
                    "success": False,
                    "error": "No valid URLs provided"
                }
            
            self.logger.info(f"Crawling {len(valid_urls)} websites (format: {format_type})")
            
            # Run the async crawl in a thread
            results = self._run_async_in_thread(self._crawl_multiple_urls(valid_urls))
            
            if isinstance(results, dict) and "error" in results:
                return {
                    "success": False,
                    "error": results["error"]
                }
            
            # Format the response based on requested format
            if format_type == "text":
                formatted_results = []
                for result in results:
                    formatted_results.append({
                        "url": result.get("url", ""),
                        "title": result.get("title", ""),
                        "content": result.get("text", ""),
                        "success": result.get("success", False)
                    })
                return {
                    "success": True,
                    "urls": formatted_results,
                    "format": "text"
                }
            elif format_type == "html":
                formatted_results = []
                for result in results:
                    formatted_results.append({
                        "url": result.get("url", ""),
                        "title": result.get("title", ""),
                        "content": result.get("html", ""),
                        "success": result.get("success", False)
                    })
                return {
                    "success": True,
                    "urls": formatted_results,
                    "format": "html"
                }
            elif format_type == "markdown":
                formatted_results = []
                for result in results:
                    formatted_results.append({
                        "url": result.get("url", ""),
                        "title": result.get("title", ""),
                        "content": result.get("markdown", ""),
                        "success": result.get("success", False)
                    })
                return {
                    "success": True,
                    "urls": formatted_results,
                    "format": "markdown"
                }
            elif format_type == "json":
                return {
                    "success": True,
                    "urls": results,
                    "format": "json"
                }
            elif format_type == "all":
                return {
                    "success": True,
                    "urls": results,
                    "format": "all"
                }
            else:
                return {
                    "success": False,
                    "error": f"Unsupported format type: {format_type}"
                }
                
        except Exception as e:
            self.logger.error(f"Error in crawl_multiple_websites: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    def extract_links(self, url: str) -> Dict[str, Any]:
        """
        Extract links from a website
        
        Args:
            url: The URL to extract links from
        
        Returns:
            Dictionary with extracted links
        """
        try:
            if not CRAWL4AI_AVAILABLE:
                return {
                    "success": False,
                    "error": "crawl4ai is not available"
                }
            
            if not self._is_valid_url(url):
                return {
                    "success": False,
                    "error": "Invalid URL format"
                }
            
            self.logger.info(f"Extracting links from: {url}")
            
            # Run the async crawl in a thread
            result = self._run_async_in_thread(self._crawl_single_url(url))
            
            if "error" in result:
                return {
                    "success": False,
                    "error": result["error"]
                }
            
            links = result.get("links", [])
            
            return {
                "success": True,
                "url": url,
                "links": links,
                "count": len(links)
            }
                
        except Exception as e:
            self.logger.error(f"Error extracting links: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    def extract_metadata(self, url: str) -> Dict[str, Any]:
        """
        Extract metadata from a website
        
        Args:
            url: The URL to extract metadata from
        
        Returns:
            Dictionary with extracted metadata
        """
        try:
            if not CRAWL4AI_AVAILABLE:
                return {
                    "success": False,
                    "error": "crawl4ai is not available"
                }
            
            if not self._is_valid_url(url):
                return {
                    "success": False,
                    "error": "Invalid URL format"
                }
            
            self.logger.info(f"Extracting metadata from: {url}")
            
            # Run the async crawl in a thread
            result = self._run_async_in_thread(self._crawl_single_url(url))
            
            if "error" in result:
                return {
                    "success": False,
                    "error": result["error"]
                }
            
            metadata = result.get("metadata", {})
            
            return {
                "success": True,
                "url": url,
                "metadata": metadata
            }
                
        except Exception as e:
            self.logger.error(f"Error extracting metadata: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }

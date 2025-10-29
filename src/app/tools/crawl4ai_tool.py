"""
Web scraping tool using crawl4ai package for extracting information from websites
"""

import asyncio
import json
import threading
import requests
from typing import Dict, Any, List
from urllib.parse import urlparse
from .base_tool import BaseTool
from app.core.logging import get_logger

# Try to import crawl4ai, but fall back to playwright if not available
try:
    from crawl4ai import AsyncWebCrawler, CrawlResult
    CRAWL4AI_AVAILABLE = True
except ImportError:
    CRAWL4AI_AVAILABLE = False
    print("Warning: crawl4ai not available, using playwright fallback")

# Try to import playwright for web scraping
try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Warning: playwright not available, using requests fallback")

# Get logger for crawl4ai tool
logger = get_logger(__name__)

# Global semaphore to limit concurrent Playwright operations
# Based on GitHub issue #188 recommendations
playwright_semaphore = asyncio.Semaphore(5)  # Limit to 5 concurrent operations


class Crawl4aiTool(BaseTool):
    """Tool for web scraping operations using crawl4ai"""
    
    @property
    def name(self) -> str:
        return "crawl4ai_scraping"
    
    @property
    def description(self) -> str:
        return "Extract comprehensive information from websites using crawl4ai including content, links, metadata, and structured data"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["scrape_single", "scrape_multiple", "extract_content", "extract_links", "extract_metadata"],
                    "description": "The web scraping operation to perform"
                },
                "url": {
                    "type": "string",
                    "description": "URL of the website to scrape (for single operations)"
                },
                "urls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of URLs to scrape (for multiple operations)"
                },
                "max_pages": {
                    "type": "integer",
                    "description": "Maximum number of pages to crawl (default: 10)"
                },
                "extract_type": {
                    "type": "string",
                    "enum": ["all", "text", "html", "markdown"],
                    "description": "Type of content to extract"
                },
                "include_links": {
                    "type": "boolean",
                    "description": "Whether to include links in the extraction"
                },
                "include_images": {
                    "type": "boolean",
                    "description": "Whether to include images in the extraction"
                }
            },
            "required": ["operation"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the crawl4ai web scraping tool"""
        try:
            operation = arguments.get("operation")
            logger.info(f"Executing crawl4ai tool with operation: {operation}")
            logger.debug(f"Arguments: {arguments}")
            
            if operation == "scrape_single":
                url = arguments.get("url", "")
                if not url:
                    logger.error("URL is required for scrape_single operation")
                    return "Error: URL is required for scrape_single operation"
                logger.info(f"Starting single URL scrape for: {url}")
                return self._scrape_single_url(url, arguments)
            
            elif operation == "scrape_multiple":
                urls = arguments.get("urls", [])
                if not urls:
                    logger.error("URLs list is required for scrape_multiple operation")
                    return "Error: URLs list is required for scrape_multiple operation"
                logger.info(f"Starting multiple URL scrape for {len(urls)} URLs")
                return self._scrape_multiple_urls(urls, arguments)
            
            elif operation == "extract_content":
                url = arguments.get("url", "")
                if not url:
                    logger.error("URL is required for extract_content operation")
                    return "Error: URL is required for extract_content operation"
                logger.info(f"Starting content extraction for: {url}")
                return self._extract_content(url, arguments)
            
            elif operation == "extract_links":
                url = arguments.get("url", "")
                if not url:
                    logger.error("URL is required for extract_links operation")
                    return "Error: URL is required for extract_links operation"
                logger.info(f"Starting link extraction for: {url}")
                return self._extract_links(url, arguments)
            
            elif operation == "extract_metadata":
                url = arguments.get("url", "")
                if not url:
                    logger.error("URL is required for extract_metadata operation")
                    return "Error: URL is required for extract_metadata operation"
                logger.info(f"Starting metadata extraction for: {url}")
                return self._extract_metadata(url, arguments)
            
            else:
                logger.error(f"Unknown operation: {operation}")
                return f"Error: Unknown operation '{operation}'"
                
        except Exception as e:
            logger.error(f"Crawl4ai scraping error: {str(e)}", exc_info=True)
            return f"Crawl4ai scraping error: {str(e)}"
    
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
            # Check if we're already in an async context
            try:
                loop = asyncio.get_running_loop()
                logger.info("Running in async context, using thread-based execution")
                # We're in an async context, run in a separate thread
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
                thread = threading.Thread(target=run_coro)
                thread.start()
                thread.join(timeout=120)  # 2 minute timeout
                
                if thread.is_alive():
                    logger.error("Thread execution timed out")
                    return "Error: Operation timed out"
                
                if exception:
                    raise exception
                
                return result
                
            except RuntimeError:
                # No running event loop, we can use asyncio.run
                logger.info("No running event loop, using asyncio.run")
                return asyncio.run(coro)
                
        except Exception as e:
            logger.error(f"Error in thread-based async execution: {str(e)}", exc_info=True)
            return f"Error: {str(e)}"
    
    async def _scrape_with_playwright(self, url: str, extract_type: str = "text") -> str:
        """Fallback method using playwright for web scraping with proper resource management"""
        try:
            logger.info(f"Using playwright fallback for URL: {url}")
            
            # Use semaphore to limit concurrent operations (based on GitHub issue #188)
            async with playwright_semaphore:
                # Use a more robust approach based on the GitHub issue solution
                async with async_playwright() as p:
                    # Launch browser with minimal resource usage
                    browser = await p.chromium.launch(
                    headless=True,
                    args=[
                        '--no-sandbox',
                        '--disable-setuid-sandbox',
                        '--disable-dev-shm-usage',
                        '--disable-accelerated-2d-canvas',
                        '--no-first-run',
                        '--no-zygote',
                        '--disable-gpu',
                        '--disable-background-timer-throttling',
                        '--disable-backgrounding-occluded-windows',
                        '--disable-renderer-backgrounding',
                        '--disable-features=TranslateUI',
                        '--disable-ipc-flooding-protection',
                        '--memory-pressure-off',
                        '--max_old_space_size=4096'
                    ]
                )
                
                try:
                    # Create a new page with specific settings
                    page = await browser.new_page()
                    
                    # Set viewport and user agent
                    await page.set_viewport_size({"width": 1280, "height": 720})
                    await page.set_extra_http_headers({
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                    })
                    
                    # Navigate with shorter timeout and different wait strategy
                    await page.goto(url, wait_until='domcontentloaded', timeout=15000)
                    
                    # Wait a bit for dynamic content
                    await page.wait_for_timeout(2000)
                    
                    if extract_type == "html":
                        content = await page.content()
                    elif extract_type == "text":
                        content = await page.text_content('body')
                    else:
                        content = await page.text_content('body')
                    
                    return content
                    
                finally:
                    # Ensure proper cleanup
                    try:
                        await browser.close()
                    except Exception as cleanup_error:
                        logger.warning(f"Browser cleanup error: {cleanup_error}")
                    
        except Exception as e:
            logger.error(f"Playwright error: {str(e)}")
            return f"Error fetching URL with Playwright: {str(e)}"
    
    def _scrape_with_playwright_sync(self, url: str, extract_type: str = "text") -> str:
        """Synchronous wrapper for playwright scraping"""
        try:
            # Use thread-based async execution for playwright
            return self._run_async_in_thread(self._scrape_with_playwright(url, extract_type))
        except Exception as e:
            logger.error(f"Error in playwright sync wrapper: {str(e)}")
            return f"Error: {str(e)}"
    
    def _scrape_with_requests(self, url: str, extract_type: str = "text") -> str:
        """Simple fallback method using requests for web scraping"""
        try:
            logger.info(f"Using requests fallback for URL: {url}")
            
            # Set up headers to mimic a browser
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }
            
            # Make the request with shorter timeout
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Get the content
            content = response.text
            
            if extract_type == "html":
                return content
            elif extract_type == "text":
                # Basic text extraction - remove HTML tags
                import re
                text = re.sub(r'<[^>]+>', '', content)
                text = re.sub(r'\s+', ' ', text).strip()
                return text
            else:
                return content
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {str(e)}")
            return f"Error fetching URL: {str(e)}"
        except Exception as e:
            logger.error(f"Error in requests fallback: {str(e)}")
            return f"Error: {str(e)}"
    
    def _scrape_single_url(self, url: str, arguments: Dict[str, Any]) -> str:
        """Scrape a single URL using crawl4ai or fallback to requests"""
        try:
            if not self._is_valid_url(url):
                return "Error: Invalid URL format"
            
            extract_type = arguments.get("extract_type", "text")
            
            # Try crawl4ai first if available
            if CRAWL4AI_AVAILABLE:
                try:
                    logger.info("Attempting to use crawl4ai for scraping")
                    max_pages = arguments.get("max_pages", 10)
                    include_links = arguments.get("include_links", True)
                    include_images = arguments.get("include_images", True)
                    
                    # Use thread-based async execution
                    result = self._run_async_in_thread(self._async_scrape_single(url, max_pages, extract_type, include_links, include_images))
                    return result
                except Exception as e:
                    logger.warning(f"crawl4ai failed, falling back to requests: {str(e)}")
            
            # Fallback to playwright
            if PLAYWRIGHT_AVAILABLE:
                logger.info("Using playwright fallback for scraping")
                content = self._scrape_with_playwright_sync(url, extract_type)
            else:
                logger.info("Using requests fallback for scraping")
                content = self._scrape_with_requests(url, extract_type)
            
            # Format the result
            output = []
            output.append(f"🌐 Web Scraping Results for: {url}")
            output.append("=" * 60)
            output.append(f"📄 URL: {url}")
            output.append(f"📊 Status: Success (using requests fallback)")
            
            if extract_type in ["all", "text"]:
                output.append(f"\n📝 Text Content:\n{content[:2000]}...")
            
            return "\n".join(output)
            
        except Exception as e:
            logger.error(f"Error scraping single URL: {str(e)}", exc_info=True)
            return f"Error scraping single URL: {str(e)}"
    
    def _scrape_multiple_urls(self, urls: List[str], arguments: Dict[str, Any]) -> str:
        """Scrape multiple URLs using crawl4ai or fallback to playwright"""
        try:
            # Validate URLs
            valid_urls = []
            for url in urls:
                if self._is_valid_url(url):
                    valid_urls.append(url)
                else:
                    return f"Error: Invalid URL format: {url}"
            
            if not valid_urls:
                return "Error: No valid URLs provided"
            
            extract_type = arguments.get("extract_type", "text")
            
            # Try crawl4ai first if available
            if CRAWL4AI_AVAILABLE:
                try:
                    logger.info("Attempting to use crawl4ai for multiple URL scraping")
                    max_pages = arguments.get("max_pages", 10)
                    include_links = arguments.get("include_links", True)
                    include_images = arguments.get("include_images", True)
                    
                    # Use thread-based async execution
                    result = self._run_async_in_thread(self._async_scrape_multiple(valid_urls, max_pages, extract_type, include_links, include_images))
                    return result
                except Exception as e:
                    logger.warning(f"crawl4ai failed, falling back to playwright: {str(e)}")
            
            # Fallback to playwright for multiple URLs
            logger.info("Using playwright fallback for multiple URL scraping")
            results = []
            for i, url in enumerate(valid_urls, 1):
                try:
                    if PLAYWRIGHT_AVAILABLE:
                        content = self._scrape_with_playwright_sync(url, extract_type)
                    else:
                        content = self._scrape_with_requests(url, extract_type)
                    
                    results.append(f"\n{'='*50}\nURL {i}: {url}\n{'='*50}")
                    results.append(f"📄 URL: {url}")
                    results.append(f"📊 Status: Success")
                    
                    if extract_type in ["all", "text"]:
                        results.append(f"\n📝 Text Content:\n{content[:1000]}...")
                    
                except Exception as e:
                    results.append(f"\n{'='*50}\nURL {i}: {url}\n{'='*50}")
                    results.append(f"❌ Error: {str(e)}")
            
            return "\n".join(results)
            
        except Exception as e:
            logger.error(f"Error scraping multiple URLs: {str(e)}", exc_info=True)
            return f"Error scraping multiple URLs: {str(e)}"
    
    def _extract_content(self, url: str, arguments: Dict[str, Any]) -> str:
        """Extract specific content from a URL using crawl4ai or fallback to requests"""
        try:
            if not self._is_valid_url(url):
                return "Error: Invalid URL format"
            
            extract_type = arguments.get("extract_type", "text")
            
            # Try crawl4ai first if available
            if CRAWL4AI_AVAILABLE:
                try:
                    logger.info("Attempting to use crawl4ai for content extraction")
                    result = self._run_async_in_thread(self._async_extract_content(url, extract_type))
                    return result
                except Exception as e:
                    logger.warning(f"crawl4ai failed, falling back to requests: {str(e)}")
            
            # Fallback to playwright
            if PLAYWRIGHT_AVAILABLE:
                logger.info("Using playwright fallback for content extraction")
                content = self._scrape_with_playwright_sync(url, extract_type)
            else:
                logger.info("Using requests fallback for content extraction")
                content = self._scrape_with_requests(url, extract_type)
            return content
            
        except Exception as e:
            logger.error(f"Error extracting content: {str(e)}", exc_info=True)
            return f"Error extracting content: {str(e)}"
    
    def _extract_links(self, url: str, arguments: Dict[str, Any]) -> str:
        """Extract links from a URL using crawl4ai or fallback to requests"""
        try:
            if not self._is_valid_url(url):
                return "Error: Invalid URL format"
            
            # Try crawl4ai first if available
            if CRAWL4AI_AVAILABLE:
                try:
                    logger.info("Attempting to use crawl4ai for link extraction")
                    result = self._run_async_in_thread(self._async_extract_links(url))
                    return result
                except Exception as e:
                    logger.warning(f"crawl4ai failed, falling back to requests: {str(e)}")
            
            # Fallback to playwright with link extraction
            if PLAYWRIGHT_AVAILABLE:
                logger.info("Using playwright fallback for link extraction")
                try:
                    content = self._scrape_with_playwright_sync(url, "html")
                    # Basic link extraction from HTML
                    import re
                    links = re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>([^<]*)</a>', content)
                    
                    output = []
                    for i, (href, text) in enumerate(links[:20], 1):
                        text = text.strip() or "No text"
                        output.append(f"{i}. {text}")
                        output.append(f"   URL: {href}")
                    
                    if len(links) > 20:
                        output.append(f"\n... and {len(links) - 20} more links")
                    
                    return "\n".join(output) if output else "No links found"
                    
                except Exception as e:
                    return f"Error extracting links: {str(e)}"
            else:
                logger.info("Using requests fallback for link extraction")
                try:
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                    }
                    response = requests.get(url, headers=headers, timeout=30)
                    response.raise_for_status()
                    
                    # Basic link extraction from HTML using regex
                    import re
                    links = re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>([^<]*)</a>', response.text)
                    
                    output = []
                    for i, (href, text) in enumerate(links[:20], 1):
                        text = text.strip() or "No text"
                        output.append(f"{i}. {text}")
                        output.append(f"   URL: {href}")
                    
                    if len(links) > 20:
                        output.append(f"\n... and {len(links) - 20} more links")
                    
                    return "\n".join(output) if output else "No links found"
                    
                except Exception as e:
                    return f"Error extracting links: {str(e)}"
            
        except Exception as e:
            logger.error(f"Error extracting links: {str(e)}", exc_info=True)
            return f"Error extracting links: {str(e)}"
    
    def _extract_metadata(self, url: str, arguments: Dict[str, Any]) -> str:
        """Extract metadata from a URL using crawl4ai or fallback to playwright"""
        try:
            if not self._is_valid_url(url):
                return "Error: Invalid URL format"
            
            # Try crawl4ai first if available
            if CRAWL4AI_AVAILABLE:
                try:
                    logger.info("Attempting to use crawl4ai for metadata extraction")
                    result = self._run_async_in_thread(self._async_extract_metadata(url))
                    return result
                except Exception as e:
                    logger.warning(f"crawl4ai failed, falling back to playwright: {str(e)}")
            
            # Fallback to playwright with metadata extraction
            if PLAYWRIGHT_AVAILABLE:
                logger.info("Using playwright fallback for metadata extraction")
                try:
                    content = self._scrape_with_playwright_sync(url, "html")
                    # Basic metadata extraction from HTML
                    import re
                    
                    metadata = {}
                    
                    # Extract title
                    title_match = re.search(r'<title[^>]*>([^<]+)</title>', content, re.IGNORECASE)
                    if title_match:
                        metadata['title'] = title_match.group(1).strip()
                    
                    # Extract meta tags
                    meta_tags = re.findall(r'<meta[^>]+name=["\']([^"\']+)["\'][^>]+content=["\']([^"\']+)["\']', content, re.IGNORECASE)
                    for name, content_value in meta_tags:
                        metadata[name.lower()] = content_value.strip()
                    
                    # Extract description
                    desc_match = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']', content, re.IGNORECASE)
                    if desc_match:
                        metadata['description'] = desc_match.group(1).strip()
                    
                    if metadata:
                        output = []
                        for key, value in metadata.items():
                            output.append(f"📋 {key.title()}: {value}")
                        return "\n".join(output)
                    else:
                        return "No metadata available"
                        
                except Exception as e:
                    return f"Error extracting metadata: {str(e)}"
            else:
                logger.info("Using requests fallback for metadata extraction")
                try:
                    content = self._scrape_with_requests(url, "html")
                    # Basic metadata extraction from HTML using regex
                    import re
                    
                    metadata = {}
                    
                    # Extract title
                    title_match = re.search(r'<title[^>]*>([^<]+)</title>', content, re.IGNORECASE)
                    if title_match:
                        metadata['title'] = title_match.group(1).strip()
                    
                    # Extract meta tags
                    meta_tags = re.findall(r'<meta[^>]+name=["\']([^"\']+)["\'][^>]+content=["\']([^"\']+)["\']', content, re.IGNORECASE)
                    for name, content_value in meta_tags:
                        metadata[name.lower()] = content_value.strip()
                    
                    # Extract description
                    desc_match = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']', content, re.IGNORECASE)
                    if desc_match:
                        metadata['description'] = desc_match.group(1).strip()
                    
                    if metadata:
                        output = []
                        for key, value in metadata.items():
                            output.append(f"📋 {key.title()}: {value}")
                        return "\n".join(output)
                    else:
                        return "No metadata available"
                        
                except Exception as e:
                    return f"Error extracting metadata: {str(e)}"
            
        except Exception as e:
            logger.error(f"Error extracting metadata: {str(e)}", exc_info=True)
            return f"Error extracting metadata: {str(e)}"
    
    async def _async_scrape_single(self, url: str, max_pages: int, extract_type: str, include_links: bool, include_images: bool) -> str:
        """Async method to scrape a single URL"""
        try:
            logger.info(f"Starting async scrape for URL: {url}")
            logger.debug(f"Parameters: max_pages={max_pages}, extract_type={extract_type}, include_links={include_links}, include_images={include_images}")
            
            async with AsyncWebCrawler() as crawler:
                # Configure the crawler
                crawler.max_pages = max_pages
                logger.debug(f"Configured crawler with max_pages: {max_pages}")
                
                # Run the crawler
                logger.info("Starting crawler.arun()...")
                result = await crawler.arun(url)
                logger.info("Crawler completed successfully")
                logger.debug(f"Result type: {type(result)}")
                logger.debug(f"Result attributes: {dir(result)}")
                
                return self._format_crawl_result(result, url, extract_type, include_links, include_images)
                
        except Exception as e:
            logger.error(f"Async scraping error: {str(e)}", exc_info=True)
            return f"Async scraping error: {str(e)}"
    
    async def _async_scrape_multiple(self, urls: List[str], max_pages: int, extract_type: str, include_links: bool, include_images: bool) -> str:
        """Async method to scrape multiple URLs"""
        try:
            async with AsyncWebCrawler() as crawler:
                # Configure the crawler
                crawler.max_pages = max_pages
                
                # Run the crawler for multiple URLs
                results = await crawler.arun_many(urls)
                
                formatted_results = []
                for i, (url, result) in enumerate(zip(urls, results), 1):
                    formatted_results.append(f"\n{'='*50}\nURL {i}: {url}\n{'='*50}")
                    formatted_results.append(self._format_crawl_result(result, url, extract_type, include_links, include_images))
                
                return "\n".join(formatted_results)
                
        except Exception as e:
            return f"Async multiple scraping error: {str(e)}"
    
    async def _async_extract_content(self, url: str, extract_type: str) -> str:
        """Async method to extract specific content"""
        try:
            async with AsyncWebCrawler() as crawler:
                result = await crawler.arun(url)
                
                if extract_type == "text":
                    return self._extract_text_content(result)
                elif extract_type == "html":
                    return self._extract_html_content(result)
                elif extract_type == "markdown":
                    return self._extract_markdown_content(result)
                else:
                    return self._extract_text_content(result)
                    
        except Exception as e:
            return f"Async content extraction error: {str(e)}"
    
    async def _async_extract_links(self, url: str) -> str:
        """Async method to extract links"""
        try:
            async with AsyncWebCrawler() as crawler:
                result = await crawler.arun(url)
                return self._extract_links_from_result(result, url)
                
        except Exception as e:
            return f"Async link extraction error: {str(e)}"
    
    async def _async_extract_metadata(self, url: str) -> str:
        """Async method to extract metadata"""
        try:
            async with AsyncWebCrawler() as crawler:
                result = await crawler.arun(url)
                return self._extract_metadata_from_result(result, url)
                
        except Exception as e:
            return f"Async metadata extraction error: {str(e)}"
    
    def _format_crawl_result(self, result: CrawlResult, url: str, extract_type: str, include_links: bool, include_images: bool) -> str:
        """Format the crawl result into a readable string"""
        try:
            logger.info(f"Formatting crawl result for URL: {url}")
            logger.debug(f"Extract type: {extract_type}, Include links: {include_links}, Include images: {include_images}")
            
            # The result is a CrawlResultContainer, we need to get the first result
            if hasattr(result, '_results') and result._results:
                crawl_result = result._results[0]
            else:
                # Fallback: try to access result directly
                crawl_result = result
            
            output = []
            output.append(f"🌐 Web Scraping Results for: {url}")
            output.append("=" * 60)
            
            # Basic information
            if hasattr(crawl_result, 'url') and crawl_result.url:
                output.append(f"📄 URL: {crawl_result.url}")
                logger.debug(f"Result URL: {crawl_result.url}")
            
            if hasattr(crawl_result, 'title') and crawl_result.title:
                output.append(f"📋 Title: {crawl_result.title}")
                logger.debug(f"Result title: {crawl_result.title}")
            
            if hasattr(crawl_result, 'status_code') and crawl_result.status_code:
                output.append(f"📊 Status Code: {crawl_result.status_code}")
                logger.debug(f"Result status code: {crawl_result.status_code}")
            
            # Content extraction - default to markdown for better readability
            if extract_type in ["all", "text"]:
                logger.info("Extracting text content (defaulting to markdown)...")
                text_content = self._extract_text_content(result)
                if text_content and text_content != "No text content available":
                    output.append(f"\n📝 Content (Markdown):\n{text_content[:1000]}...")
                    logger.info(f"Added text content to output (length: {len(text_content)})")
                else:
                    logger.warning("No text content available for output")
            
            if extract_type in ["all", "html"] and hasattr(crawl_result, 'html') and crawl_result.html:
                output.append(f"\n🔧 HTML Content (first 500 chars):\n{crawl_result.html[:500]}...")
                logger.debug(f"Added HTML content to output (length: {len(crawl_result.html)})")
            
            # Links
            if include_links:
                logger.info("Extracting links...")
                links_content = self._extract_links_from_result(result, url)
                if links_content and links_content != "No links found":
                    output.append(f"\n🔗 Links:\n{links_content}")
                    logger.info("Added links to output")
                else:
                    logger.warning("No links found for output")
            
            # Metadata
            logger.info("Extracting metadata...")
            metadata_content = self._extract_metadata_from_result(result, url)
            if metadata_content and metadata_content != "No metadata available":
                output.append(f"\n📋 Metadata:\n{metadata_content}")
                logger.info("Added metadata to output")
            else:
                logger.warning("No metadata available for output")
            
            final_output = "\n".join(output)
            logger.info(f"Formatted result complete, total length: {len(final_output)}")
            return final_output
            
        except Exception as e:
            logger.error(f"Error formatting result: {str(e)}", exc_info=True)
            return f"Error formatting result: {str(e)}"
    
    def _extract_text_content(self, result: CrawlResult) -> str:
        """Extract text content from crawl result - default to markdown"""
        try:
            logger.debug(f"Extracting text content from result type: {type(result)}")
            logger.debug(f"Result attributes: {[attr for attr in dir(result) if not attr.startswith('_')]}")
            
            # The result is a CrawlResultContainer, we need to get the first result
            if hasattr(result, '_results') and result._results:
                crawl_result = result._results[0]
            else:
                # Fallback: try to access result directly
                crawl_result = result
            
            # Check for markdown first (our preferred default)
            if hasattr(crawl_result, 'markdown') and crawl_result.markdown:
                logger.info(f"Found markdown content, length: {len(crawl_result.markdown)}")
                return crawl_result.markdown
            
            # Check for text attribute
            if hasattr(crawl_result, 'text') and crawl_result.text:
                logger.info(f"Found text content, length: {len(crawl_result.text)}")
                return crawl_result.text
            
            # Check for content attribute
            if hasattr(crawl_result, 'content') and crawl_result.content:
                logger.info(f"Found content, length: {len(crawl_result.content)}")
                return crawl_result.content
            
            # Check for other possible attributes
            for attr in ['body', 'html', 'raw_content']:
                if hasattr(crawl_result, attr):
                    attr_value = getattr(crawl_result, attr)
                    logger.debug(f"Result.{attr} exists: {attr_value is not None}")
                    if attr_value:
                        logger.info(f"Found content in {attr}, length: {len(attr_value)}")
                        return str(attr_value)
            
            logger.warning("No text content found in any expected attributes")
            return "No text content available"
            
        except Exception as e:
            logger.error(f"Error extracting text content: {str(e)}", exc_info=True)
            return "Error extracting text content"
    
    def _extract_html_content(self, result: CrawlResult) -> str:
        """Extract HTML content from crawl result"""
        try:
            # The result is a CrawlResultContainer, we need to get the first result
            if hasattr(result, '_results') and result._results:
                crawl_result = result._results[0]
            else:
                # Fallback: try to access result directly
                crawl_result = result
            
            if hasattr(crawl_result, 'html') and crawl_result.html:
                return crawl_result.html
            else:
                return "No HTML content available"
        except:
            return "Error extracting HTML content"
    
    def _extract_markdown_content(self, result: CrawlResult) -> str:
        """Extract markdown content from crawl result"""
        try:
            # The result is a CrawlResultContainer, we need to get the first result
            if hasattr(result, '_results') and result._results:
                crawl_result = result._results[0]
            else:
                # Fallback: try to access result directly
                crawl_result = result
            
            if hasattr(crawl_result, 'markdown') and crawl_result.markdown:
                return crawl_result.markdown
            else:
                return "No markdown content available"
        except:
            return "Error extracting markdown content"
    
    def _extract_links_from_result(self, result: CrawlResult, url: str) -> str:
        """Extract links from crawl result"""
        try:
            # The result is a CrawlResultContainer, we need to get the first result
            if hasattr(result, '_results') and result._results:
                crawl_result = result._results[0]
            else:
                # Fallback: try to access result directly
                crawl_result = result
            
            links = []
            
            # Try different possible attributes for links
            if hasattr(crawl_result, 'links') and crawl_result.links:
                links = list(crawl_result.links) if hasattr(crawl_result.links, '__iter__') else [crawl_result.links]
            elif hasattr(crawl_result, 'urls') and crawl_result.urls:
                links = list(crawl_result.urls) if hasattr(crawl_result.urls, '__iter__') else [crawl_result.urls]
            elif hasattr(crawl_result, 'hrefs') and crawl_result.hrefs:
                links = list(crawl_result.hrefs) if hasattr(crawl_result.hrefs, '__iter__') else [crawl_result.hrefs]
            
            if links:
                output = []
                for i, link in enumerate(links[:20], 1):  # Limit to 20 links
                    if isinstance(link, dict):
                        link_text = link.get('text', 'No text')
                        link_url = link.get('url', link.get('href', 'No URL'))
                    else:
                        link_text = str(link)
                        link_url = str(link)
                    
                    output.append(f"{i}. {link_text}")
                    output.append(f"   URL: {link_url}")
                
                if len(links) > 20:
                    output.append(f"\n... and {len(links) - 20} more links")
                
                return "\n".join(output)
            else:
                return "No links found"
                
        except Exception as e:
            return f"Error extracting links: {str(e)}"
    
    def _extract_metadata_from_result(self, result: CrawlResult, url: str) -> str:
        """Extract metadata from crawl result"""
        try:
            # The result is a CrawlResultContainer, we need to get the first result
            if hasattr(result, '_results') and result._results:
                crawl_result = result._results[0]
            else:
                # Fallback: try to access result directly
                crawl_result = result
            
            metadata = {}
            
            # Try to extract common metadata fields
            if hasattr(crawl_result, 'meta') and crawl_result.meta:
                metadata.update(crawl_result.meta)
            
            if hasattr(crawl_result, 'metadata') and crawl_result.metadata:
                metadata.update(crawl_result.metadata)
            
            # Add basic info if available
            if hasattr(crawl_result, 'title') and crawl_result.title:
                metadata['title'] = crawl_result.title
            
            if hasattr(crawl_result, 'description') and crawl_result.description:
                metadata['description'] = crawl_result.description
            
            if hasattr(crawl_result, 'keywords') and crawl_result.keywords:
                metadata['keywords'] = crawl_result.keywords
            
            if hasattr(crawl_result, 'author') and crawl_result.author:
                metadata['author'] = crawl_result.author
            
            if hasattr(crawl_result, 'language') and crawl_result.language:
                metadata['language'] = crawl_result.language
            
            if metadata:
                output = []
                for key, value in metadata.items():
                    output.append(f"📋 {key.title()}: {value}")
                return "\n".join(output)
            else:
                return "No metadata available"
                
        except Exception as e:
            return f"Error extracting metadata: {str(e)}"


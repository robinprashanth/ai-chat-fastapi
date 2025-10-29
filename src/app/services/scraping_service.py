"""
Web scraping service using crawl4ai directly
"""

import asyncio
import threading
import requests
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse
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

# Get logger for scraping service
logger = get_logger(__name__)

# Global semaphore to limit concurrent Playwright operations
playwright_semaphore = asyncio.Semaphore(5)  # Limit to 5 concurrent operations


class ScrapingService:
    """Service for web scraping operations using crawl4ai directly"""
    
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
            # Always use thread-based execution to avoid subprocess issues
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
                self.logger.error("Thread execution timed out")
                return "Error: Operation timed out"
            
            if exception:
                raise exception
            
            return result
                
        except Exception as e:
            self.logger.error(f"Error in thread-based async execution: {str(e)}", exc_info=True)
            return f"Error: {str(e)}"
    
    async def _scrape_with_playwright(self, url: str, extract_type: str = "text") -> str:
        """Fallback method using playwright for web scraping with proper resource management"""
        try:
            self.logger.info(f"Using playwright fallback for URL: {url}")
            
            # Use semaphore to limit concurrent operations
            async with playwright_semaphore:
                # Use a more robust approach to avoid subprocess issues
                try:
                    # Try to use playwright with minimal setup
                    async with async_playwright() as p:
                        # Launch browser with minimal resource usage and no subprocess issues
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
                                '--max_old_space_size=4096',
                                '--disable-web-security',
                                '--disable-features=VizDisplayCompositor'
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
                                self.logger.warning(f"Browser cleanup error: {cleanup_error}")
                                
                except NotImplementedError:
                    # If subprocess creation fails, fall back to requests
                    self.logger.warning("Playwright subprocess creation failed, falling back to requests")
                    return await self._scrape_with_requests_async(url, extract_type)
                        
        except Exception as e:
            self.logger.error(f"Playwright error: {str(e)}")
            return f"Error fetching URL with Playwright: {str(e)}"
    
    def _scrape_with_playwright_sync(self, url: str, extract_type: str = "text") -> str:
        """Synchronous wrapper for playwright scraping"""
        try:
            return self._run_async_in_thread(self._scrape_with_playwright(url, extract_type))
        except Exception as e:
            self.logger.error(f"Error in playwright sync wrapper: {str(e)}")
            return f"Error: {str(e)}"
    
    def _scrape_with_requests(self, url: str, extract_type: str = "text") -> str:
        """Simple fallback method using requests for web scraping"""
        try:
            self.logger.info(f"Using requests fallback for URL: {url}")
            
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
            self.logger.error(f"Request error: {str(e)}")
            return f"Error fetching URL: {str(e)}"
        except Exception as e:
            self.logger.error(f"Error in requests fallback: {str(e)}")
            return f"Error: {str(e)}"
    
    async def _scrape_with_requests_async(self, url: str, extract_type: str = "text") -> str:
        """Async version of requests fallback method"""
        try:
            self.logger.info(f"Using async requests fallback for URL: {url}")
            
            # Use aiohttp for async requests
            import aiohttp
            
            # Set up headers to mimic a browser
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }
            
            # Make the async request
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(url, headers=headers) as response:
                    response.raise_for_status()
                    content = await response.text()
            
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
                
        except Exception as e:
            self.logger.error(f"Error in async requests fallback: {str(e)}")
            return f"Error: {str(e)}"
    
    def extract_content(self, url: str, extract_type: str = "text") -> str:
        """Extract content from a URL"""
        try:
            if not self._is_valid_url(url):
                return "Error: Invalid URL format"
            
            self.logger.info(f"Extracting content from URL: {url} (type: {extract_type})")
            
            # Try crawl4ai first if available
            if CRAWL4AI_AVAILABLE:
                try:
                    self.logger.info("Attempting to use crawl4ai for content extraction")
                    result = self._run_async_in_thread(self._async_extract_content(url, extract_type))
                    if result and not result.startswith("Error"):
                        return result
                    else:
                        self.logger.warning(f"crawl4ai returned error, falling back to requests: {result}")
                except Exception as e:
                    self.logger.warning(f"crawl4ai failed, falling back to requests: {str(e)}")
            
            # Skip Playwright entirely and go straight to requests to avoid subprocess issues
            self.logger.info("Using requests fallback for content extraction (skipping Playwright)")
            content = self._scrape_with_requests(url, extract_type)
            
            return content
            
        except Exception as e:
            self.logger.error(f"Error extracting content: {str(e)}", exc_info=True)
            return f"Error extracting content: {str(e)}"
    
    def extract_links(self, url: str) -> str:
        """Extract links from a URL"""
        try:
            if not self._is_valid_url(url):
                return "Error: Invalid URL format"
            
            self.logger.info(f"Extracting links from URL: {url}")
            
            # Try crawl4ai first if available
            if CRAWL4AI_AVAILABLE:
                try:
                    self.logger.info("Attempting to use crawl4ai for link extraction")
                    result = self._run_async_in_thread(self._async_extract_links(url))
                    if result and not result.startswith("Error"):
                        return result
                    else:
                        self.logger.warning(f"crawl4ai returned error, falling back to requests: {result}")
                except Exception as e:
                    self.logger.warning(f"crawl4ai failed, falling back to requests: {str(e)}")
            
            # Skip Playwright and use requests directly
            self.logger.info("Using requests fallback for link extraction (skipping Playwright)")
            try:
                content = self._scrape_with_requests(url, "html")
                # Basic link extraction from HTML using regex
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
            
        except Exception as e:
            self.logger.error(f"Error extracting links: {str(e)}", exc_info=True)
            return f"Error extracting links: {str(e)}"
    
    def extract_metadata(self, url: str) -> str:
        """Extract metadata from a URL"""
        try:
            if not self._is_valid_url(url):
                return "Error: Invalid URL format"
            
            self.logger.info(f"Extracting metadata from URL: {url}")
            
            # Try crawl4ai first if available
            if CRAWL4AI_AVAILABLE:
                try:
                    self.logger.info("Attempting to use crawl4ai for metadata extraction")
                    result = self._run_async_in_thread(self._async_extract_metadata(url))
                    if result and not result.startswith("Error"):
                        return result
                    else:
                        self.logger.warning(f"crawl4ai returned error, falling back to requests: {result}")
                except Exception as e:
                    self.logger.warning(f"crawl4ai failed, falling back to requests: {str(e)}")
            
            # Skip Playwright and use requests directly
            self.logger.info("Using requests fallback for metadata extraction (skipping Playwright)")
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
            self.logger.error(f"Error extracting metadata: {str(e)}", exc_info=True)
            return f"Error extracting metadata: {str(e)}"
    
    def scrape_website(self, url: str, extract_type: str = "text", include_links: bool = True, include_metadata: bool = True) -> str:
        """Comprehensive website scraping"""
        try:
            if not self._is_valid_url(url):
                return "Error: Invalid URL format"
            
            self.logger.info(f"Comprehensive scraping of URL: {url}")
            
            # Try crawl4ai first if available
            if CRAWL4AI_AVAILABLE:
                try:
                    self.logger.info("Attempting to use crawl4ai for comprehensive scraping")
                    result = self._run_async_in_thread(self._async_scrape_comprehensive(url, extract_type, include_links, include_metadata))
                    return result
                except Exception as e:
                    self.logger.warning(f"crawl4ai failed, falling back to playwright: {str(e)}")
            
            # Fallback to individual extractions
            output = []
            output.append(f"🌐 Web Scraping Results for: {url}")
            output.append("=" * 60)
            output.append(f"📄 URL: {url}")
            output.append(f"📊 Status: Success (using fallback methods)")
            
            # Extract content
            content = self.extract_content(url, extract_type)
            if content and not content.startswith("Error"):
                output.append(f"\n📝 Content:\n{content[:2000]}...")
            
            # Extract links if requested
            if include_links:
                links = self.extract_links(url)
                if links and not links.startswith("Error"):
                    output.append(f"\n🔗 Links:\n{links}")
            
            # Extract metadata if requested
            if include_metadata:
                metadata = self.extract_metadata(url)
                if metadata and not metadata.startswith("Error"):
                    output.append(f"\n📋 Metadata:\n{metadata}")
            
            return "\n".join(output)
            
        except Exception as e:
            self.logger.error(f"Error in comprehensive scraping: {str(e)}", exc_info=True)
            return f"Error in comprehensive scraping: {str(e)}"
    
    def scrape_multiple_urls(self, urls: List[str], extract_type: str = "text") -> str:
        """Scrape multiple URLs"""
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
            
            self.logger.info(f"Scraping {len(valid_urls)} URLs")
            
            # Try crawl4ai first if available
            if CRAWL4AI_AVAILABLE:
                try:
                    self.logger.info("Attempting to use crawl4ai for multiple URL scraping")
                    result = self._run_async_in_thread(self._async_scrape_multiple(urls, extract_type))
                    return result
                except Exception as e:
                    self.logger.warning(f"crawl4ai failed, falling back to individual scraping: {str(e)}")
            
            # Fallback to individual scraping
            results = []
            for i, url in enumerate(valid_urls, 1):
                try:
                    content = self.extract_content(url, extract_type)
                    results.append(f"\n{'='*50}\nURL {i}: {url}\n{'='*50}")
                    results.append(f"📄 URL: {url}")
                    results.append(f"📊 Status: Success")
                    results.append(f"\n📝 Content:\n{content[:1000]}...")
                    
                except Exception as e:
                    results.append(f"\n{'='*50}\nURL {i}: {url}\n{'='*50}")
                    results.append(f"❌ Error: {str(e)}")
            
            return "\n".join(results)
            
        except Exception as e:
            self.logger.error(f"Error scraping multiple URLs: {str(e)}", exc_info=True)
            return f"Error scraping multiple URLs: {str(e)}"
    
    # Async methods for crawl4ai
    async def _async_extract_content(self, url: str, extract_type: str) -> str:
        """Async method to extract specific content using crawl4ai"""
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
        """Async method to extract links using crawl4ai"""
        try:
            async with AsyncWebCrawler() as crawler:
                result = await crawler.arun(url)
                return self._extract_links_from_result(result, url)
                
        except Exception as e:
            return f"Async link extraction error: {str(e)}"
    
    async def _async_extract_metadata(self, url: str) -> str:
        """Async method to extract metadata using crawl4ai"""
        try:
            async with AsyncWebCrawler() as crawler:
                result = await crawler.arun(url)
                return self._extract_metadata_from_result(result, url)
                
        except Exception as e:
            return f"Async metadata extraction error: {str(e)}"
    
    async def _async_scrape_comprehensive(self, url: str, extract_type: str, include_links: bool, include_metadata: bool) -> str:
        """Async method for comprehensive scraping using crawl4ai"""
        try:
            async with AsyncWebCrawler() as crawler:
                result = await crawler.arun(url)
                return self._format_crawl_result(result, url, extract_type, include_links, include_metadata)
                
        except Exception as e:
            return f"Async comprehensive scraping error: {str(e)}"
    
    async def _async_scrape_multiple(self, urls: List[str], extract_type: str) -> str:
        """Async method to scrape multiple URLs using crawl4ai"""
        try:
            async with AsyncWebCrawler() as crawler:
                results = await crawler.arun_many(urls)
                
                formatted_results = []
                for i, (url, result) in enumerate(zip(urls, results), 1):
                    formatted_results.append(f"\n{'='*50}\nURL {i}: {url}\n{'='*50}")
                    formatted_results.append(self._format_crawl_result(result, url, extract_type, True, True))
                
                return "\n".join(formatted_results)
                
        except Exception as e:
            return f"Async multiple scraping error: {str(e)}"
    
    # Helper methods for processing crawl4ai results
    def _extract_text_content(self, result: CrawlResult) -> str:
        """Extract text content from crawl result"""
        try:
            # Check for text attribute
            if hasattr(result, 'text') and result.text:
                return result.text
            
            # Check for content attribute
            if hasattr(result, 'content') and result.content:
                return result.content
            
            # Check for other possible attributes
            for attr in ['body', 'html', 'markdown', 'raw_content']:
                if hasattr(result, attr):
                    attr_value = getattr(result, attr)
                    if attr_value:
                        return str(attr_value)
            
            return "No text content available"
            
        except Exception as e:
            return f"Error extracting text content: {str(e)}"
    
    def _extract_html_content(self, result: CrawlResult) -> str:
        """Extract HTML content from crawl result"""
        try:
            if hasattr(result, 'html') and result.html:
                return result.html
            else:
                return "No HTML content available"
        except:
            return "Error extracting HTML content"
    
    def _extract_markdown_content(self, result: CrawlResult) -> str:
        """Extract markdown content from crawl result"""
        try:
            if hasattr(result, 'markdown') and result.markdown:
                return result.markdown
            else:
                return "No markdown content available"
        except:
            return "Error extracting markdown content"
    
    def _extract_links_from_result(self, result: CrawlResult, url: str) -> str:
        """Extract links from crawl result"""
        try:
            links = []
            
            # Try different possible attributes for links
            if hasattr(result, 'links') and result.links:
                links.extend(result.links)
            elif hasattr(result, 'urls') and result.urls:
                links.extend(result.urls)
            elif hasattr(result, 'hrefs') and result.hrefs:
                links.extend(result.hrefs)
            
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
            metadata = {}
            
            # Try to extract common metadata fields
            if hasattr(result, 'meta') and result.meta:
                metadata.update(result.meta)
            
            if hasattr(result, 'metadata') and result.metadata:
                metadata.update(result.metadata)
            
            # Add basic info if available
            if hasattr(result, 'title') and result.title:
                metadata['title'] = result.title
            
            if hasattr(result, 'description') and result.description:
                metadata['description'] = result.description
            
            if hasattr(result, 'keywords') and result.keywords:
                metadata['keywords'] = result.keywords
            
            if hasattr(result, 'author') and result.author:
                metadata['author'] = result.author
            
            if hasattr(result, 'language') and result.language:
                metadata['language'] = result.language
            
            if metadata:
                output = []
                for key, value in metadata.items():
                    output.append(f"📋 {key.title()}: {value}")
                return "\n".join(output)
            else:
                return "No metadata available"
                
        except Exception as e:
            return f"Error extracting metadata: {str(e)}"
    
    def _format_crawl_result(self, result: CrawlResult, url: str, extract_type: str, include_links: bool, include_metadata: bool) -> str:
        """Format the crawl result into a readable string"""
        try:
            output = []
            output.append(f"🌐 Web Scraping Results for: {url}")
            output.append("=" * 60)
            
            # Basic information
            if hasattr(result, 'url') and result.url:
                output.append(f"📄 URL: {result.url}")
            
            if hasattr(result, 'title') and result.title:
                output.append(f"📋 Title: {result.title}")
            
            if hasattr(result, 'status_code') and result.status_code:
                output.append(f"📊 Status Code: {result.status_code}")
            
            # Content extraction
            if extract_type in ["all", "text"]:
                text_content = self._extract_text_content(result)
                if text_content and text_content != "No text content available":
                    output.append(f"\n📝 Text Content:\n{text_content[:1000]}...")
            
            if extract_type in ["all", "html"] and hasattr(result, 'html') and result.html:
                output.append(f"\n🔧 HTML Content (first 500 chars):\n{result.html[:500]}...")
            
            # Links
            if include_links:
                links_content = self._extract_links_from_result(result, url)
                if links_content and links_content != "No links found":
                    output.append(f"\n🔗 Links:\n{links_content}")
            
            # Metadata
            if include_metadata:
                metadata_content = self._extract_metadata_from_result(result, url)
                if metadata_content and metadata_content != "No metadata available":
                    output.append(f"\n📋 Metadata:\n{metadata_content}")
            
            return "\n".join(output)
            
        except Exception as e:
            return f"Error formatting result: {str(e)}"

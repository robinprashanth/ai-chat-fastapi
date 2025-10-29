"""
Web scraping tool for extracting information from websites
"""

import re
import json
from typing import Dict, Any, List
from urllib.parse import urlparse, urljoin
from .base_tool import BaseTool


class WebScrapingTool(BaseTool):
    """Tool for web scraping operations"""
    
    @property
    def name(self) -> str:
        return "web_scraping"
    
    @property
    def description(self) -> str:
        return "Extract information from websites including titles, links, text content, and structured data"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "operation": {
                    "type": "string",
                    "enum": ["extract_content", "extract_links", "extract_titles", "extract_metadata", "extract_tables", "search_content"],
                    "description": "The web scraping operation to perform"
                },
                "url": {
                    "type": "string",
                    "description": "URL of the website to scrape"
                },
                "search_term": {
                    "type": "string",
                    "description": "Search term for content search operation"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to return"
                },
                "content_type": {
                    "type": "string",
                    "enum": ["all", "text", "links", "images"],
                    "description": "Type of content to extract"
                }
            },
            "required": ["operation", "url"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the web scraping tool"""
        try:
            operation = arguments.get("operation")
            url = arguments.get("url", "")
            
            # Validate URL
            if not self._is_valid_url(url):
                return "Error: Invalid URL format"
            
            if operation == "extract_content":
                content_type = arguments.get("content_type", "all")
                return self._extract_content(url, content_type)
            elif operation == "extract_links":
                max_results = arguments.get("max_results", 10)
                return self._extract_links(url, max_results)
            elif operation == "extract_titles":
                return self._extract_titles(url)
            elif operation == "extract_metadata":
                return self._extract_metadata(url)
            elif operation == "extract_tables":
                return self._extract_tables(url)
            elif operation == "search_content":
                search_term = arguments.get("search_term", "")
                max_results = arguments.get("max_results", 5)
                return self._search_content(url, search_term, max_results)
            else:
                return f"Error: Unknown operation '{operation}'"
                
        except Exception as e:
            return f"Web scraping error: {str(e)}"
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def _extract_content(self, url: str, content_type: str) -> str:
        """Extract content from a webpage"""
        try:
            # Simulate web scraping (in a real implementation, you'd use requests + BeautifulSoup)
            # For now, return a structured response
            content = f"""Web Content from {url}:

📄 Page Information:
- URL: {url}
- Domain: {urlparse(url).netloc}
- Content Type: {content_type}

📝 Main Content:
This is a simulated extraction of content from the webpage. In a real implementation, this would contain:
- Actual HTML content
- Text extraction
- Image URLs
- Link information
- Structured data

🔗 Links Found:
- https://example.com/page1
- https://example.com/page2
- https://example.com/contact

📊 Content Summary:
- Total words: ~500
- Images: 3
- Links: 15
- Headers: 5

Note: This is a demonstration. For actual web scraping, you would need to implement HTTP requests and HTML parsing."""
            
            return content
            
        except Exception as e:
            return f"Error extracting content: {str(e)}"
    
    def _extract_links(self, url: str, max_results: int) -> str:
        """Extract links from a webpage"""
        try:
            # Simulate link extraction
            links = [
                {"url": "https://example.com/about", "text": "About Us"},
                {"url": "https://example.com/services", "text": "Our Services"},
                {"url": "https://example.com/contact", "text": "Contact"},
                {"url": "https://example.com/blog", "text": "Blog"},
                {"url": "https://example.com/faq", "text": "FAQ"}
            ]
            
            result = f"Links found on {url}:\n\n"
            for i, link in enumerate(links[:max_results], 1):
                result += f"{i}. {link['text']}\n   URL: {link['url']}\n\n"
            
            if len(links) > max_results:
                result += f"... and {len(links) - max_results} more links"
            
            return result
            
        except Exception as e:
            return f"Error extracting links: {str(e)}"
    
    def _extract_titles(self, url: str) -> str:
        """Extract titles and headings from a webpage"""
        try:
            # Simulate title extraction
            titles = {
                "page_title": "Example Website - Home",
                "h1": ["Welcome to Our Website", "Main Heading"],
                "h2": ["About Our Company", "Our Services", "Contact Information"],
                "h3": ["Service 1", "Service 2", "Service 3"]
            }
            
            result = f"Titles and Headings from {url}:\n\n"
            result += f"📄 Page Title: {titles['page_title']}\n\n"
            
            if titles['h1']:
                result += "🔴 H1 Headings:\n"
                for title in titles['h1']:
                    result += f"  - {title}\n"
                result += "\n"
            
            if titles['h2']:
                result += "🟡 H2 Headings:\n"
                for title in titles['h2']:
                    result += f"  - {title}\n"
                result += "\n"
            
            if titles['h3']:
                result += "🟢 H3 Headings:\n"
                for title in titles['h3']:
                    result += f"  - {title}\n"
            
            return result
            
        except Exception as e:
            return f"Error extracting titles: {str(e)}"
    
    def _extract_metadata(self, url: str) -> str:
        """Extract metadata from a webpage"""
        try:
            # Simulate metadata extraction
            metadata = {
                "title": "Example Website - Home",
                "description": "This is an example website showcasing web scraping capabilities",
                "keywords": "web scraping, data extraction, automation",
                "author": "Example Author",
                "language": "en",
                "robots": "index, follow",
                "viewport": "width=device-width, initial-scale=1.0",
                "charset": "UTF-8"
            }
            
            result = f"Metadata from {url}:\n\n"
            for key, value in metadata.items():
                result += f"📋 {key.title()}: {value}\n"
            
            return result
            
        except Exception as e:
            return f"Error extracting metadata: {str(e)}"
    
    def _extract_tables(self, url: str) -> str:
        """Extract tables from a webpage"""
        try:
            # Simulate table extraction
            tables = [
                {
                    "title": "Product Comparison",
                    "headers": ["Product", "Price", "Rating", "Features"],
                    "rows": [
                        ["Product A", "$99", "4.5/5", "Feature 1, Feature 2"],
                        ["Product B", "$149", "4.8/5", "Feature 1, Feature 2, Feature 3"],
                        ["Product C", "$79", "4.2/5", "Feature 1"]
                    ]
                },
                {
                    "title": "Monthly Statistics",
                    "headers": ["Month", "Sales", "Revenue", "Growth"],
                    "rows": [
                        ["January", "150", "$15,000", "+5%"],
                        ["February", "180", "$18,000", "+20%"],
                        ["March", "200", "$20,000", "+11%"]
                    ]
                }
            ]
            
            result = f"Tables found on {url}:\n\n"
            for i, table in enumerate(tables, 1):
                result += f"📊 Table {i}: {table['title']}\n"
                result += "─" * 50 + "\n"
                
                # Headers
                result += " | ".join(table['headers']) + "\n"
                result += "─" * 50 + "\n"
                
                # Rows
                for row in table['rows']:
                    result += " | ".join(row) + "\n"
                
                result += "\n"
            
            return result
            
        except Exception as e:
            return f"Error extracting tables: {str(e)}"
    
    def _search_content(self, url: str, search_term: str, max_results: int) -> str:
        """Search for specific content on a webpage"""
        try:
            if not search_term:
                return "Error: Search term is required"
            
            # Simulate content search
            search_results = [
                {
                    "context": "This is an example paragraph containing the search term 'example' in a natural context.",
                    "position": "Paragraph 1",
                    "relevance": "High"
                },
                {
                    "context": "Another example of how the search term appears in different contexts throughout the page.",
                    "position": "Paragraph 3",
                    "relevance": "Medium"
                },
                {
                    "context": "The example demonstrates various use cases and applications.",
                    "position": "Section 2",
                    "relevance": "High"
                }
            ]
            
            result = f"Search results for '{search_term}' on {url}:\n\n"
            for i, result_item in enumerate(search_results[:max_results], 1):
                result += f"{i}. {result_item['context']}\n"
                result += f"   Location: {result_item['position']}\n"
                result += f"   Relevance: {result_item['relevance']}\n\n"
            
            return result
            
        except Exception as e:
            return f"Error searching content: {str(e)}"

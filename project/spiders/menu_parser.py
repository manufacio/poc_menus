"""
Menu parser spider that extracts menu data from HTML, PDFs, or images
using Zyte API's automatic extraction and LLM capabilities.
"""
import scrapy
import json
from datetime import datetime
from typing import Iterable, Optional, Dict, Any
from urllib.parse import urlparse

from project.items import Menu, MenuItem


class MenuParserSpider(scrapy.Spider):
    """
    Spider to parse restaurant menus from various sources (HTML, PDF, images)
    using Zyte API's automatic extraction with LLM support.
    
    This spider can:
    - Extract menus from HTML pages
    - Extract menus from PDF files
    - Extract menus from images using OCR and LLM
    
    Usage:
        # From a single URL
        scrapy crawl menu_parser -a url="https://example-restaurant.com/menu"
        
        # From a file containing URLs (one per line)
        scrapy crawl menu_parser -a urls_file="restaurant_urls.txt"
        
        # From a restaurant search results file
        scrapy crawl menu_parser -a restaurants_file="restaurants_New_York_NY_2026-02-09.jsonl"
    """
    
    name = "menu_parser"
    
    custom_settings = {
        'FEEDS': {
            'menus_%(time)s.jsonl': {
                'format': 'jsonlines',
                'overwrite': False,
            },
        },
    }
    
    def __init__(self, url: Optional[str] = None, urls_file: Optional[str] = None,
                 restaurants_file: Optional[str] = None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.url = url
        self.urls_file = urls_file
        self.restaurants_file = restaurants_file
        
    def start_requests(self) -> Iterable[scrapy.Request]:
        """
        Generate start requests from provided URLs or files.
        """
        urls_to_process = []
        
        # Single URL
        if self.url:
            urls_to_process.append((self.url, None, None))
        
        # URLs from file
        if self.urls_file:
            try:
                with open(self.urls_file, 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            urls_to_process.append((line, None, None))
            except FileNotFoundError:
                self.logger.error(f"URLs file not found: {self.urls_file}")
        
        # Restaurants from JSONL file
        if self.restaurants_file:
            try:
                with open(self.restaurants_file, 'r') as f:
                    for line in f:
                        restaurant = json.loads(line.strip())
                        menu_url = restaurant.get('menu_url') or restaurant.get('website')
                        if menu_url:
                            urls_to_process.append((
                                menu_url,
                                restaurant.get('name'),
                                restaurant.get('location')
                            ))
            except FileNotFoundError:
                self.logger.error(f"Restaurants file not found: {self.restaurants_file}")
            except json.JSONDecodeError as e:
                self.logger.error(f"Error parsing restaurants file: {e}")
        
        if not urls_to_process:
            self.logger.warning("No URLs to process. Provide url, urls_file, or restaurants_file parameter.")
            return
        
        for menu_url, restaurant_name, location in urls_to_process:
            yield self.make_menu_request(menu_url, restaurant_name, location)
    
    def make_menu_request(self, url: str, restaurant_name: Optional[str] = None,
                         location: Optional[str] = None) -> scrapy.Request:
        """
        Create a request for menu extraction based on URL type.
        """
        parsed_url = urlparse(url.lower())
        file_ext = parsed_url.path.split('.')[-1] if '.' in parsed_url.path else ''
        
        # Determine source type
        source_type = "html"
        if file_ext == "pdf":
            source_type = "pdf"
        elif file_ext in ["jpg", "jpeg", "png", "gif", "webp"]:
            source_type = "image"
        
        # Configure Zyte API request based on source type
        zyte_api_params = self._get_zyte_api_params(source_type)
        
        return scrapy.Request(
            url=url,
            callback=self.parse_menu,
            meta={
                "zyte_api_automap": zyte_api_params,
                "restaurant_name": restaurant_name,
                "location": location,
                "source_type": source_type,
            },
            errback=self.errback_httpbin,
        )
    
    def _get_zyte_api_params(self, source_type: str) -> Dict[str, Any]:
        """
        Get Zyte API parameters based on source type.
        """
        if source_type == "pdf":
            # For PDFs, use httpResponseBody to get the PDF content
            # Then we'll need to extract text using LLM
            return {
                "httpResponseBody": True,
                "httpResponseHeaders": True,
            }
        elif source_type == "image":
            # For images, use screenshot capability
            return {
                "screenshot": True,
                "browserHtml": True,
            }
        else:
            # For HTML, use browser rendering for dynamic content
            return {
                "browserHtml": True,
            }
    
    def parse_menu(self, response):
        """
        Parse menu content using LLM-based extraction.
        """
        source_type = response.meta.get("source_type", "html")
        restaurant_name = response.meta.get("restaurant_name")
        location = response.meta.get("location")
        
        self.logger.info(f"Parsing menu from {response.url} (type: {source_type})")
        
        if source_type == "pdf":
            yield from self.parse_pdf_menu(response, restaurant_name, location)
        elif source_type == "image":
            yield from self.parse_image_menu(response, restaurant_name, location)
        else:
            yield from self.parse_html_menu(response, restaurant_name, location)
    
    def parse_html_menu(self, response, restaurant_name: Optional[str], location: Optional[str]):
        """
        Extract menu from HTML using LLM-based extraction.
        """
        # Use a prompt-based approach to extract structured menu data
        # This is a simplified version - in production, you'd use Zyte API's
        # LLM extraction capabilities or custom parsing logic
        
        menu_items = []
        
        # Try to identify common menu structures
        # Look for menu sections and items
        menu_sections = response.css("div.menu-section, section.menu, .menu-category")
        
        if not menu_sections:
            # Fallback: try to find any list-like structures that might be menus
            menu_sections = response.css("ul.menu, div[class*='menu'], section[class*='menu']")
        
        for section in menu_sections:
            category = section.css("h2::text, h3::text, .category-name::text").get()
            
            # Look for menu items within the section
            items = section.css("div.menu-item, li.menu-item, .item, [class*='menu-item']")
            
            for item_elem in items:
                # Extract item details
                name = item_elem.css(".item-name::text, h4::text, .name::text, strong::text").get()
                description = item_elem.css(".item-description::text, p::text, .description::text").get()
                price = item_elem.css(".price::text, .item-price::text, span[class*='price']::text").get()
                
                if name:  # Only add if we found a name
                    menu_item = MenuItem(
                        name=name.strip() if name else None,
                        description=description.strip() if description else None,
                        price=price.strip() if price else None,
                        category=category.strip() if category else None,
                    )
                    menu_items.append(menu_item)
        
        # If no structured menu found, try a more aggressive approach
        if not menu_items:
            self.logger.warning(f"No structured menu found on {response.url}, trying fallback extraction")
            # This would be where you'd use Zyte API's LLM extraction
            # For now, we'll create a placeholder
            menu_items = self._extract_menu_with_llm_fallback(response)
        
        menu = Menu(
            restaurant_name=restaurant_name or self._extract_restaurant_name(response),
            restaurant_url=response.url,
            menu_items=menu_items,
            source_type="html",
            extraction_date=datetime.now().isoformat(),
            location=location,
            currency=self._detect_currency(response),
        )
        
        yield menu
    
    def parse_pdf_menu(self, response, restaurant_name: Optional[str], location: Optional[str]):
        """
        Extract menu from PDF using Zyte API's PDF extraction.
        """
        self.logger.info(f"PDF menu extraction for {response.url}")
        
        # In a production environment, you would:
        # 1. Use Zyte API's PDF extraction capabilities
        # 2. Or send the PDF to an LLM service for structured extraction
        # 3. Or use a PDF parsing library like pdfplumber
        
        # For now, create a placeholder that indicates PDF processing is needed
        menu = Menu(
            restaurant_name=restaurant_name or "Unknown",
            restaurant_url=response.url,
            menu_items=[],
            source_type="pdf",
            extraction_date=datetime.now().isoformat(),
            location=location,
            currency="USD",  # Default currency
        )
        
        self.logger.warning(
            "PDF extraction requires additional setup. "
            "Consider using Zyte API's extraction endpoint with LLM or a PDF parsing library."
        )
        
        yield menu
    
    def parse_image_menu(self, response, restaurant_name: Optional[str], location: Optional[str]):
        """
        Extract menu from image using OCR and LLM.
        """
        self.logger.info(f"Image menu extraction for {response.url}")
        
        # In a production environment, you would:
        # 1. Use Zyte API's screenshot + OCR capabilities
        # 2. Send the image to an LLM service (like GPT-4 Vision) for structured extraction
        # 3. Or use a specialized OCR service
        
        # For now, create a placeholder
        menu = Menu(
            restaurant_name=restaurant_name or "Unknown",
            restaurant_url=response.url,
            menu_items=[],
            source_type="image",
            extraction_date=datetime.now().isoformat(),
            location=location,
            currency="USD",  # Default currency
        )
        
        self.logger.warning(
            "Image extraction requires additional setup. "
            "Consider using Zyte API's extraction with vision LLM or OCR service."
        )
        
        yield menu
    
    def _extract_menu_with_llm_fallback(self, response) -> list:
        """
        Fallback method to extract menu using LLM-based extraction.
        This is a placeholder for LLM integration.
        """
        # In production, this would send the page content to an LLM
        # with a prompt to extract structured menu data
        self.logger.info("LLM-based extraction would be used here")
        return []
    
    def _extract_restaurant_name(self, response) -> Optional[str]:
        """
        Try to extract restaurant name from the page.
        """
        # Try common patterns
        name = (
            response.css("h1::text").get() or
            response.css("title::text").get() or
            response.css(".restaurant-name::text").get()
        )
        return name.strip() if name else None
    
    def _detect_currency(self, response) -> str:
        """
        Detect currency used on the page.
        """
        text = response.text
        if '$' in text:
            return "USD"
        elif '€' in text:
            return "EUR"
        elif '£' in text:
            return "GBP"
        else:
            return "USD"  # Default
    
    def errback_httpbin(self, failure):
        """
        Handle request failures.
        """
        self.logger.error(f"Request failed: {failure.request.url}")
        self.logger.error(f"Error: {failure.value}")

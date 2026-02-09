"""
Restaurant search spider that finds restaurants in a given location
and extracts their basic information including menu URLs.
"""
import scrapy
from typing import Iterable
from datetime import datetime

from project.items import Restaurant


class RestaurantSearchSpider(scrapy.Spider):
    """
    Spider to search for restaurants in a specific location and extract
    their information including menu URLs.
    
    Usage:
        scrapy crawl restaurant_search -a location="New York, NY" -a query="restaurants"
    """
    
    name = "restaurant_search"
    
    custom_settings = {
        'FEEDS': {
            'restaurants_%(location)s_%(time)s.jsonl': {
                'format': 'jsonlines',
                'overwrite': False,
            },
        },
    }
    
    def __init__(self, location: str = "New York, NY", query: str = "restaurants", 
                 max_results: int = 50, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.location = location
        self.query = query
        self.max_results = int(max_results)
        self.results_count = 0
        
    def start_requests(self) -> Iterable[scrapy.Request]:
        """
        Start requests with the search query for restaurants.
        This uses Google Maps or similar search engines to find restaurants.
        """
        # Using Google Maps search as the primary source
        search_url = f"https://www.google.com/maps/search/{self.query}+in+{self.location.replace(' ', '+')}"
        
        yield scrapy.Request(
            url=search_url,
            callback=self.parse_search_results,
            meta={
                "zyte_api_automap": {
                    "browserHtml": True,
                },
            },
        )
    
    def parse_search_results(self, response):
        """
        Parse search results to extract restaurant information.
        """
        # Extract restaurant listings from the search results
        restaurants = response.css("div[role='article']")
        
        self.logger.info(f"Found {len(restaurants)} restaurant listings")
        
        for restaurant_elem in restaurants:
            if self.results_count >= self.max_results:
                break
                
            # Extract basic information from search results
            name = restaurant_elem.css("div.fontHeadlineSmall::text").get()
            rating_text = restaurant_elem.css("span[role='img']::attr(aria-label)").get()
            
            # Extract rating if available
            rating = None
            if rating_text and "stars" in rating_text.lower():
                try:
                    rating = float(rating_text.split()[0])
                except (ValueError, IndexError):
                    pass
            
            # Get the restaurant detail page link
            detail_url = restaurant_elem.css("a[href*='/maps/place/']::attr(href)").get()
            
            if detail_url:
                self.results_count += 1
                yield scrapy.Request(
                    url=response.urljoin(detail_url),
                    callback=self.parse_restaurant_details,
                    meta={
                        "restaurant_name": name,
                        "rating": rating,
                        "zyte_api_automap": {
                            "browserHtml": True,
                        },
                    },
                )
        
        # Check if there are more results (pagination)
        if self.results_count < self.max_results:
            next_button = response.css("button[aria-label*='Next']")
            if next_button:
                # Scroll to load more results
                yield scrapy.Request(
                    url=response.url,
                    callback=self.parse_search_results,
                    dont_filter=True,
                    meta={
                        "zyte_api_automap": {
                            "browserHtml": True,
                        },
                    },
                )
    
    def parse_restaurant_details(self, response):
        """
        Parse detailed restaurant information including menu URL.
        """
        name = response.meta.get("restaurant_name") or response.css("h1.fontHeadlineLarge::text").get()
        
        # Extract address
        address = response.css("button[data-item-id*='address'] div.fontBodyMedium::text").get()
        
        # Extract phone
        phone = response.css("button[data-item-id*='phone'] div.fontBodyMedium::text").get()
        
        # Extract website
        website = response.css("a[data-item-id*='authority']::attr(href)").get()
        
        # Look for menu link
        menu_url = None
        menu_link = response.css("a[href*='menu'], button[aria-label*='Menu']").get()
        if menu_link:
            menu_url = response.css("a[href*='menu']::attr(href)").get()
            if not menu_url and website:
                # If no direct menu link, the website might have the menu
                menu_url = website
        
        # Extract cuisine type
        cuisine_type = response.css("button[jsaction*='category'] span.fontBodyMedium::text").get()
        
        # Extract price range
        price_range = response.css("span[aria-label*='Price']::text").get()
        
        restaurant = Restaurant(
            name=name,
            address=address,
            phone=phone,
            website=website,
            menu_url=menu_url,
            cuisine_type=cuisine_type,
            rating=response.meta.get("rating"),
            price_range=price_range,
            location=self.location,
        )
        
        yield restaurant

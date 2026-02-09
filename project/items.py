# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

from dataclasses import dataclass, field
from typing import Optional, List
from decimal import Decimal


@dataclass
class Restaurant:
    """Restaurant information from search results."""
    
    name: Optional[str] = None
    """The restaurant name."""
    
    address: Optional[str] = None
    """The restaurant address."""
    
    phone: Optional[str] = None
    """Contact phone number."""
    
    website: Optional[str] = None
    """Restaurant website URL."""
    
    menu_url: Optional[str] = None
    """URL to the restaurant's menu."""
    
    cuisine_type: Optional[str] = None
    """Type of cuisine served."""
    
    rating: Optional[float] = None
    """Average customer rating."""
    
    price_range: Optional[str] = None
    """Price range indicator (e.g., $, $$, $$$, $$$$)."""
    
    location: Optional[str] = None
    """The search location/area."""


@dataclass
class MenuItem:
    """Individual menu item."""
    
    name: Optional[str] = None
    """The menu item name."""
    
    description: Optional[str] = None
    """Description of the menu item."""
    
    price: Optional[str] = None
    """Price of the menu item."""
    
    category: Optional[str] = None
    """Menu category (e.g., Appetizers, Entrees, Desserts)."""
    
    dietary_info: Optional[List[str]] = None
    """Dietary information (e.g., vegetarian, vegan, gluten-free)."""


@dataclass
class Menu:
    """Complete menu data for a restaurant."""
    
    restaurant_name: Optional[str] = None
    """Name of the restaurant."""
    
    restaurant_url: Optional[str] = None
    """URL where the menu was found."""
    
    menu_items: List[MenuItem] = field(default_factory=list)
    """List of menu items."""
    
    source_type: Optional[str] = None
    """Type of source (html, pdf, image)."""
    
    extraction_date: Optional[str] = None
    """Date when the menu was extracted."""
    
    location: Optional[str] = None
    """Restaurant location."""
    
    currency: Optional[str] = None
    """Currency used in pricing."""


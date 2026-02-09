# Restaurant Menu Scraper

A Scrapy project powered by Zyte API for extracting menu data from restaurants in a given location. This project enables users to get insights on average prices and brand presence by scraping restaurant menus from various sources (HTML, PDF, images).

## Features

- **Restaurant Search Spider**: Searches for restaurants in a specified location and extracts basic information
- **Menu Parser Spider**: Extracts menu data from HTML pages, PDFs, or images using LLM-powered extraction
- **Zyte API Integration**: Leverages Zyte API for reliable scraping with browser rendering and automatic extraction
- **Multi-format Support**: Handles menus in HTML, PDF, and image formats

## Project Structure

```
poc_menus/
├── project/
│   ├── spiders/
│   │   ├── restaurant_search.py   # Spider for finding restaurants
│   │   └── menu_parser.py         # Spider for extracting menu data
│   ├── items.py                   # Data models (Restaurant, Menu, MenuItem)
│   ├── settings.py                # Scrapy settings with Zyte API config
│   ├── middlewares.py
│   └── pipelines.py
├── scrapy.cfg
└── requirements.txt
```

## Setup

### 1. Install Dependencies

The dependencies are already installed in your virtual environment, but for reference:

```bash
pip install -r requirements.txt
```

### 2. Configure Zyte API Key

You need a Zyte API key to use this project:

1. Sign up for a Zyte API account (you'll get free credit): https://app.zyte.com/account/signup/zyteapi
2. Download your API key from: https://app.zyte.com/o/zyte-api/api-access
3. Update the API key in `project/settings.py`:

```python
ZYTE_API_KEY = "YOUR_API_KEY"
```

Or set it as an environment variable:

```bash
export ZYTE_API_KEY="your_api_key_here"
```

## Usage

### Restaurant Search Spider

Search for restaurants in a specific location:

```bash
# Basic usage
scrapy crawl restaurant_search -a location="New York, NY"

# With custom query
scrapy crawl restaurant_search -a location="San Francisco, CA" -a query="italian restaurants"

# Limit results
scrapy crawl restaurant_search -a location="Chicago, IL" -a max_results=20
```

**Parameters:**
- `location`: The location to search (default: "New York, NY")
- `query`: Search query (default: "restaurants")
- `max_results`: Maximum number of restaurants to find (default: 50)

**Output:** Saves results to `restaurants_{location}_{timestamp}.jsonl`

### Menu Parser Spider

Extract menu data from restaurant URLs:

```bash
# From a single URL
scrapy crawl menu_parser -a url="https://example-restaurant.com/menu"

# From a file with multiple URLs (one per line)
scrapy crawl menu_parser -a urls_file="restaurant_urls.txt"

# From restaurant search results
scrapy crawl menu_parser -a restaurants_file="restaurants_New_York_NY_2026-02-09.jsonl"
```

**Parameters:**
- `url`: Single URL to parse
- `urls_file`: Path to file containing URLs (one per line)
- `restaurants_file`: Path to JSONL file from restaurant_search spider

**Output:** Saves results to `menus_{timestamp}.jsonl`

## Data Models

### Restaurant
- `name`: Restaurant name
- `address`: Physical address
- `phone`: Contact phone number
- `website`: Website URL
- `menu_url`: Direct link to menu
- `cuisine_type`: Type of cuisine
- `rating`: Customer rating
- `price_range`: Price indicator ($, $$, $$$, $$$$)
- `location`: Search location

### Menu
- `restaurant_name`: Restaurant name
- `restaurant_url`: Source URL
- `menu_items`: List of MenuItem objects
- `source_type`: Format (html, pdf, image)
- `extraction_date`: When extracted
- `location`: Restaurant location
- `currency`: Currency used

### MenuItem
- `name`: Item name
- `description`: Item description
- `price`: Price
- `category`: Menu category (e.g., Appetizers, Entrees)
- `dietary_info`: Dietary tags (vegetarian, vegan, etc.)

## Workflow Example

Complete workflow to scrape restaurants and their menus:

```bash
# Step 1: Find restaurants in a location
scrapy crawl restaurant_search -a location="Austin, TX" -a max_results=30

# Step 2: Parse menus from the results
scrapy crawl menu_parser -a restaurants_file="restaurants_Austin_TX_2026-02-09.jsonl"
```

## Data Analysis

After scraping, you can analyze the data:

```python
import json
from collections import defaultdict

# Load menu data
menus = []
with open('menus_2026-02-09.jsonl', 'r') as f:
    for line in f:
        menus.append(json.loads(line))

# Calculate average prices by category
category_prices = defaultdict(list)
for menu in menus:
    for item in menu['menu_items']:
        if item.get('price'):
            try:
                # Extract numeric price
                price = float(''.join(c for c in item['price'] if c.isdigit() or c == '.'))
                category_prices[item.get('category', 'Other')].append(price)
            except ValueError:
                pass

# Print average prices
for category, prices in category_prices.items():
    avg_price = sum(prices) / len(prices)
    print(f"{category}: ${avg_price:.2f} (n={len(prices)})")
```

## Advanced Features

### LLM-Based Extraction

The menu parser spider is designed to work with LLM-based extraction for:

- **PDF Menus**: Extracts text from PDF files and structures it using LLM
- **Image Menus**: Uses OCR and vision LLM to extract menu items from images
- **Complex HTML**: Falls back to LLM when structured extraction fails

To enable full LLM capabilities, you can integrate with Zyte API's extraction endpoint or other LLM services.

### Browser Rendering

The spiders use Zyte API's browser rendering to handle JavaScript-heavy websites:

```python
"zyte_api_automap": {
    "browserHtml": True,
    "actions": [
        {"action": "waitForTimeout", "timeout": 3},
    ],
}
```

## Notes

- **Rate Limiting**: Zyte API handles rate limiting automatically
- **Costs**: Monitor your Zyte API usage to stay within budget
- **Robots.txt**: The project respects robots.txt by default (set `ROBOTSTXT_OBEY = False` to disable)
- **PDF/Image Extraction**: Currently returns placeholder data; integrate with actual LLM services for production use

## Troubleshooting

### Authentication Issues
Make sure your Zyte API key is correctly set in `settings.py` or as an environment variable.

### No Results
- Check if the search location is valid
- Verify the restaurant URLs are accessible
- Review Scrapy logs for errors

### Menu Extraction Issues
- Some websites may block scraping (Zyte API helps with this)
- PDF and image extraction require additional LLM integration
- Complex JavaScript sites may need custom action sequences

## Further Reading

- [Scrapy Documentation](https://docs.scrapy.org/)
- [Zyte API Documentation](https://docs.zyte.com/zyte-api/)
- [scrapy-zyte-api Documentation](https://scrapy-zyte-api.readthedocs.io/)

## License

This project is for educational and research purposes.

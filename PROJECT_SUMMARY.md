# Restaurant Menu Scraper - Project Summary

## 🎯 Project Overview

A complete Scrapy-based web scraping system powered by Zyte API for extracting restaurant menu data from any location. Designed to provide market insights on pricing, brand presence, and cuisine trends.

## ✨ Key Features

### 1. Restaurant Search Spider (`restaurant_search`)
- Searches Google Maps for restaurants in any location
- Extracts: name, address, phone, website, menu URL, cuisine type, rating, price range
- Configurable result limits
- Automatic pagination handling

### 2. Menu Parser Spider (`menu_parser`)
- Extracts menu data from HTML pages
- Support for PDF menus (with LLM integration)
- Support for image menus (with OCR/LLM integration)
- Handles multiple input formats:
  - Single URL
  - File with multiple URLs
  - Output from restaurant search spider

### 3. Data Analysis Tool
- Average prices by category
- Brand presence analysis
- Price distribution statistics
- Most common menu items
- Dietary information tracking
- Market insights and trends

## 📁 Project Structure

```
poc_menus/
├── project/                          # Main Scrapy project
│   ├── spiders/
│   │   ├── restaurant_search.py     # Restaurant finder spider
│   │   └── menu_parser.py           # Menu extraction spider
│   ├── items.py                     # Data models (Restaurant, Menu, MenuItem)
│   ├── settings.py                  # Scrapy config with Zyte API
│   ├── middlewares.py
│   └── pipelines.py
│
├── analyze_data.py                  # Data analysis script
├── check_setup.py                   # Setup verification
├── run_workflow.sh                  # Complete workflow automation
├── example_urls.txt                 # Sample URLs file
│
├── README.md                        # Detailed documentation
├── QUICKSTART.md                    # Quick start guide
├── requirements.txt                 # Python dependencies
├── scrapy.cfg                       # Scrapy configuration
└── .gitignore                       # Git ignore rules
```

## 🚀 Quick Start

### 1. Configure API Key
```bash
export ZYTE_API_KEY="your_api_key_here"
```
Get your key from: https://app.zyte.com/o/zyte-api/api-access

### 2. Verify Setup
```bash
python check_setup.py
```

### 3. Run Complete Workflow
```bash
./run_workflow.sh "San Francisco, CA" 20
```

## 📊 Use Cases

### Market Research
- Analyze restaurant density in specific locations
- Compare pricing across different areas
- Identify cuisine trends
- Track price ranges by category

### Competitive Analysis
- Monitor competitor pricing
- Track menu changes over time
- Compare brand presence across locations
- Analyze product offerings

### Business Intelligence
- Average price benchmarking
- Brand saturation analysis
- Menu diversity metrics
- Dietary trend identification

## 🔧 Technical Stack

- **Python 3.10+**: Core language
- **Scrapy 2.14+**: Web scraping framework
- **scrapy-zyte-api**: Zyte API integration with browser rendering
- **Zyte API**: Cloud-based scraping infrastructure
  - Automatic proxy rotation
  - JavaScript rendering
  - Browser automation
  - CAPTCHA handling

## 📈 Output Data

### Restaurant Data (JSONL format)
```json
{
  "name": "Example Restaurant",
  "address": "123 Main St, City, State",
  "phone": "+1-555-0123",
  "website": "https://example.com",
  "menu_url": "https://example.com/menu",
  "cuisine_type": "Italian",
  "rating": 4.5,
  "price_range": "$$",
  "location": "San Francisco, CA"
}
```

### Menu Data (JSONL format)
```json
{
  "restaurant_name": "Example Restaurant",
  "restaurant_url": "https://example.com/menu",
  "menu_items": [
    {
      "name": "Margherita Pizza",
      "description": "Fresh mozzarella, basil, tomato sauce",
      "price": "$12.99",
      "category": "Pizza",
      "dietary_info": ["vegetarian"]
    }
  ],
  "source_type": "html",
  "extraction_date": "2026-02-09T10:30:00",
  "location": "San Francisco, CA",
  "currency": "USD"
}
```

## 🎓 Advanced Usage

### Custom Spider Parameters
```bash
# Search specific cuisine
scrapy crawl restaurant_search -a location="NYC" -a query="italian restaurants"

# Process specific URLs
scrapy crawl menu_parser -a url="https://restaurant.com/menu"

# Batch processing
scrapy crawl menu_parser -a urls_file="my_restaurants.txt"
```

### Data Analysis
```bash
# Analyze single location
python analyze_data.py restaurants_NYC_2026-02-09.jsonl

# Compare restaurants and menus
python analyze_data.py restaurants.jsonl menus.jsonl
```

### Automation
```bash
# Daily scraping with cron
0 2 * * * cd /path/to/project && ./run_workflow.sh "New York, NY" 50
```

## ⚙️ Configuration

### Scrapy Settings (`project/settings.py`)
- `ZYTE_API_KEY`: Your Zyte API key
- `ZYTE_API_AUTOMAP_ENABLED`: Enable automatic extraction
- `ROBOTSTXT_OBEY`: Respect robots.txt (default: True)
- `CONCURRENT_REQUESTS`: Concurrent request limit

### Spider Parameters
- `location`: Geographic location to search
- `query`: Search query terms
- `max_results`: Maximum results to collect
- `url`: Single URL to process
- `urls_file`: File with multiple URLs
- `restaurants_file`: JSONL file from search results

## 🛠️ Extending the Project

### Add Custom Item Pipelines
Edit `project/pipelines.py` to:
- Clean and validate data
- Store in databases (PostgreSQL, MongoDB)
- Send to APIs
- Filter duplicates

### Enhance Menu Extraction
- Add support for more menu formats
- Integrate with LLM services for better extraction
- Add image OCR capabilities
- Implement PDF parsing

### Add New Spiders
- Create spiders for specific restaurant chains
- Build targeted scrapers for review sites
- Add delivery platform integrations

## 📝 Best Practices

1. **API Usage**: Monitor Zyte API credits at https://app.zyte.com/
2. **Rate Limiting**: Zyte API handles this automatically
3. **Error Handling**: Check logs for failed requests
4. **Data Quality**: Validate extracted data before analysis
5. **Ethics**: Respect robots.txt and website ToS
6. **Testing**: Test on small datasets before large runs

## 🐛 Troubleshooting

### Common Issues

**"No API key configured"**
- Set `ZYTE_API_KEY` environment variable
- Or update `project/settings.py` with your key

**"No restaurants found"**
- Try different location formats
- Increase `max_results` parameter
- Check logs for errors

**"Menu extraction failed"**
- Verify URLs are accessible
- Check if site allows scraping
- PDF/image extraction needs LLM setup

**"Import errors"**
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version`

## 📚 Documentation

- [QUICKSTART.md](QUICKSTART.md) - Quick start guide
- [README.md](README.md) - Detailed documentation
- [Scrapy Docs](https://docs.scrapy.org/) - Scrapy framework
- [Zyte API Docs](https://docs.zyte.com/zyte-api/) - Zyte API reference
- [scrapy-zyte-api Docs](https://scrapy-zyte-api.readthedocs.io/) - Integration guide

## 🤝 Contributing

This is a proof-of-concept project. Feel free to:
- Add new features
- Improve extraction accuracy
- Enhance data analysis
- Add new data sources

## 📄 License

Educational and research use.

## 🎯 Next Steps

1. ✅ Set up Zyte API key
2. ✅ Run setup verification: `python check_setup.py`
3. ✅ Test with small dataset: `./run_workflow.sh "Your City" 5`
4. ✅ Analyze results: Review generated JSONL files
5. ✅ Scale up: Increase max_results or add more locations
6. ✅ Customize: Modify spiders for your specific needs
7. ✅ Automate: Set up scheduled runs

## 📞 Support

For issues:
- Check logs in terminal output
- Review Scrapy documentation
- Consult Zyte API documentation
- Run `python check_setup.py` to diagnose setup issues

---

**Ready to start?** Run `python check_setup.py` to verify your installation!

# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### 1. Set Your Zyte API Key

First, you need a Zyte API key:

1. Sign up at: https://app.zyte.com/account/signup/zyteapi (free credit included!)
2. Get your API key from: https://app.zyte.com/o/zyte-api/api-access
3. Set it as an environment variable:

```bash
export ZYTE_API_KEY="your_api_key_here"
```

Or edit `project/settings.py` and replace `YOUR_API_KEY` with your actual key.

### 2. Run the Complete Workflow

The easiest way to get started:

```bash
./run_workflow.sh "San Francisco, CA" 20
```

This will:
- Search for 20 restaurants in San Francisco
- Extract their menu data
- Analyze the results

### 3. View Results

Check the generated files:
- `restaurants_*.jsonl` - Restaurant information
- `menus_*.jsonl` - Extracted menu data

## 📋 Manual Commands

### Find Restaurants

```bash
scrapy crawl restaurant_search -a location="Austin, TX" -a max_results=30
```

### Extract Menus

From search results:
```bash
scrapy crawl menu_parser -a restaurants_file="restaurants_Austin_TX_2026-02-09.jsonl"
```

From a single URL:
```bash
scrapy crawl menu_parser -a url="https://example-restaurant.com/menu"
```

From a list of URLs:
```bash
scrapy crawl menu_parser -a urls_file="example_urls.txt"
```

### Analyze Data

```bash
python analyze_data.py restaurants_file.jsonl menus_file.jsonl
```

## 🎯 Common Use Cases

### Market Research for a Location

```bash
# Scrape all restaurants
./run_workflow.sh "New York, NY" 100

# Results show:
# - Most common cuisine types
# - Average prices by category
# - Brand presence (chains vs. independent)
# - Price ranges
```

### Compare Multiple Locations

```bash
# Scrape multiple cities
./run_workflow.sh "New York, NY" 50
./run_workflow.sh "Los Angeles, CA" 50
./run_workflow.sh "Chicago, IL" 50

# Then compare the analysis results
```

### Track Specific Restaurant Chains

```bash
# Search for specific brand
scrapy crawl restaurant_search -a location="USA" -a query="Chipotle"
scrapy crawl menu_parser -a restaurants_file="restaurants_USA_*.jsonl"

# Analyze pricing across locations
python analyze_data.py restaurants_*.jsonl menus_*.jsonl
```

## ⚠️ Important Notes

1. **API Credits**: Monitor your Zyte API usage at https://app.zyte.com/
2. **Rate Limits**: Zyte API handles this automatically
3. **Source Types**: 
   - HTML menus work out of the box
   - PDF/Image menus need additional LLM integration (see README.md)
4. **Data Quality**: Results depend on website structure; some sites may need custom parsing

## 🔍 Troubleshooting

### "No API key configured"
Set `ZYTE_API_KEY` environment variable or update `project/settings.py`

### "No restaurants found"
- Try a different location format (e.g., "City, State" or "City, Country")
- Increase `max_results`
- Check Scrapy logs for errors

### "Menu extraction failed"
- Verify URLs are accessible
- Some sites may block scraping
- PDF/image menus need additional setup

## 📊 Understanding Results

### Restaurant Data
- **rating**: 1-5 scale customer rating
- **price_range**: $, $$, $$$, or $$$$ (cheap to expensive)
- **cuisine_type**: Italian, Mexican, Chinese, etc.

### Menu Data
- **menu_items**: Array of all items found
- **category**: Appetizers, Entrees, Desserts, etc.
- **price**: Extracted price (may need cleaning)
- **source_type**: html, pdf, or image

### Analysis Output
- **Average Prices**: By category and overall
- **Brand Presence**: Chains vs. independent restaurants
- **Price Distribution**: Min, max, median, standard deviation
- **Common Items**: Most frequently appearing menu items

## 🎓 Next Steps

1. **Customize Spiders**: Edit `project/spiders/*.py` to adjust extraction logic
2. **Add Pipelines**: Process/clean data in `project/pipelines.py`
3. **Export Formats**: Change output format in spider `custom_settings`
4. **Schedule Runs**: Use `cron` or similar to run periodically
5. **Database Integration**: Store results in PostgreSQL, MongoDB, etc.

For detailed information, see [README.md](README.md)

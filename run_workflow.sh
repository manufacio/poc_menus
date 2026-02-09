#!/bin/bash
# Complete workflow script for scraping restaurants and menus
# Usage: ./run_workflow.sh "Location Name" [max_results]

set -e  # Exit on error

# Configuration
LOCATION="${1:-New York, NY}"
MAX_RESULTS="${2:-30}"
TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)

echo "==============================================="
echo "Restaurant Menu Scraping Workflow"
echo "==============================================="
echo "Location: $LOCATION"
echo "Max results: $MAX_RESULTS"
echo "Timestamp: $TIMESTAMP"
echo ""

# Check if Zyte API key is set
if [ -z "$ZYTE_API_KEY" ]; then
    echo "⚠️  Warning: ZYTE_API_KEY environment variable not set"
    echo "Please set your Zyte API key or update project/settings.py"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Step 1: Search for restaurants
echo "Step 1: Searching for restaurants..."
echo "-------------------------------------------"
RESTAURANTS_FILE="restaurants_${LOCATION// /_}_${TIMESTAMP}.jsonl"
scrapy crawl restaurant_search \
    -a location="$LOCATION" \
    -a max_results="$MAX_RESULTS" \
    -s "FEEDS={\"$RESTAURANTS_FILE\":{\"format\":\"jsonlines\"}}"

if [ ! -f "$RESTAURANTS_FILE" ]; then
    echo "❌ Error: Restaurant search failed - output file not created"
    exit 1
fi

RESTAURANT_COUNT=$(wc -l < "$RESTAURANTS_FILE")
echo "✓ Found $RESTAURANT_COUNT restaurants"
echo ""

# Step 2: Parse menus
echo "Step 2: Parsing restaurant menus..."
echo "-------------------------------------------"
MENUS_FILE="menus_${LOCATION// /_}_${TIMESTAMP}.jsonl"
scrapy crawl menu_parser \
    -a restaurants_file="$RESTAURANTS_FILE" \
    -s "FEEDS={\"$MENUS_FILE\":{\"format\":\"jsonlines\"}}"

if [ ! -f "$MENUS_FILE" ]; then
    echo "❌ Error: Menu parsing failed - output file not created"
    exit 1
fi

MENU_COUNT=$(wc -l < "$MENUS_FILE")
echo "✓ Extracted $MENU_COUNT menus"
echo ""

# Step 3: Analyze data
echo "Step 3: Analyzing data..."
echo "-------------------------------------------"
python analyze_data.py "$RESTAURANTS_FILE" "$MENUS_FILE"

echo ""
echo "==============================================="
echo "Workflow completed!"
echo "==============================================="
echo "Output files:"
echo "  - Restaurants: $RESTAURANTS_FILE"
echo "  - Menus: $MENUS_FILE"
echo ""
echo "To analyze again, run:"
echo "  python analyze_data.py $RESTAURANTS_FILE $MENUS_FILE"

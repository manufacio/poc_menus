#!/usr/bin/env python3
"""
Data analysis script for menu scraping results.
Provides insights on average prices, price ranges, and brand presence.
"""
import json
import sys
from pathlib import Path
from collections import defaultdict, Counter
from typing import List, Dict
import statistics


def load_jsonl(filepath: str) -> List[Dict]:
    """Load data from a JSONL file."""
    data = []
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                data.append(json.loads(line))
    return data


def analyze_restaurants(restaurants: List[Dict]) -> None:
    """Analyze restaurant data."""
    print("=" * 80)
    print("RESTAURANT ANALYSIS")
    print("=" * 80)
    
    print(f"\nTotal restaurants found: {len(restaurants)}")
    
    # Cuisine types
    cuisines = Counter(r.get('cuisine_type') for r in restaurants if r.get('cuisine_type'))
    print("\nTop 10 Cuisine Types:")
    for cuisine, count in cuisines.most_common(10):
        print(f"  {cuisine}: {count}")
    
    # Ratings
    ratings = [r['rating'] for r in restaurants if r.get('rating')]
    if ratings:
        print(f"\nRatings Statistics:")
        print(f"  Average: {statistics.mean(ratings):.2f}")
        print(f"  Median: {statistics.median(ratings):.2f}")
        print(f"  Min: {min(ratings):.2f}")
        print(f"  Max: {max(ratings):.2f}")
    
    # Price ranges
    price_ranges = Counter(r.get('price_range') for r in restaurants if r.get('price_range'))
    print("\nPrice Range Distribution:")
    for price_range, count in sorted(price_ranges.items()):
        print(f"  {price_range}: {count}")
    
    # Locations
    locations = Counter(r.get('location') for r in restaurants if r.get('location'))
    print("\nLocations:")
    for location, count in locations.most_common():
        print(f"  {location}: {count}")


def extract_price(price_str: str) -> float:
    """Extract numeric price from string."""
    if not price_str:
        return None
    
    # Remove currency symbols and spaces
    cleaned = ''.join(c for c in price_str if c.isdigit() or c == '.')
    
    try:
        return float(cleaned)
    except ValueError:
        return None


def analyze_menus(menus: List[Dict]) -> None:
    """Analyze menu data."""
    print("\n" + "=" * 80)
    print("MENU ANALYSIS")
    print("=" * 80)
    
    print(f"\nTotal menus processed: {len(menus)}")
    
    # Source types
    source_types = Counter(m.get('source_type') for m in menus if m.get('source_type'))
    print("\nMenu Source Types:")
    for source, count in source_types.most_common():
        print(f"  {source}: {count}")
    
    # Collect all menu items
    all_items = []
    for menu in menus:
        if menu.get('menu_items'):
            all_items.extend(menu['menu_items'])
    
    print(f"\nTotal menu items extracted: {len(all_items)}")
    
    # Categories
    categories = Counter(item.get('category') for item in all_items if item.get('category'))
    print("\nTop 10 Menu Categories:")
    for category, count in categories.most_common(10):
        print(f"  {category}: {count} items")
    
    # Price analysis
    category_prices = defaultdict(list)
    all_prices = []
    
    for item in all_items:
        price = extract_price(item.get('price', ''))
        if price:
            all_prices.append(price)
            category = item.get('category', 'Uncategorized')
            category_prices[category].append(price)
    
    if all_prices:
        print(f"\nOverall Price Statistics:")
        print(f"  Total items with prices: {len(all_prices)}")
        print(f"  Average price: ${statistics.mean(all_prices):.2f}")
        print(f"  Median price: ${statistics.median(all_prices):.2f}")
        print(f"  Price range: ${min(all_prices):.2f} - ${max(all_prices):.2f}")
        print(f"  Standard deviation: ${statistics.stdev(all_prices):.2f}")
    
    # Average prices by category
    if category_prices:
        print("\nAverage Prices by Category:")
        sorted_categories = sorted(category_prices.items(), 
                                  key=lambda x: statistics.mean(x[1]), 
                                  reverse=True)
        for category, prices in sorted_categories[:15]:
            avg_price = statistics.mean(prices)
            print(f"  {category}: ${avg_price:.2f} (n={len(prices)})")
    
    # Most common items
    item_names = Counter(item.get('name') for item in all_items if item.get('name'))
    print("\nTop 10 Most Common Menu Items:")
    for name, count in item_names.most_common(10):
        # Find average price for this item
        prices = [extract_price(item.get('price', '')) 
                 for item in all_items 
                 if item.get('name') == name and item.get('price')]
        prices = [p for p in prices if p is not None]
        avg_price = statistics.mean(prices) if prices else None
        price_str = f" (avg: ${avg_price:.2f})" if avg_price else ""
        print(f"  {name}: {count} occurrences{price_str}")
    
    # Dietary information
    dietary_counts = Counter()
    for item in all_items:
        if item.get('dietary_info'):
            for info in item['dietary_info']:
                dietary_counts[info] += 1
    
    if dietary_counts:
        print("\nDietary Information Tags:")
        for tag, count in dietary_counts.most_common():
            print(f"  {tag}: {count} items")


def analyze_brand_presence(restaurants: List[Dict], menus: List[Dict]) -> None:
    """Analyze brand presence and market insights."""
    print("\n" + "=" * 80)
    print("BRAND PRESENCE ANALYSIS")
    print("=" * 80)
    
    # Restaurant names
    restaurant_names = Counter(r.get('name') for r in restaurants if r.get('name'))
    
    print("\nRestaurant Brands (appearing multiple times):")
    brands = [(name, count) for name, count in restaurant_names.items() if count > 1]
    if brands:
        for name, count in sorted(brands, key=lambda x: x[1], reverse=True):
            print(f"  {name}: {count} locations")
    else:
        print("  No chains detected (all restaurants appear only once)")
    
    # Price range by brand
    brand_prices = defaultdict(list)
    for menu in menus:
        restaurant_name = menu.get('restaurant_name')
        if restaurant_name:
            for item in menu.get('menu_items', []):
                price = extract_price(item.get('price', ''))
                if price:
                    brand_prices[restaurant_name].append(price)
    
    if brand_prices:
        print("\nAverage Menu Prices by Restaurant:")
        sorted_brands = sorted(brand_prices.items(), 
                             key=lambda x: statistics.mean(x[1]), 
                             reverse=True)
        for restaurant, prices in sorted_brands[:20]:
            avg_price = statistics.mean(prices)
            print(f"  {restaurant}: ${avg_price:.2f} (n={len(prices)} items)")


def main():
    """Main analysis function."""
    if len(sys.argv) < 2:
        print("Usage: python analyze_data.py <restaurants_file.jsonl> [menus_file.jsonl]")
        print("\nExample:")
        print("  python analyze_data.py restaurants_New_York_NY_2026-02-09.jsonl")
        print("  python analyze_data.py restaurants_New_York_NY_2026-02-09.jsonl menus_2026-02-09.jsonl")
        sys.exit(1)
    
    restaurants_file = sys.argv[1]
    menus_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Load data
    restaurants = []
    if Path(restaurants_file).exists():
        restaurants = load_jsonl(restaurants_file)
        analyze_restaurants(restaurants)
    else:
        print(f"Error: Restaurant file '{restaurants_file}' not found")
    
    menus = []
    if menus_file:
        if Path(menus_file).exists():
            menus = load_jsonl(menus_file)
            analyze_menus(menus)
        else:
            print(f"\nError: Menu file '{menus_file}' not found")
    
    # Combined analysis
    if restaurants and menus:
        analyze_brand_presence(restaurants, menus)
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()

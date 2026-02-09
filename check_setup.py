#!/usr/bin/env python3
"""
Setup verification script - checks if the project is ready to use.
"""
import sys
import os
from pathlib import Path


def check_python_version():
    """Check Python version."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ required")
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_scrapy():
    """Check if Scrapy is installed."""
    try:
        import scrapy
        print(f"✓ Scrapy {scrapy.__version__}")
        return True
    except ImportError:
        print("❌ Scrapy not installed")
        print("   Run: pip install -r requirements.txt")
        return False


def check_scrapy_zyte_api():
    """Check if scrapy-zyte-api is installed."""
    try:
        import scrapy_zyte_api
        print(f"✓ scrapy-zyte-api installed")
        return True
    except ImportError:
        print("❌ scrapy-zyte-api not installed")
        print("   Run: pip install -r requirements.txt")
        return False


def check_api_key():
    """Check if Zyte API key is configured."""
    # Check environment variable
    env_key = os.environ.get('ZYTE_API_KEY')
    
    # Check settings file
    settings_file = Path(__file__).parent / 'project' / 'settings.py'
    settings_key = None
    if settings_file.exists():
        content = settings_file.read_text()
        if 'ZYTE_API_KEY = "' in content:
            # Extract the key
            start = content.find('ZYTE_API_KEY = "') + len('ZYTE_API_KEY = "')
            end = content.find('"', start)
            settings_key = content[start:end]
    
    if env_key and env_key != "":
        if env_key == "YOUR_API_KEY":
            print("⚠️  ZYTE_API_KEY environment variable set to placeholder")
            print("   Get your key from: https://app.zyte.com/o/zyte-api/api-access")
            return False
        print(f"✓ ZYTE_API_KEY environment variable set")
        return True
    elif settings_key and settings_key != "YOUR_API_KEY":
        print(f"✓ ZYTE_API_KEY in settings.py")
        return True
    else:
        print("❌ ZYTE_API_KEY not configured")
        print("   Set environment variable or edit project/settings.py")
        print("   Get your key from: https://app.zyte.com/o/zyte-api/api-access")
        return False


def check_project_structure():
    """Check if project structure is correct."""
    required_files = [
        'scrapy.cfg',
        'project/__init__.py',
        'project/settings.py',
        'project/items.py',
        'project/spiders/__init__.py',
        'project/spiders/restaurant_search.py',
        'project/spiders/menu_parser.py',
    ]
    
    missing = []
    for file in required_files:
        path = Path(__file__).parent / file
        if not path.exists():
            missing.append(file)
    
    if missing:
        print("❌ Missing files:")
        for file in missing:
            print(f"   - {file}")
        return False
    
    print("✓ Project structure complete")
    return True


def main():
    """Run all checks."""
    print("=" * 60)
    print("Scrapy Project Setup Verification")
    print("=" * 60)
    print()
    
    checks = [
        ("Python Version", check_python_version),
        ("Scrapy Installation", check_scrapy),
        ("scrapy-zyte-api Installation", check_scrapy_zyte_api),
        ("Project Structure", check_project_structure),
        ("Zyte API Key", check_api_key),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append(result)
        except Exception as e:
            print(f"❌ Error checking {name}: {e}")
            results.append(False)
        print()
    
    print("=" * 60)
    if all(results):
        print("✓ All checks passed! Your project is ready to use.")
        print()
        print("Quick start:")
        print("  ./run_workflow.sh 'New York, NY' 20")
        print()
        print("Or see QUICKSTART.md for more options.")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
        print()
        print("For help, see:")
        print("  - README.md for detailed documentation")
        print("  - QUICKSTART.md for setup instructions")
    print("=" * 60)
    
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())

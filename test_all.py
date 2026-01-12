#!/usr/bin/env python3
"""
Test script to verify all modules work
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("🧪 Testing Crypto AI Automator...")
print("=" * 60)

# Test 1: Import config
print("\n1. Testing config import...")
try:
    from config import config
    print("✅ Config imported successfully")
    print(f"   WordPress URL: {config.WORDPRESS_SITES[0]['url']}")
except Exception as e:
    print(f"❌ Config import failed: {e}")

# Test 2: Import AI modules
print("\n2. Testing AI modules...")
try:
    from ai_research.trend_analyzer import TrendAnalyzer
    print("✅ TrendAnalyzer imported")
    
    from ai_research.content_generator import ContentGenerator
    print("✅ ContentGenerator imported")
    
    from ai_research.news_collector import NewsCollector
    print("✅ NewsCollector imported")
except Exception as e:
    print(f"❌ AI module import failed: {e}")

# Test 3: Import content management
print("\n3. Testing content management...")
try:
    from content_management.post_builder import PostBuilder
    print("✅ PostBuilder imported")
except Exception as e:
    print(f"❌ Content module import failed: {e}")

# Test 4: Import publishers
print("\n4. Testing publishers...")
try:
    from publishers.wordpress_poster import WordPressPoster
    print("✅ WordPressPoster imported")
except Exception as e:
    print(f"❌ Publisher import failed: {e}")

# Test 5: Import database
print("\n5. Testing database...")
try:
    from database.models import db
    print("✅ Database models imported")
except Exception as e:
    print(f"❌ Database import failed: {e}")

# Test 6: Import utils
print("\n6. Testing utilities...")
try:
    from utils.logger import setup_logger
    print("✅ Logger imported")
    
    from utils.validators import validate_wordpress_url
    print("✅ Validators imported")
    
    from utils.helpers import format_datetime
    print("✅ Helpers imported")
except Exception as e:
    print(f"❌ Utils import failed: {e}")

# Test 7: Test Flask app
print("\n7. Testing Flask app...")
try:
    from app import app
    print("✅ Flask app imported")
    
    # Count routes
    routes = []
    for rule in app.url_map.iter_rules():
        if rule.endpoint != 'static':
            routes.append(rule.rule)
    
    print(f"   Found {len(routes)} routes")
except Exception as e:
    print(f"❌ Flask app import failed: {e}")

# Test 8: Test scheduler
print("\n8. Testing scheduler...")
try:
    from scheduler import scheduler
    print("✅ Scheduler imported")
except Exception as e:
    print(f"❌ Scheduler import failed: {e}")

# Test 9: Test auto-poster
print("\n9. Testing auto-poster...")
try:
    from autoposter import WordPressAutoPoster
    print("✅ AutoPoster imported")
except Exception as e:
    print(f"❌ AutoPoster import failed: {e}")

print("\n" + "=" * 60)
print("Testing complete!")
print("\nTo run the application:")
print("1. Activate virtual environment: source venv/bin/activate")
print("2. Install requirements: pip install -r requirements.txt")
print("3. Run Flask app: python app.py")
print("4. Test auto-poster: python autoposter_with_images.py --test")

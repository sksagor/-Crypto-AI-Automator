"""
Configuration for Crypto AI Automator
Compatible with OceanWP theme
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-key-change-this-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///crypto_automator.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # WordPress Configuration
    WORDPRESS_SITES = [
        {
            'name': 'CryptoCoinVenture',
            'url': os.getenv('WP_CRYPTOCOINVENTURE_URL', 'https://cryptocoinventure.com'),
            'username': os.getenv('PythonScript2024'),
            'password': os.getenv('$9E62m$#1vYc@opxq)nAA3@Y'),
            'theme': 'oceanwp',
            'category_keywords': {
                "Bitcoin": ["bitcoin", "btc", "satoshi", "halving"],
                "Altcoins": ["altcoin", "ethereum", "solana", "cardano"],
                "Coinbase Crypto": ["coinbase", "exchange", "trading"],
                "Stablecoins": ["stablecoin", "usdt", "usdc", "tether"],
                "NFTs": ["nft", "digital art", "collectibles"],
                "Beginner's Guide": ["beginner", "guide", "how to", "tutorial"]
            }
        }
    ]
    
    # AI API Configuration
    NEWSAPI_KEY = os.getenv('NEWSAPI_KEY', '')
    COINGECKO_API_URL = 'https://api.coingecko.com/api/v3'
    HUGGINGFACE_TOKEN = os.getenv('HUGGINGFACE_TOKEN', '')
    OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY', '')
    
    # OceanWP Theme Specific Settings
    OCEANWP_THEME = {
        'enabled': os.getenv('OCEANWP_THEME_ENABLED', 'True').lower() == 'true',
        'featured_image_size': 'large',
        'content_width': '1200px',
        'sidebar_position': 'right',
        'custom_css': os.getenv('OCEANWP_CUSTOM_CSS', 'False').lower() == 'true'
    }
    
    # Content Generation
    CONTENT_SETTINGS = {
        'default_image_urls': [
            "https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f",
            "https://images.unsplash.com/photo-1516245834210-8dfb9d2b1c35",
            "https://images.unsplash.com/photo-1639762681485-074b7f938ba0",
            "https://images.unsplash.com/photo-1640340434855-6084b1f4901c",
            "https://images.unsplash.com/photo-1621761191319-c6fb62004040",
            "https://images.unsplash.com/photo-1518546305927-5a555bb7020d"
        ],
        'max_content_length': 5000,
        'min_content_length': 800,
        'include_featured_image': True,
        'auto_generate_excerpt': True,
        'seo_optimized': True
    }
    
    # Scheduling Configuration
    SCHEDULER_API_ENABLED = True
    SCHEDULER_TIMEZONE = 'UTC'
    
    # Posting Schedule
    SCHEDULE_TIMES = {
        'morning': os.getenv('SCHEDULE_MORNING_POST', '09:00'),
        'afternoon': os.getenv('SCHEDULE_AFTERNOON_POST', '14:00'),
        'evening': os.getenv('SCHEDULE_EVENING_POST', '19:00')
    }
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'crypto_automator.log')
    
    # Paths
    UPLOAD_FOLDER = 'uploads'
    STATIC_FOLDER = 'static'
    TEMPLATE_FOLDER = 'dashboard/templates'
    LOGS_FOLDER = 'logs'
    
    # Security
    SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'False').lower() == 'true'
    SESSION_COOKIE_HTTPONLY = True
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    
    # Rate Limiting
    RATELIMIT_ENABLED = True
    RATELIMIT_DEFAULT = "100 per day"
    
    # Cache
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300

# Create required directories
for folder in [Config.UPLOAD_FOLDER, Config.STATIC_FOLDER, Config.LOGS_FOLDER]:
    os.makedirs(folder, exist_ok=True)
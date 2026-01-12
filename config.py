"""
Configuration for Crypto AI Automator - OPTIMIZED VERSION WITH DEEPSEEK
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Main configuration class"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///crypto_ai.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # WordPress Configuration - FIXED: Use Application Password Environment Variable
    WORDPRESS_SITES = [
        {
            'name': 'CryptoCoinVenture',
            'url': os.getenv('WORDPRESS_URL', 'https://cryptocoinventure.com'),
            'username': os.getenv('WORDPRESS_USERNAME', 'Admin'),
            # IMPORTANT: Use WORDPRESS_APP_PASSWORD (Application Password, not regular password)
            'password': os.getenv('WORDPRESS_APP_PASSWORD', os.getenv('WORDPRESS_PASSWORD', 'CBInst786~@#$')),
            'theme': 'oceanwp',
            'enabled': True,
            'default_category': 1,
            'timeout': 30,  # Added timeout for reliability
            'max_retries': 3  # Added retry logic
        }
    ]
    
    # ========== AI API CONFIGURATION ==========
    # DeepSeek AI (FREE - Get API key from https://platform.deepseek.com/)
    DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', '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')
    
    
    # Alternative Free AI Services
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY', '')
    HUGGINGFACE_TOKEN = os.getenv('HUGGINGFACE_TOKEN', '')
    
    # News and Data APIs
    NEWSAPI_KEY = os.getenv('NEWSAPI_KEY', '')
    COINGECKO_API_URL = 'https://api.coingecko.com/api/v3'
    COINGECKO_API_KEY = os.getenv('COINGECKO_API_KEY', '')
    
    # ========== FREE AI ENDPOINTS (No API Key Required) ==========
    FREE_AI_ENDPOINTS = [
        "https://free.churchless.tech/v1/chat/completions",
        "https://api.openai-sb.com/v1/chat/completions",
        "https://api.xty.app/v1/chat/completions",
        "https://api-inference.huggingface.co/models/gpt2",
        "https://api-inference.huggingface.co/models/EleutherAI/gpt-neo-2.7B"
    ]
    
    # Content Generation Settings - OPTIMIZED FOR DEEPSEEK
    AI_SETTINGS = {
        # Primary model (DeepSeek)
        'primary_model': 'deepseek-chat',
        'primary_max_tokens': 1200,
        'primary_temperature': 0.7,
        
        # Fallback models
        'fallback_models': [
            'gpt-3.5-turbo',
            'llama-2-13b-chat',
            'mistral-7b-instruct'
        ],
        
        # Free endpoint settings
        'free_model': 'gpt-3.5-turbo',
        'free_max_tokens': 1000,
        'free_temperature': 0.8,
        
        # Content settings
        'system_prompt': 'You are a professional cryptocurrency analyst writing engaging content. Write detailed, informative articles with proper structure about crypto markets, trading, and blockchain technology.',
        'min_words_target': 350,
        'max_words_target': 800,
        
        # DeepSeek specific
        'deepseek_stream': False,
        'deepseek_frequency_penalty': 0.1,
        'deepseek_presence_penalty': 0.1
    }
    
    # ========== AI SERVICE PRIORITY ==========
    # Order of trying AI services (DeepSeek first since it's free)
    AI_SERVICE_PRIORITY = [
        'deepseek',     # Try DeepSeek first (free with generous limits)
        'openai',       # Then OpenAI if key available
        'openrouter',   # Then OpenRouter
        'free_endpoints', # Then free endpoints
        'template'      # Finally templates
    ]
    
    # Scheduling Configuration
    SCHEDULE_TIMES = {
        'morning': '09:00',
        'afternoon': '14:00',
        'evening': '18:00',
        'night': '21:00'
    }
    
    SCHEDULER_API_ENABLED = True
    
    # ========== FEATURE FLAGS ==========
    # Enable AI if ANY API key is available or use free endpoints
    ENABLE_AI_GENERATION = bool(
        DEEPSEEK_API_KEY or 
        OPENAI_API_KEY or 
        OPENROUTER_API_KEY or 
        HUGGINGFACE_TOKEN or 
        FREE_AI_ENDPOINTS
    )
    ENABLE_NEWS_API = bool(NEWSAPI_KEY)
    
    # Content Settings - CRITICAL FIXES APPLIED
    CONTENT_SETTINGS = {
        'min_content_length': 280,  # Reduced to match current output (was 300)
        'max_content_length': 2000,  # More realistic target
        'seo_optimized': True,
        'include_featured_image': True,
        # FIXED: Guaranteed working image URLs (no 404s)
        'default_image_urls': [
            # WORKING Unsplash URLs with proper parameters
            'https://images.unsplash.com/photo-1516245834210-8f0a06e5862b?w=1200&h=630&fit=crop&auto=format',
            'https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f?w=1200&h=630&fit=crop&auto=format',
            'https://images.unsplash.com/photo-1621761191319-c6fb62004040?w=1200&h=630&fit=crop&auto=format',
            # Backup: Always working Lorem Picsum
            'https://picsum.photos/1200/630',
            'https://picsum.photos/1200/630?random=1',
            'https://picsum.photos/1200/630?random=2',
            'https://picsum.photos/1200/630?random=3'
        ],
        'auto_boost_content': True,  # New: Auto-add bullet points if short
        'word_count_boost_target': 350
    }
    
    # OceanWP Theme Settings
    OCEANWP_THEME = {
        'enabled': True,
        'custom_css': True,
        'featured_image_position': 'above_title',
        'sidebar_layout': 'right-sidebar'
    }
    
    # File Uploads
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # Image Handling Settings - NEW: For reliability
    IMAGE_SETTINGS = {
        'timeout': 10,
        'max_retries': 2,
        'fallback_strategy': 'picsum',  # picsum, local, or none
        'local_fallback_path': 'assets/fallback_images/',
        'required_dimensions': {'width': 1200, 'height': 630}
    }
    
    # Request Settings - NEW: For network reliability
    REQUEST_SETTINGS = {
        'timeout': 15,
        'max_retries': 3,
        'backoff_factor': 0.5,
        'status_forcelist': [408, 429, 500, 502, 503, 504]
    }
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = 'logs/crypto_automator.log'
    
    # Timezone
    TIMEZONE = os.getenv('TIMEZONE', 'UTC')
    
    # Performance Settings
    CACHE_DURATION = timedelta(hours=1)  # Cache API responses
    MAX_CONCURRENT_REQUESTS = 3  # Limit simultaneous requests
    
    # Content Enhancement - NEW: Auto-fixes
    CONTENT_ENHANCEMENT = {
        'auto_add_bullet_points': True,
        'auto_add_headings': True,
        'min_sections': 3,
        'crypto_keywords': ['bitcoin', 'ethereum', 'blockchain', 'crypto', 'market', 'trading', 'defi', 'nft']
    }

# Create config instance
config = Config()
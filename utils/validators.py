"""
Validators for Crypto AI Automator
"""

import re
from urllib.parse import urlparse
from datetime import datetime

def validate_wordpress_url(url):
    """Validate WordPress URL"""
    try:
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return False
        
        # Check if it's a valid URL
        if parsed.scheme not in ['http', 'https']:
            return False
        
        # Basic WordPress REST API endpoint check
        if '/wp-json/' not in url:
            # Try to construct the REST API URL
            test_url = f"{parsed.scheme}://{parsed.netloc}/wp-json/"
            return True  # We'll let the connection test validate it
        
        return True
        
    except:
        return False

def validate_api_key(api_key, service):
    """Validate API key format"""
    if not api_key or not isinstance(api_key, str):
        return False
    
    # Remove whitespace
    api_key = api_key.strip()
    
    if service == 'newsapi':
        # NewsAPI keys are typically 32 characters
        return len(api_key) == 32 and re.match(r'^[a-f0-9]+$', api_key)
    
    elif service == 'wordpress':
        # WordPress application passwords are 24 characters
        return len(api_key) == 24
    
    elif service == 'openai':
        # OpenAI keys start with 'sk-'
        return api_key.startswith('sk-') and len(api_key) > 10
    
    elif service == 'huggingface':
        # Hugging Face tokens are typically strings
        return len(api_key) > 10
    
    else:
        # Generic validation for other services
        return len(api_key) > 5

def validate_content(content, min_length=100, max_length=10000):
    """Validate content"""
    if not content or not isinstance(content, str):
        return False
    
    content_length = len(content.strip())
    
    if content_length < min_length:
        return False, f"Content too short (minimum {min_length} characters)"
    
    if content_length > max_length:
        return False, f"Content too long (maximum {max_length} characters)"
    
    return True, "Content is valid"

def validate_title(title, min_length=10, max_length=100):
    """Validate post title"""
    if not title or not isinstance(title, str):
        return False, "Title is required"
    
    title = title.strip()
    
    if len(title) < min_length:
        return False, f"Title too short (minimum {min_length} characters)"
    
    if len(title) > max_length:
        return False, f"Title too long (maximum {max_length} characters)"
    
    # Check for invalid characters
    if re.search(r'[<>"\'&]', title):
        return False, "Title contains invalid characters"
    
    return True, "Title is valid"

def validate_schedule_time(time_str):
    """Validate schedule time string"""
    try:
        # Try to parse the time
        datetime.strptime(time_str, '%H:%M')
        return True, "Time is valid"
    except ValueError:
        try:
            # Try with seconds
            datetime.strptime(time_str, '%H:%M:%S')
            return True, "Time is valid"
        except ValueError:
            return False, "Invalid time format (use HH:MM or HH:MM:SS)"

def validate_categories(categories):
    """Validate categories"""
    if not categories:
        return False, "At least one category is required"
    
    if not isinstance(categories, list):
        return False, "Categories must be a list"
    
    if len(categories) == 0:
        return False, "At least one category is required"
    
    # Check each category
    for category in categories:
        if not isinstance(category, (int, str)):
            return False, f"Invalid category: {category}"
    
    return True, "Categories are valid"

def validate_platforms(platforms):
    """Validate platforms"""
    valid_platforms = ['wordpress', 'linkedin', 'facebook', 'twitter', 'instagram']
    
    if not platforms:
        return False, "At least one platform is required"
    
    if not isinstance(platforms, list):
        return False, "Platforms must be a list"
    
    if len(platforms) == 0:
        return False, "At least one platform is required"
    
    # Check each platform
    for platform in platforms:
        if platform not in valid_platforms:
            return False, f"Invalid platform: {platform}"
    
    return True, "Platforms are valid"

def validate_image_url(url):
    """Validate image URL"""
    try:
        parsed = urlparse(url)
        
        if not parsed.scheme or not parsed.netloc:
            return False
        
        # Check for common image extensions
        image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg']
        path_lower = parsed.path.lower()
        
        if any(path_lower.endswith(ext) for ext in image_extensions):
            return True
        
        # Check for common image hosting domains
        image_hosts = ['unsplash.com', 'pixabay.com', 'pexels.com', 'imgur.com']
        if any(host in parsed.netloc for host in image_hosts):
            return True
        
        return False
        
    except:
        return False

def sanitize_html(html_content):
    """Sanitize HTML content"""
    if not html_content:
        return ""
    
    # Basic HTML sanitization
    # Allow safe tags (this is a basic implementation)
    allowed_tags = {
        'p', 'br', 'b', 'i', 'u', 'strong', 'em', 'ul', 'ol', 'li',
        'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'div', 'span',
        'table', 'tr', 'td', 'th', 'thead', 'tbody',
        'a', 'img'
    }
    
    allowed_attrs = {
        'a': ['href', 'title', 'target'],
        'img': ['src', 'alt', 'title', 'width', 'height'],
        '*': ['class', 'style', 'id']
    }
    
    # For now, return as-is but log if we find potentially dangerous content
    # In production, use a proper HTML sanitizer like bleach
    
    # Check for script tags
    if '<script' in html_content.lower():
        # Remove script tags
        html_content = re.sub(r'<script.*?>.*?</script>', '', html_content, flags=re.IGNORECASE | re.DOTALL)
    
    # Check for iframe tags
    if '<iframe' in html_content.lower():
        # Remove iframe tags
        html_content = re.sub(r'<iframe.*?>.*?</iframe>', '', html_content, flags=re.IGNORECASE | re.DOTALL)
    
    return html_content

def validate_email(email):
    """Validate email address"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    
    if not re.search(r'[!@#$%^&*(),.?\":{}|<>]', password):
        return False, "Password must contain at least one special character"
    
    return True, "Password is strong"
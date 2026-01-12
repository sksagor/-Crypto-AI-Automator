"""
Helper functions for Crypto AI Automator
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
import json
import re

def format_datetime(dt: datetime, format_str: str = '%Y-%m-%d %H:%M:%S') -> str:
    """Format datetime object to string"""
    if not dt:
        return ''
    return dt.strftime(format_str)

def parse_datetime(dt_str: str, format_str: str = '%Y-%m-%d %H:%M:%S') -> Optional[datetime]:
    """Parse string to datetime object"""
    try:
        return datetime.strptime(dt_str, format_str)
    except (ValueError, TypeError):
        return None

def validate_url(url: str) -> bool:
    """Validate URL format"""
    try:
        from urllib.parse import urlparse
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

def sanitize_html(html: str) -> str:
    """Sanitize HTML content (basic implementation)"""
    if not html:
        return ''
    
    # Remove script tags
    html = re.sub(r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>', '', html, flags=re.IGNORECASE)
    
    # Remove iframe tags
    html = re.sub(r'<iframe\b[^<]*(?:(?!<\/iframe>)<[^<]*)*<\/iframe>', '', html, flags=re.IGNORECASE)
    
    # Remove javascript: protocol
    html = re.sub(r'javascript:', '', html, flags=re.IGNORECASE)
    
    return html

def truncate_text(text: str, max_length: int = 100, suffix: str = '...') -> str:
    """Truncate text to specified length"""
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length].rsplit(' ', 1)[0] + suffix

def get_readable_time(minutes: int) -> str:
    """Convert minutes to readable time string"""
    if minutes < 60:
        return f"{minutes} min"
    
    hours = minutes // 60
    mins = minutes % 60
    
    if mins == 0:
        return f"{hours} hr"
    else:
        return f"{hours} hr {mins} min"

def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
    """Extract keywords from text"""
    if not text:
        return []
    
    # Remove special characters and split
    words = re.findall(r'\b\w{4,}\b', text.lower())
    
    # Common stop words to exclude
    stop_words = {
        'this', 'that', 'with', 'from', 'your', 'have', 'they', 'what',
        'when', 'where', 'which', 'their', 'there', 'would', 'could',
        'about', 'after', 'before', 'under', 'above', 'between'
    }
    
    # Count word frequency
    word_counts = {}
    for word in words:
        if word not in stop_words and not word.isdigit():
            word_counts[word] = word_counts.get(word, 0) + 1
    
    # Sort by frequency and get top keywords
    sorted_words = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)
    keywords = [word for word, _ in sorted_words[:max_keywords]]
    
    return keywords

def format_currency(amount: float, currency: str = 'USD') -> str:
    """Format currency amount"""
    if currency == 'USD':
        return f"${amount:,.2f}"
    elif currency == 'EUR':
        return f"€{amount:,.2f}"
    else:
        return f"{amount:,.2f} {currency}"

def format_percentage(value: float) -> str:
    """Format percentage"""
    return f"{value:+.2f}%" if value >= 0 else f"{value:.2f}%"

def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """Safely load JSON string"""
    if not json_str:
        return default
    
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default

def safe_json_dumps(data: Any, default: str = '') -> str:
    """Safely dump to JSON string"""
    if data is None:
        return default
    
    try:
        return json.dumps(data)
    except (TypeError, ValueError):
        return default

def get_time_ago(timestamp: datetime) -> str:
    """Get human-readable time ago string"""
    now = datetime.now()
    diff = now - timestamp
    
    if diff.days > 365:
        years = diff.days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"
    elif diff.days > 30:
        months = diff.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    elif diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "just now"

def chunk_list(lst: List, chunk_size: int) -> List[List]:
    """Split list into chunks"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

def dict_to_table(data: Dict[str, Any]) -> str:
    """Convert dictionary to HTML table"""
    if not data:
        return ''
    
    html = '<table class="data-table">\n'
    html += '  <tbody>\n'
    
    for key, value in data.items():
        html += f'    <tr>\n'
        html += f'      <th>{key}</th>\n'
        html += f'      <td>{value}</td>\n'
        html += f'    </tr>\n'
    
    html += '  </tbody>\n'
    html += '</table>\n'
    
    return html

def get_color_for_sentiment(sentiment: str) -> str:
    """Get color code for sentiment"""
    sentiment_colors = {
        'Very Bullish': '#28a745',  # Green
        'Bullish': '#20c997',        # Teal
        'Neutral-Bullish': '#17a2b8', # Cyan
        'Neutral': '#6c757d',         # Gray
        'Neutral-Bearish': '#ffc107', # Yellow
        'Bearish': '#fd7e14',         # Orange
        'Very Bearish': '#dc3545'     # Red
    }
    
    return sentiment_colors.get(sentiment, '#6c757d')

def generate_random_id(prefix: str = '') -> str:
    """Generate random ID"""
    import random
    import string
    
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
    return f"{prefix}{random_str}" if prefix else random_str

def is_valid_email(email: str) -> bool:
    """Validate email address"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def calculate_reading_time(word_count: int, words_per_minute: int = 200) -> int:
    """Calculate reading time in minutes"""
    return max(1, word_count // words_per_minute)

def get_file_extension(filename: str) -> str:
    """Get file extension from filename"""
    return filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''

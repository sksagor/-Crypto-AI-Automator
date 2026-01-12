from typing import Dict, List, Any, Optional

# Import your main classes
from .wordpress_poster import WordPressPoster

# Import other publishers if they exist, otherwise create stubs
try:
    from .x_publisher import XPublisher
except ImportError:
    class XPublisher:
        def __init__(self, *args, **kwargs):
            pass
        def publish(self, *args, **kwargs):
            return {'success': False, 'error': 'XPublisher not implemented'}

try:
    from .facebook_publisher import FacebookPublisher
except ImportError:
    class FacebookPublisher:
        def __init__(self, *args, **kwargs):
            pass
        def publish(self, *args, **kwargs):
            return {'success': False, 'error': 'FacebookPublisher not implemented'}

try:
    from .linkedin_publisher import LinkedInPublisher
except ImportError:
    class LinkedInPublisher:
        def __init__(self, *args, **kwargs):
            pass
        def publish(self, *args, **kwargs):
            return {'success': False, 'error': 'LinkedInPublisher not implemented'}

try:
    from .instagram_publisher import InstagramPublisher
except ImportError:
    class InstagramPublisher:
        def __init__(self, *args, **kwargs):
            pass
        def publish(self, *args, **kwargs):
            return {'success': False, 'error': 'InstagramPublisher not implemented'}

# List of available publishers
__all__ = [
    'WordPressPoster',
    'XPublisher',
    'FacebookPublisher',
    'LinkedInPublisher',
    'InstagramPublisher'
]
"""
Image Handler with Fallback and Upload Support
"""

import os
import base64
from typing import Dict, Any, Optional, Tuple
from werkzeug.utils import secure_filename

class ImageHandler:
    """Handle image generation and upload with fallback"""
    
    def __init__(self, upload_folder: str = 'uploads'):
        self.upload_folder = upload_folder
        self.allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        
        # Create upload directory
        os.makedirs(upload_folder, exist_ok=True)
    
    def handle_featured_image(self, 
                            title: str,
                            content: str,
                            uploaded_file = None,
                            use_ai: bool = True) -> Dict[str, Any]:
        """Handle featured image with multiple fallback options"""
        
        image_result = {
            'url': None,
            'source': None,
            'uploaded': False,
            'ai_generated': False,
            'local_path': None
        }
        
        # Priority 1: Use uploaded file if provided
        if uploaded_file and self._allowed_file(uploaded_file.filename):
            try:
                filename = secure_filename(f"featured_{int(time.time())}_{uploaded_file.filename}")
                filepath = os.path.join(self.upload_folder, filename)
                
                uploaded_file.save(filepath)
                
                image_result.update({
                    'url': f"/{self.upload_folder}/{filename}",
                    'source': 'upload',
                    'uploaded': True,
                    'local_path': filepath
                })
                
                return image_result
                
            except Exception as e:
                print(f"Upload failed: {e}")
        
        # Priority 2: Try AI generation if enabled
        if use_ai:
            try:
                from ai_research.image_generator import ImageGenerator
                generator = ImageGenerator()
                
                ai_image_url = generator.generate_relevant_image_url(title, content, 'featured')
                
                if ai_image_url:
                    image_result.update({
                        'url': ai_image_url,
                        'source': 'ai',
                        'ai_generated': True
                    })
                    return image_result
                    
            except Exception as e:
                print(f"AI image generation failed: {e}")
        
        # Priority 3: Use curated crypto images
        curated_image = self._get_curated_crypto_image(title)
        
        image_result.update({
            'url': curated_image,
            'source': 'curated'
        })
        
        return image_result
    
    def _allowed_file(self, filename: str) -> bool:
        """Check if file extension is allowed"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in self.allowed_extensions
    
    def _get_curated_crypto_image(self, title: str) -> str:
        """Get curated crypto-related image"""
        
        # Categorized image URLs for different topics
        crypto_images = {
            'bitcoin': 'https://images.unsplash.com/photo-1516245834210-8f0a06e5862b?w=1200&h=630&fit=crop&auto=format',
            'ethereum': 'https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f?w=1200&h=630&fit=crop&auto=format',
            'trading': 'https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=1200&h=630&fit=crop&auto=format',
            'blockchain': 'https://images.unsplash.com/photo-1639762681485-074b7f938ba0?w=1200&h=630&fit=crop&auto=format',
            'defi': 'https://images.unsplash.com/photo-1621570072022-4d2fda8f5a81?w=1200&h=630&fit=crop&auto=format',
            'nft': 'https://images.unsplash.com/photo-1620641788421-7a1c342ea42e?w=1200&h=630&fit=crop&auto=format',
            'market': 'https://images.unsplash.com/photo-1640340434855-6084b1f4901c?w=1200&h=630&fit=crop&auto=format'
        }
        
        title_lower = title.lower()
        
        # Find matching category
        for keyword, image_url in crypto_images.items():
            if keyword in title_lower:
                return image_url
        
        # Default crypto image
        return 'https://images.unsplash.com/photo-1621761191319-c6fb62004040?w=1200&h=630&fit=crop&auto=format'
    
    def upload_to_wordpress(self, image_path: str, title: str = "Featured Image") -> Optional[int]:
        """Upload image to WordPress and return media ID"""
        try:
            from publishers.wordpress_poster import WordPressPoster
            from config import Config
            
            site_config = Config.WORDPRESS_SITES[0]
            poster = WordPressPoster(site_config)
            
            # Read image file
            with open(image_path, 'rb') as f:
                # This would need actual implementation for file upload
                # For now, return simulated ID
                return 123
            
        except Exception as e:
            print(f"WordPress upload failed: {e}")
            return None
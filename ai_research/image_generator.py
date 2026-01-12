"""
Image Generator for Crypto AI Automator
Generates relevant images for crypto content
"""

import requests
import logging
from typing import Dict, Any, Optional
from config import Config
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class ImageGenerator:
    """Generates relevant images for crypto content"""
    
    def __init__(self):
        self.huggingface_token = Config.HUGGINGFACE_TOKEN if hasattr(Config, 'HUGGINGFACE_TOKEN') else ''
        
        # Crypto-related image prompts
        self.crypto_keywords = {
            'bitcoin': ['bitcoin cryptocurrency', 'btc digital gold', 'bitcoin mining'],
            'ethereum': ['ethereum blockchain', 'smart contracts', 'eth cryptocurrency'],
            'market': ['stock market chart', 'trading analysis', 'financial dashboard'],
            'defi': ['decentralized finance', 'defi protocols', 'yield farming'],
            'nft': ['nft digital art', 'non-fungible tokens', 'crypto collectibles']
        }
    
    def generate_relevant_image_url(self, title: str, content: str, 
                                  image_type: str = 'featured') -> Optional[str]:
        """Generate relevant image URL based on content"""
        try:
            logger.info(f"Generating relevant image for: {title[:50]}...")
            
            # Extract keywords from title and content
            keywords = self.extract_keywords(title + ' ' + content)
            
            # Determine image theme based on keywords
            theme = self.determine_image_theme(keywords)
            
            # Get image from appropriate source
            if self.huggingface_token:
                image_url = self.generate_ai_image(theme, image_type)
            else:
                image_url = self.get_unsplash_image(theme)
            
            if image_url:
                logger.info(f"Generated image URL: {image_url[:50]}...")
            
            return image_url
            
        except Exception as e:
            logger.error(f"Error generating image: {e}")
            return self.get_fallback_image(theme)
    
    def extract_keywords(self, text: str) -> list:
        """Extract relevant keywords from text"""
        import re
        text_lower = text.lower()
        
        # Crypto-specific keywords
        crypto_terms = ['bitcoin', 'ethereum', 'crypto', 'market', 'trading',
                       'analysis', 'bullish', 'bearish', 'defi', 'nft',
                       'blockchain', 'mining', 'staking', 'exchange']
        
        found_keywords = []
        for term in crypto_terms:
            if term in text_lower:
                found_keywords.append(term)
        
        return found_keywords[:5] if found_keywords else ['cryptocurrency']
    
    def determine_image_theme(self, keywords: list) -> str:
        """Determine image theme from keywords"""
        if 'bitcoin' in keywords:
            return 'bitcoin cryptocurrency digital gold'
        elif 'ethereum' in keywords:
            return 'ethereum blockchain smart contract'
        elif 'defi' in keywords:
            return 'decentralized finance defi protocols'
        elif 'nft' in keywords:
            return 'nft digital art blockchain collectibles'
        elif 'market' in keywords or 'trading' in keywords:
            return 'cryptocurrency market trading charts'
        elif 'bullish' in keywords:
            return 'bull market rising chart green'
        elif 'bearish' in keywords:
            return 'bear market falling chart red'
        else:
            return 'cryptocurrency blockchain digital finance'
    
    def generate_ai_image(self, prompt: str, image_type: str = 'featured') -> Optional[str]:
        """Generate AI image using HuggingFace"""
        try:
            if not self.huggingface_token:
                return None
            
            # For featured images: 1200x630
            # For content images: 800x400
            dimensions = "1200x630" if image_type == 'featured' else "800x400"
            
            # Add style modifiers
            styled_prompt = f"{prompt}, digital art, futuristic, blockchain theme, professional, high quality"
            
            # Using Stable Diffusion
            response = requests.post(
                "https://api-inference.huggingface.co/models/runwayml/stable-diffusion-v1-5",
                headers={"Authorization": f"Bearer {self.huggingface_token}"},
                json={
                    "inputs": styled_prompt,
                    "parameters": {
                        "width": 1200 if image_type == 'featured' else 800,
                        "height": 630 if image_type == 'featured' else 400,
                        "num_inference_steps": 30,
                        "guidance_scale": 7.5
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                # Save image locally and return URL
                filename = f"generated_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                filepath = f"static/generated_images/{filename}"
                
                import os
                os.makedirs(os.path.dirname(filepath), exist_ok=True)
                
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                # Return relative URL
                return f"/static/generated_images/{filename}"
            else:
                logger.warning(f"AI image generation failed: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error with AI image generation: {e}")
            return None
    
    def get_unsplash_image(self, theme: str) -> str:
        """Get relevant image from Unsplash"""
        import random
        
        # Crypto-related Unsplash collections
        crypto_collections = {
            'bitcoin': ['1620336655055-bd87c5d1d73f', '1516245834210-8f0a06e5862b'],
            'blockchain': ['1621761191319-c6fb62004040', '1620325867181-041ff5ed6f8c'],
            'trading': ['1611974789851-5c8c95e2f2c5', '1621761191319-c6fb62004040'],
            'market': ['1604594849808-dc8c3d6f5b1d', '1611974789851-5c8c95e2f2c2']
        }
        
        # Select collection based on theme
        if 'bitcoin' in theme:
            collection_id = random.choice(crypto_collections['bitcoin'])
        elif 'trading' in theme or 'market' in theme:
            collection_id = random.choice(crypto_collections['market'])
        else:
            collection_id = random.choice(crypto_collections['blockchain'])
        
        # Construct Unsplash URL with proper parameters
        return f"https://images.unsplash.com/photo-{collection_id}?w=1200&h=630&fit=crop&auto=format&q=80"
    
    def get_fallback_image(self, theme: str = 'crypto') -> str:
        """Get fallback image if all else fails"""
        # Use Picsum which always works
        width, height = 1200, 630
        import random
        seed = random.randint(1, 1000)
        return f"https://picsum.photos/seed/{seed}_{theme}/{width}/{height}"
    
    def get_multiple_images(self, content: str, count: int = 3) -> list:
        """Get multiple relevant images for content"""
        images = []
        
        # Split content into sections and get images for each
        paragraphs = content.split('\n\n')
        for i, paragraph in enumerate(paragraphs[:count]):
            if len(paragraph.strip()) > 100:  # Only for substantial paragraphs
                theme = self.determine_image_theme([self.extract_keywords(paragraph)[0] if self.extract_keywords(paragraph) else 'crypto'])
                image_url = self.get_unsplash_image(theme)
                images.append({
                    'url': image_url,
                    'alt': f"Crypto analysis image {i+1}",
                    'caption': paragraph[:100] + '...'
                })
        
        return images
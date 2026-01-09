"""
WordPress poster module for Crypto AI Automator
Integrated with your existing autoposter code
"""

import requests
from requests.auth import HTTPBasicAuth
import base64
import json
from datetime import datetime
import logging
import time
import re
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class WordPressPoster:
    """WordPress poster for OceanWP theme"""
    
    def __init__(self, site_config: Dict[str, Any]):
        self.site_name = site_config['name']
        self.site_url = site_config['url']
        self.username = site_config['username']
        self.password = site_config['password']
        self.theme = site_config.get('theme', 'oceanwp')
        
        # API endpoints
        self.api_base = f"{self.site_url}/wp-json/wp/v2"
        
        # Authentication
        credentials = f"{self.username}:{self.password}"
        token = base64.b64encode(credentials.encode()).decode()
        self.headers = {
            'Authorization': f'Basic {token}',
            'Content-Type': 'application/json'
        }
        
        # OceanWP theme settings
        self.oceanwp_settings = self._get_oceanwp_settings()
        
        logger.info(f"WordPress poster initialized for {self.site_name} ({self.theme} theme)")
    
    def _get_oceanwp_settings(self) -> Dict[str, Any]:
        """Get OceanWP theme specific settings"""
        return {
            'featured_image_position': 'above_title',
            'content_width': '1200px',
            'sidebar_display': True,
            'post_format': 'standard'
        }
    
    def test_connection(self) -> bool:
        """Test connection to WordPress site"""
        try:
            response = requests.get(
                f"{self.api_base}/posts",
                params={'per_page': 1},
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                logger.info(f"Connection successful to {self.site_name}")
                return True
            else:
                logger.error(f"Connection failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Connection error: {e}")
            return False
    
    def get_categories(self) -> List[Dict[str, Any]]:
        """Get all categories from WordPress"""
        try:
            response = requests.get(
                f"{self.api_base}/categories",
                params={'per_page': 100},
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                categories = response.json()
                logger.info(f"Retrieved {len(categories)} categories from {self.site_name}")
                return categories
            else:
                logger.error(f"Failed to get categories: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error getting categories: {e}")
            return []
    
    def create_post(self, title: str, content: str, status: str = 'draft', 
                   categories: List[int] = None, tags: List[str] = None,
                   excerpt: str = None, featured_image_id: int = None) -> Optional[int]:
        """Create a post on WordPress with OceanWP compatibility"""
        try:
            # Prepare post data
            post_data = {
                'title': title,
                'content': content,
                'status': status,
                'date': datetime.now().isoformat()
            }
            
            # Add categories if provided
            if categories:
                post_data['categories'] = categories
            
            # Add tags if provided
            if tags:
                # First, get or create tags
                tag_ids = self._get_or_create_tags(tags)
                if tag_ids:
                    post_data['tags'] = tag_ids
            
            # Add excerpt if provided
            if excerpt:
                post_data['excerpt'] = excerpt
            
            # Add featured image if provided
            if featured_image_id:
                post_data['featured_media'] = featured_image_id
            
            # Add OceanWP specific meta if needed
            if self.theme == 'oceanwp':
                post_data['meta'] = {
                    'ocean_post_layout': 'right-sidebar',
                    'ocean_both_sidebars_style': 'scs-style',
                    'ocean_sidebar': 'sidebar-1',
                    'ocean_second_sidebar': '0'
                }
            
            # Create the post
            response = requests.post(
                f"{self.api_base}/posts",
                json=post_data,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 201:
                post_info = response.json()
                post_id = post_info.get('id')
                
                logger.info(f"Post created successfully: {title} (ID: {post_id})")
                
                # If we have featured image but couldn't set it via API, try alternative
                if featured_image_id and not post_info.get('featured_media'):
                    self._set_featured_image_alternative(post_id, featured_image_id)
                
                return post_id
            else:
                logger.error(f"Failed to create post: {response.status_code}")
                logger.error(f"Response: {response.text[:200]}")
                return None
                
        except Exception as e:
            logger.error(f"Error creating post: {e}")
            return None
    
    def _get_or_create_tags(self, tags: List[str]) -> List[int]:
        """Get or create tags and return their IDs"""
        tag_ids = []
        
        for tag_name in tags:
            try:
                # Check if tag exists
                response = requests.get(
                    f"{self.api_base}/tags",
                    params={'search': tag_name, 'per_page': 1},
                    headers=self.headers,
                    timeout=10
                )
                
                if response.status_code == 200:
                    existing_tags = response.json()
                    if existing_tags:
                        tag_ids.append(existing_tags[0]['id'])
                        continue
                
                # Create new tag
                tag_data = {
                    'name': tag_name,
                    'slug': tag_name.lower().replace(' ', '-')
                }
                
                response = requests.post(
                    f"{self.api_base}/tags",
                    json=tag_data,
                    headers=self.headers,
                    timeout=15
                )
                
                if response.status_code == 201:
                    tag_info = response.json()
                    tag_ids.append(tag_info['id'])
                    
            except Exception as e:
                logger.warning(f"Error processing tag {tag_name}: {e}")
                continue
        
        return tag_ids
    
    def _set_featured_image_alternative(self, post_id: int, image_id: int) -> bool:
        """Alternative method to set featured image"""
        try:
            # Update the post with featured image
            update_data = {
                'featured_media': image_id
            }
            
            response = requests.post(
                f"{self.api_base}/posts/{post_id}",
                json=update_data,
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                logger.info(f"Featured image set for post {post_id}")
                return True
            else:
                logger.warning(f"Failed to set featured image: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error setting featured image: {e}")
            return False
    
    def upload_image(self, image_url: str, title: str = None, alt_text: str = None) -> Optional[int]:
        """Upload image to WordPress media library"""
        try:
            # Download image
            image_response = requests.get(image_url, timeout=20)
            
            if image_response.status_code != 200:
                logger.error(f"Failed to download image: {image_response.status_code}")
                return None
            
            image_data = image_response.content
            
            # Prepare upload
            filename = f"crypto_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            
            files = {
                'file': (filename, image_data, 'image/jpeg'),
                'title': (None, title or 'Crypto Market Image'),
                'alt_text': (None, alt_text or 'Cryptocurrency market analysis'),
                'caption': (None, 'Automated crypto content image'),
                'description': (None, 'Generated for crypto market intelligence report')
            }
            
            upload_headers = {
                'Content-Disposition': f'attachment; filename="{filename}"'
            }
            
            # Upload image
            response = requests.post(
                f"{self.api_base}/media",
                files=files,
                auth=HTTPBasicAuth(self.username, self.password),
                headers=upload_headers,
                timeout=60
            )
            
            if response.status_code == 201:
                media_info = response.json()
                media_id = media_info.get('id')
                
                logger.info(f"Image uploaded successfully: {media_id}")
                return media_id
            else:
                logger.error(f"Failed to upload image: {response.status_code}")
                logger.error(f"Response: {response.text[:200]}")
                return None
                
        except Exception as e:
            logger.error(f"Error uploading image: {e}")
            return None
    
    def update_post_status(self, post_id: int, status: str) -> bool:
        """Update post status"""
        try:
            update_data = {
                'status': status
            }
            
            response = requests.post(
                f"{self.api_base}/posts/{post_id}",
                json=update_data,
                headers=self.headers,
                timeout=15
            )
            
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Error updating post status: {e}")
            return False
    
    def get_post(self, post_id: int) -> Optional[Dict[str, Any]]:
        """Get post details"""
        try:
            response = requests.get(
                f"{self.api_base}/posts/{post_id}",
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error getting post: {e}")
            return None
    
    def delete_post(self, post_id: int, force: bool = True) -> bool:
        """Delete a post"""
        try:
            params = {'force': force} if force else {}
            
            response = requests.delete(
                f"{self.api_base}/posts/{post_id}",
                params=params,
                headers=self.headers,
                timeout=15
            )
            
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Error deleting post: {e}")
            return False
    
    def format_for_oceanwp(self, content: str) -> str:
        """Format content for OceanWP theme"""
        # OceanWP uses standard WordPress Gutenberg blocks
        # Your existing format_post_content function already creates OceanWP-compatible content
        
        # Add OceanWP specific CSS classes if needed
        oceanwp_classes = {
            'table': 'oceanwp-table',
            'image': 'oceanwp-image',
            'heading': 'oceanwp-heading'
        }
        
        # For now, return content as-is since your existing format is already OceanWP compatible
        return content
    
    def schedule_post(self, post_id: int, schedule_time: datetime) -> bool:
        """Schedule a post for future publication"""
        try:
            update_data = {
                'status': 'future',
                'date': schedule_time.isoformat()
            }
            
            response = requests.post(
                f"{self.api_base}/posts/{post_id}",
                json=update_data,
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                logger.info(f"Post {post_id} scheduled for {schedule_time}")
                return True
            else:
                logger.error(f"Failed to schedule post: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error scheduling post: {e}")
            return False
    
    def create_category(self, name: str, slug: str = None, 
                       parent_id: int = None, description: str = None) -> Optional[int]:
        """Create a new category"""
        try:
            category_data = {
                'name': name,
                'slug': slug or name.lower().replace(' ', '-')
            }
            
            if parent_id:
                category_data['parent'] = parent_id
            
            if description:
                category_data['description'] = description
            
            response = requests.post(
                f"{self.api_base}/categories",
                json=category_data,
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 201:
                category_info = response.json()
                category_id = category_info.get('id')
                logger.info(f"Category created: {name} (ID: {category_id})")
                return category_id
            else:
                logger.error(f"Failed to create category: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error creating category: {e}")
            return None
    
    def bulk_create_posts(self, posts_data: List[Dict[str, Any]], 
                         delay_seconds: int = 2) -> List[Dict[str, Any]]:
        """Bulk create multiple posts with delay between requests"""
        results = []
        
        for i, post_data in enumerate(posts_data):
            try:
                logger.info(f"Creating post {i+1}/{len(posts_data)}: {post_data.get('title', 'Untitled')}")
                
                # Extract post parameters
                title = post_data.get('title', '')
                content = post_data.get('content', '')
                status = post_data.get('status', 'draft')
                categories = post_data.get('categories', [])
                tags = post_data.get('tags', [])
                excerpt = post_data.get('excerpt')
                featured_image_url = post_data.get('featured_image_url')
                schedule_time = post_data.get('schedule_time')
                
                # Upload featured image if provided
                featured_image_id = None
                if featured_image_url:
                    logger.info(f"Uploading featured image for: {title}")
                    featured_image_id = self.upload_image(
                        image_url=featured_image_url,
                        title=title,
                        alt_text=f"Featured image for {title}"
                    )
                
                # Create the post
                post_id = self.create_post(
                    title=title,
                    content=content,
                    status=status,
                    categories=categories,
                    tags=tags,
                    excerpt=excerpt,
                    featured_image_id=featured_image_id
                )
                
                if post_id and schedule_time:
                    self.schedule_post(post_id, schedule_time)
                
                results.append({
                    'title': title,
                    'post_id': post_id,
                    'success': post_id is not None,
                    'image_id': featured_image_id
                })
                
                # Add delay between requests to avoid rate limiting
                if i < len(posts_data) - 1:
                    time.sleep(delay_seconds)
                    
            except Exception as e:
                logger.error(f"Error in bulk post creation for '{post_data.get('title', 'Untitled')}': {e}")
                results.append({
                    'title': post_data.get('title', 'Untitled'),
                    'post_id': None,
                    'success': False,
                    'error': str(e)
                })
        
        logger.info(f"Bulk creation completed: {len([r for r in results if r['success']])}/{len(posts_data)} successful")
        return results
    
    def get_media(self, media_id: int) -> Optional[Dict[str, Any]]:
        """Get media details"""
        try:
            response = requests.get(
                f"{self.api_base}/media/{media_id}",
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error getting media: {e}")
            return None
    
    def search_posts(self, search_term: str, per_page: int = 10) -> List[Dict[str, Any]]:
        """Search for posts"""
        try:
            response = requests.get(
                f"{self.api_base}/posts",
                params={
                    'search': search_term,
                    'per_page': per_page,
                    '_fields': 'id,title,link,date,status'
                },
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Search failed: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error searching posts: {e}")
            return []
    
    def update_post(self, post_id: int, update_data: Dict[str, Any]) -> bool:
        """Update an existing post"""
        try:
            response = requests.post(
                f"{self.api_base}/posts/{post_id}",
                json=update_data,
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                logger.info(f"Post {post_id} updated successfully")
                return True
            else:
                logger.error(f"Failed to update post: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error updating post: {e}")
            return False
    
    def get_post_formats(self) -> List[str]:
        """Get available post formats"""
        try:
            response = requests.get(
                f"{self.site_url}/wp-json/wp/v2/types/post",
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                post_type = response.json()
                return post_type.get('post_format', {}).get('enum', [])
            else:
                return ['standard']
                
        except Exception as e:
            logger.error(f"Error getting post formats: {e}")
            return ['standard']
    
    def set_post_format(self, post_id: int, post_format: str = 'standard') -> bool:
        """Set post format"""
        try:
            # For OceanWP, set via meta
            if self.theme == 'oceanwp':
                update_data = {
                    'meta': {
                        'ocean_post_layout': 'right-sidebar',
                        'ocean_post_format': post_format
                    }
                }
            else:
                # Standard WordPress post format
                update_data = {
                    'format': post_format
                }
            
            response = requests.post(
                f"{self.api_base}/posts/{post_id}",
                json=update_data,
                headers=self.headers,
                timeout=15
            )
            
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Error setting post format: {e}")
            return False
    
    def get_users(self) -> List[Dict[str, Any]]:
        """Get all users"""
        try:
            response = requests.get(
                f"{self.api_base}/users",
                params={'per_page': 100},
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get users: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error getting users: {e}")
            return []
    
    def assign_post_to_user(self, post_id: int, user_id: int) -> bool:
        """Assign post to a specific user"""
        try:
            update_data = {
                'author': user_id
            }
            
            response = requests.post(
                f"{self.api_base}/posts/{post_id}",
                json=update_data,
                headers=self.headers,
                timeout=15
            )
            
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Error assigning post to user: {e}")
            return False
    
    def get_oceanwp_options(self) -> Dict[str, Any]:
        """Get OceanWP theme options"""
        try:
            # This would require custom REST API endpoints or theme-specific API
            # For now, return basic OceanWP settings
            return {
                'theme': 'OceanWP',
                'version': '3.4.4',
                'features': [
                    'responsive_design',
                    'custom_logo',
                    'custom_header',
                    'custom_background'
                ],
                'compatible': True
            }
        except Exception as e:
            logger.warning(f"Could not get OceanWP options: {e}")
            return {}
    
    def validate_post_content(self, content: str) -> Dict[str, Any]:
        """Validate post content for WordPress compatibility"""
        issues = []
        
        # Check for common issues
        if len(content) < 100:
            issues.append("Content too short (minimum 100 characters recommended)")
        
        if '<img' in content and 'alt=' not in content:
            issues.append("Images missing alt text")
        
        if content.count('<h1>') > 1:
            issues.append("Multiple H1 tags found (should have only one)")
        
        # Check for proper HTML structure
        if content.count('<p>') < 3:
            issues.append("Low paragraph count - consider adding more content")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'word_count': len(content.split()),
            'paragraph_count': content.count('<p>'),
            'image_count': content.count('<img')
        }
    
    def generate_seo_meta(self, title: str, content: str, keywords: List[str] = None) -> Dict[str, str]:
        """Generate SEO meta tags for OceanWP"""
        
        # Extract first paragraph for meta description
        paragraphs = re.findall(r'<p>(.*?)</p>', content, re.DOTALL)
        meta_description = paragraphs[0][:155] + '...' if paragraphs else content[:155] + '...'
        
        # Generate meta keywords
        if keywords:
            meta_keywords = ', '.join(keywords[:10])
        else:
            # Extract keywords from title and content
            words = re.findall(r'\b\w{4,}\b', title + ' ' + content)
            word_freq = {}
            for word in words:
                if word.lower() not in ['this', 'that', 'with', 'from', 'your', 'have', 'they']:
                    word_freq[word] = word_freq.get(word, 0) + 1
            
            top_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]
            meta_keywords = ', '.join([word for word, _ in top_words])
        
        return {
            'meta_description': meta_description,
            'meta_keywords': meta_keywords,
            'og_title': title,
            'og_description': meta_description,
            'twitter_title': title,
            'twitter_description': meta_description
        }
    
    def create_post_with_seo(self, title: str, content: str, 
                            keywords: List[str] = None, **kwargs) -> Optional[int]:
        """Create post with SEO optimization for OceanWP"""
        
        # Generate SEO meta
        seo_meta = self.generate_seo_meta(title, content, keywords)
        
        # Create excerpt from meta description
        excerpt = kwargs.pop('excerpt', seo_meta['meta_description'])
        
        # Add SEO meta to content (OceanWP handles meta via plugins usually)
        enhanced_content = f"""
        <!-- SEO Meta Information -->
        <!-- Meta Description: {seo_meta['meta_description']} -->
        <!-- Keywords: {seo_meta['meta_keywords']} -->
        
        {content}
        
        <!-- End of Crypto AI Generated Content -->
        """
        
        # Create the post
        post_id = self.create_post(
            title=title,
            content=enhanced_content,
            excerpt=excerpt,
            **kwargs
        )
        
        if post_id:
            logger.info(f"Post created with SEO optimization: {title}")
            
            # Note: For full SEO implementation, consider using:
            # - Yoast SEO plugin API
            # - Rank Math plugin API
            # - All in One SEO plugin API
        
        return post_id
    
    def get_site_stats(self) -> Dict[str, Any]:
        """Get WordPress site statistics"""
        try:
            stats = {
                'site_name': self.site_name,
                'theme': self.theme,
                'url': self.site_url,
                'connection_tested': self.test_connection()
            }
            
            # Get post count
            response = requests.get(
                f"{self.api_base}/posts",
                params={'per_page': 1},
                headers=self.headers,
                timeout=15
            )
            
            if response.status_code == 200:
                total_posts = response.headers.get('X-WP-Total', 'Unknown')
                stats['total_posts'] = total_posts
            
            # Get category count
            categories = self.get_categories()
            stats['total_categories'] = len(categories)
            
            # Get user count
            users = self.get_users()
            stats['total_users'] = len(users)
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting site stats: {e}")
            return {
                'site_name': self.site_name,
                'error': str(e)
            }
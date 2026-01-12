import requests
import logging
import time
from typing import Dict, List, Any, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class WordPressPoster:
    def __init__(self, site_url: str, username: str, password: str):
        self.site_url = site_url.rstrip('/')
        self.username = username
        self.password = password
        self.api_url = f"{self.site_url}/wp-json/wp/v2"
        self.auth = (self.username, self.password)
        
        # Cache for categories
        self.category_cache = {}
        self.tag_cache = {}
        
        logger.info(f"WordPress poster initialized for {site_url}")

    def get_categories(self) -> List[Dict]:
        """Get all categories from WordPress"""
        try:
            response = requests.get(
                f"{self.api_url}/categories",
                params={'per_page': 100},
                auth=self.auth,
                timeout=30
            )
            
            if response.status_code == 200:
                categories = response.json()
                # Update cache
                for cat in categories:
                    self.category_cache[cat['name'].lower()] = cat['id']
                    self.category_cache[cat['slug']] = cat['id']
                logger.info(f"Retrieved {len(categories)} categories")
                return categories
            else:
                logger.error(f"Failed to get categories: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Error getting categories: {e}")
            return []

    def get_or_create_category(self, category_name: str) -> Optional[int]:
        """Get category ID by name, create if doesn't exist"""
        if not category_name:
            return None
            
        # Check cache first
        cache_key = category_name.lower()
        if cache_key in self.category_cache:
            return self.category_cache[cache_key]
        
        # Try to find existing category
        try:
            response = requests.get(
                f"{self.api_url}/categories",
                params={'search': category_name, 'per_page': 1},
                auth=self.auth,
                timeout=20
            )
            
            if response.status_code == 200:
                categories = response.json()
                if categories:
                    cat_id = categories[0]['id']
                    self.category_cache[cache_key] = cat_id
                    return cat_id
        except Exception as e:
            logger.warning(f"Error searching for category: {e}")
        
        # Create new category
        try:
            slug = category_name.lower().replace(' ', '-').replace('&', 'and')
            data = {
                'name': category_name,
                'slug': slug
            }
            
            response = requests.post(
                f"{self.api_url}/categories",
                json=data,
                auth=self.auth,
                timeout=30
            )
            
            if response.status_code == 201:
                new_cat = response.json()
                cat_id = new_cat['id']
                self.category_cache[cache_key] = cat_id
                logger.info(f"Created category: {category_name} (ID: {cat_id})")
                return cat_id
            else:
                logger.warning(f"Failed to create category '{category_name}': {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error creating category: {e}")
            return None

    def get_or_create_tag(self, tag_name: str) -> Optional[int]:
        """Get tag ID by name, create if doesn't exist"""
        if not tag_name:
            return None
            
        # Check cache
        cache_key = tag_name.lower()
        if cache_key in self.tag_cache:
            return self.tag_cache[cache_key]
        
        # Search for existing tag
        try:
            response = requests.get(
                f"{self.api_url}/tags",
                params={'search': tag_name, 'per_page': 1},
                auth=self.auth,
                timeout=20
            )
            
            if response.status_code == 200:
                tags = response.json()
                if tags:
                    tag_id = tags[0]['id']
                    self.tag_cache[cache_key] = tag_id
                    return tag_id
        except Exception as e:
            logger.warning(f"Error searching for tag: {e}")
        
        # Create new tag
        try:
            slug = tag_name.lower().replace(' ', '-')
            data = {
                'name': tag_name,
                'slug': slug
            }
            
            response = requests.post(
                f"{self.api_url}/tags",
                json=data,
                auth=self.auth,
                timeout=30
            )
            
            if response.status_code == 201:
                new_tag = response.json()
                tag_id = new_tag['id']
                self.tag_cache[cache_key] = tag_id
                logger.info(f"Created tag: {tag_name} (ID: {tag_id})")
                return tag_id
            else:
                logger.warning(f"Failed to create tag '{tag_name}': {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"Error creating tag: {e}")
            return None

    def upload_media(self, image_url: str, title: str = "Featured Image") -> Optional[int]:
        """Upload image to WordPress and return media ID"""
        if not image_url:
            return None
            
        try:
            logger.info(f"Downloading image from: {image_url}")
            
            # Download image
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            img_response = requests.get(image_url, headers=headers, timeout=60)
            
            if img_response.status_code != 200:
                logger.error(f"Failed to download image: {img_response.status_code}")
                return None
            
            # Upload to WordPress
            filename = f"featured_{int(time.time())}.jpg"
            files = {
                'file': (filename, img_response.content, 'image/jpeg')
            }
            
            data = {
                'title': title,
                'caption': 'AI Generated Featured Image',
                'alt_text': title
            }
            
            response = requests.post(
                f"{self.api_url}/media",
                files=files,
                data=data,
                auth=self.auth,
                timeout=60
            )
            
            if response.status_code == 201:
                media_data = response.json()
                media_id = media_data['id']
                logger.info(f"✅ Uploaded featured image (ID: {media_id})")
                return media_id
            else:
                logger.error(f"Failed to upload image: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error uploading media: {e}")
            return None

    def create_post(self, post_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new post in WordPress"""
        try:
            # Extract data
            title = post_data.get('title', 'Untitled Post')
            content = post_data.get('content', '')
            excerpt = post_data.get('excerpt', '')
            categories = post_data.get('categories', [])
            tags = post_data.get('tags', [])
            featured_image = post_data.get('featured_image')
            publish_now = post_data.get('publish_now', False)
            status = 'publish' if publish_now else 'draft'
            
            logger.info(f"Creating post: {title}")
            logger.info(f"Categories: {categories}")
            logger.info(f"Tags: {tags}")
            logger.info(f"Featured image: {featured_image}")
            logger.info(f"Publish now: {publish_now}")
            
            # Convert category names to IDs
            category_ids = []
            for cat_name in categories:
                cat_id = self.get_or_create_category(cat_name)
                if cat_id:
                    category_ids.append(cat_id)
            
            # Convert tag names to IDs
            tag_ids = []
            for tag_name in tags:
                tag_id = self.get_or_create_tag(tag_name)
                if tag_id:
                    tag_ids.append(tag_id)
            
            # Upload featured image if provided
            featured_media_id = None
            if featured_image:
                featured_media_id = self.upload_media(featured_image, title)
            
            # Prepare post payload
            post_payload = {
                'title': title,
                'content': content,
                'excerpt': excerpt,
                'status': status,
                'categories': category_ids if category_ids else [1],  # Default to Uncategorized
            }
            
            # Add tags if available
            if tag_ids:
                post_payload['tags'] = tag_ids
            
            # Add featured image if available
            if featured_media_id:
                post_payload['featured_media'] = featured_media_id
            
            logger.info(f"Post payload: {json.dumps(post_payload, indent=2)}")
            
            # Create the post
            response = requests.post(
                f"{self.api_url}/posts",
                json=post_payload,
                auth=self.auth,
                timeout=60
            )
            
            if response.status_code in [200, 201]:
                post_response = response.json()
                post_id = post_response['id']
                post_url = post_response.get('link', f'{self.site_url}/?p={post_id}')
                
                logger.info(f"✅ Post created successfully: {title} (ID: {post_id})")
                logger.info(f"Post URL: {post_url}")
                
                return {
                    'success': True,
                    'post_id': post_id,
                    'url': post_url,
                    'message': 'Post created successfully'
                }
            else:
                logger.error(f"Failed to create post: {response.status_code}")
                logger.error(f"Response: {response.text}")
                return {
                    'success': False,
                    'error': f"HTTP {response.status_code}: {response.text}",
                    'message': 'Failed to create post'
                }
                
        except Exception as e:
            logger.error(f"Exception creating post: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Exception creating post'
            }

    def update_post(self, post_id: int, post_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing post"""
        try:
            response = requests.post(
                f"{self.api_url}/posts/{post_id}",
                json=post_data,
                auth=self.auth,
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info(f"Updated post ID: {post_id}")
                return {'success': True, 'message': 'Post updated'}
            else:
                logger.error(f"Failed to update post {post_id}: {response.status_code}")
                return {'success': False, 'error': response.text}
                
        except Exception as e:
            logger.error(f"Error updating post: {e}")
            return {'success': False, 'error': str(e)}

    def delete_post(self, post_id: int) -> Dict[str, Any]:
        """Delete a post"""
        try:
            response = requests.delete(
                f"{self.api_url}/posts/{post_id}",
                params={'force': True},
                auth=self.auth,
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info(f"Deleted post ID: {post_id}")
                return {'success': True, 'message': 'Post deleted'}
            else:
                logger.error(f"Failed to delete post {post_id}: {response.status_code}")
                return {'success': False, 'error': response.text}
                
        except Exception as e:
            logger.error(f"Error deleting post: {e}")
            return {'success': False, 'error': str(e)}

    def get_posts(self, status: str = 'publish', per_page: int = 10) -> List[Dict]:
        """Get posts from WordPress"""
        try:
            response = requests.get(
                f"{self.api_url}/posts",
                params={'status': status, 'per_page': per_page},
                auth=self.auth,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get posts: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Error getting posts: {e}")
            return []

    def publish_post(self, post_id: int) -> Dict[str, Any]:
        """Publish a draft post"""
        try:
            response = requests.post(
                f"{self.api_url}/posts/{post_id}",
                json={'status': 'publish'},
                auth=self.auth,
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info(f"Published post ID: {post_id}")
                return {'success': True, 'message': 'Post published'}
            else:
                logger.error(f"Failed to publish post {post_id}: {response.status_code}")
                return {'success': False, 'error': response.text}
        except Exception as e:
            logger.error(f"Error publishing post: {e}")
            return {'success': False, 'error': str(e)}

    def save_scheduled_post(self, post_data: Dict[str, Any], featured_image: str = None) -> Dict[str, Any]:
        """Save a post for scheduling (accepts featured_image parameter)"""
        # Ensure featured_image is included in post_data
        if featured_image and 'featured_image' not in post_data:
            post_data['featured_image'] = featured_image
            
        return self.create_post(post_data)
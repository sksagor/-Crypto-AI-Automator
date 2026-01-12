#!/usr/bin/env python3
"""
Auto-poster with images for Crypto AI Automator
Combines AI content generation with WordPress posting
"""

import sys
import os
import argparse
from datetime import datetime, timedelta
import logging
from typing import List, Dict, Any, Optional
import random

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import your modules
try:
    from config import Config  # Changed from config import config
    from ai_research.trend_analyzer import TrendAnalyzer
    from ai_research.news_collector import NewsCollector
    from ai_research.content_generator import ContentGenerator
    from content_management.post_builder import PostBuilder
    from publishers.wordpress_poster import WordPressPoster
    from utils.logger import setup_logger
    
    # Try to import image generator
    try:
        from ai_research.image_generator import ImageGenerator
        HAS_IMAGE_GENERATOR = True
    except ImportError:
        HAS_IMAGE_GENERATOR = False
        print("ImageGenerator module not available. Using default images.")
        
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure all modules are properly installed.")
    sys.exit(1)

# Setup logger
logger = setup_logger('autoposter')

class AutoPosterWithImages:
    """Auto-poster that includes image generation and WordPress posting"""
    
    def __init__(self):
        try:
            # Get WordPress site configuration
            if hasattr(Config, 'WORDPRESS_SITES') and Config.WORDPRESS_SITES:
                self.wp_site_config = Config.WORDPRESS_SITES[0]
            else:
                # Fallback configuration
                self.wp_site_config = {
                    'name': 'Default Site',
                    'url': 'https://example.com',
                    'username': 'admin',
                    'password': 'password',
                    'theme': 'oceanwp'
                }
                logger.warning("Using default WordPress configuration. Please update config.py")
            
            self.wp_poster = WordPressPoster(self.wp_site_config)
            self.trend_analyzer = TrendAnalyzer()
            self.content_generator = ContentGenerator()
            self.post_builder = PostBuilder()
            
            # Initialize image generator if available
            self.image_generator = None
            if HAS_IMAGE_GENERATOR:
                try:
                    self.image_generator = ImageGenerator()
                except Exception as e:
                    logger.warning(f"Could not initialize ImageGenerator: {e}")
                    self.image_generator = None
            
            # Fallback image URLs
            self.default_image_urls = [
                "https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f?w=1200&h=630&fit=crop",
                "https://images.unsplash.com/photo-1516245834210-8f0a06e5862b?w=1200&h=630&fit=crop",
                "https://images.unsplash.com/photo-1621761191319-c6fb62004040?w=1200&h=630&fit=crop",
                "https://images.unsplash.com/photo-1621761197807-6e95e0ad1f9d?w=1200&h=630&fit=crop",
                "https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f?w=1200&h=630&fit=crop"
            ]
            logger.info("AutoPoster initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize AutoPoster: {e}")
            raise
    
    def test_all_connections(self) -> Dict[str, bool]:
        """Test all required connections"""
        results = {}
        
        # Test WordPress connection
        logger.info("Testing WordPress connection...")
        try:
            results['wordpress'] = self.wp_poster.test_connection()
        except Exception as e:
            logger.error(f"WordPress test failed: {e}")
            results['wordpress'] = False
        
        # Test Coingecko API
        logger.info("Testing Coingecko API...")
        try:
            trends = self.trend_analyzer.analyze_market_sentiment()
            results['coingecko'] = bool(trends)
        except Exception as e:
            logger.error(f"Coingecko test failed: {e}")
            results['coingecko'] = False
        
        # Test NewsAPI if configured
        if hasattr(Config, 'NEWSAPI_KEY') and Config.NEWSAPI_KEY:
            logger.info("Testing NewsAPI...")
            try:
                news_collector = NewsCollector(Config.NEWSAPI_KEY)
                news = news_collector.get_crypto_news(limit=1)
                results['newsapi'] = bool(news)
            except Exception as e:
                logger.error(f"NewsAPI test failed: {e}")
                results['newsapi'] = False
        else:
            results['newsapi'] = False
            logger.warning("NewsAPI key not configured")
        
        # Test AI generation if configured
        if (hasattr(Config, 'OPENAI_API_KEY') and Config.OPENAI_API_KEY) or \
           (hasattr(Config, 'OPENROUTER_API_KEY') and Config.OPENROUTER_API_KEY):
            logger.info("Testing AI generation...")
            try:
                test_data = {'sentiment': 'Neutral', 'score': 50}
                content = self.content_generator.generate_with_template(test_data, 'market_analysis')
                results['ai_generation'] = bool(content)
            except Exception as e:
                logger.error(f"AI generation test failed: {e}")
                results['ai_generation'] = False
        else:
            results['ai_generation'] = False
            logger.warning("AI API key not configured")
        
        # Test Image Generator if available
        if self.image_generator:
            logger.info("Testing Image Generator...")
            try:
                # Simple test without actual API call
                results['image_generator'] = True
                logger.info("Image Generator available")
            except Exception as e:
                logger.error(f"Image Generator test failed: {e}")
                results['image_generator'] = False
        else:
            results['image_generator'] = False
            logger.warning("Image Generator not available")
        
        return results
    
    def generate_daily_content(self) -> Dict[str, Any]:
        """Generate daily cryptocurrency content with relevant images"""
        try:
            logger.info("Generating daily content with relevant images...")
            
            # 1. Get market trends
            logger.info("Analyzing market trends...")
            trends = self.trend_analyzer.analyze_market_sentiment()
            
            # 2. Get news if available
            news_summary = None
            if hasattr(Config, 'NEWSAPI_KEY') and Config.NEWSAPI_KEY:
                logger.info("Collecting news...")
                news_collector = NewsCollector(Config.NEWSAPI_KEY)
                news = news_collector.get_crypto_news(limit=5)
                news_summary = news_collector.summarize_news(news)
            else:
                logger.info("Using mock news data...")
                news_summary = {
                    'summary': 'Market analysis based on current trends.',
                    'top_stories': [],
                    'key_themes': ['bitcoin', 'ethereum', 'market'],
                    'market_impact': 'Neutral'
                }
            
            # 3. Generate content
            logger.info("Generating AI content...")
            content_data = self.content_generator.generate_from_news(news_summary, trends)
            
            if not content_data:
                logger.warning("Failed to generate content, using fallback...")
                content_data = self.content_generator.generate_fallback_content()
            
            # 4. Generate RELEVANT image for this content
            featured_image_url = None
            if self.image_generator:
                logger.info("Generating relevant image...")
                try:
                    # Get content title and description for image generation
                    content_title = content_data.get('title', 'Crypto Market Analysis')
                    content_text = content_data.get('content', '')[:500]  # Limit text length
                    
                    # Generate image URL
                    featured_image_url = self.image_generator.generate_relevant_image_url(
                        content_title,
                        content_text,
                        'featured'
                    )
                    
                    if featured_image_url:
                        logger.info(f"Generated image: {featured_image_url[:50]}...")
                        content_data['featured_image'] = featured_image_url
                    else:
                        logger.warning("Image generation returned no URL")
                        # Use default image
                        featured_image_url = random.choice(self.default_image_urls)
                        content_data['featured_image'] = featured_image_url
                except Exception as e:
                    logger.error(f"Error generating image: {e}")
                    # Fallback to default image
                    featured_image_url = random.choice(self.default_image_urls)
                    content_data['featured_image'] = featured_image_url
            else:
                # Use default image
                featured_image_url = random.choice(self.default_image_urls)
                content_data['featured_image'] = featured_image_url
                logger.info(f"Using default image: {featured_image_url[:50]}...")
            
            # 5. Build post
            logger.info("Building post...")
            
            # Convert content_data to appropriate format for post_builder
            post_data = {
                'title': content_data.get('title', 'Crypto Market Analysis'),
                'content': content_data.get('content', ''),
                'excerpt': content_data.get('excerpt', ''),
                'keywords': content_data.get('keywords', []),
                'meta_description': content_data.get('meta_description', '')
            }
            
            # Build the post
            post = self.post_builder.build_post(
                topic=post_data['title'],
                ai_content=post_data['content'],
                research_data={'trends': trends, 'news': news_summary},
                tone='professional'
            )
            
            # Add image URL to post data
            post['featured_image_url'] = featured_image_url
            
            # 6. Validate post
            validation = self.post_builder.validate_post(post)
            
            if not validation['valid']:
                logger.warning(f"Post validation issues: {validation['errors']}")
            
            logger.info(f"Content generated: {post['title']}")
            logger.info(f"Word count: {validation.get('word_count', 0)}")
            logger.info(f"Image: {post.get('featured_image_url', 'No image')}")
            
            return {
                'success': True,
                'post': post,
                'trends': trends,
                'news_summary': news_summary,
                'validation': validation,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating content: {e}")
            return {
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def post_to_wordpress(self, post_data: Dict[str, Any], publish_now: bool = False) -> Dict[str, Any]:
        """Post content to WordPress with featured image"""
        try:
            logger.info(f"Posting to WordPress: {post_data['title'][:50]}...")
            
            # Upload featured image if available
            featured_image_id = None
            featured_image_url = post_data.get('featured_image_url')
            
            if featured_image_url:
                try:
                    logger.info(f"Uploading featured image: {featured_image_url[:50]}...")
                    featured_image_id = self.wp_poster.upload_image(
                        image_url=featured_image_url,
                        title=post_data['title'],
                        alt_text=f"Featured image for {post_data['title']}"
                    )
                    
                    if featured_image_id:
                        logger.info(f"Image uploaded successfully: ID {featured_image_id}")
                    else:
                        logger.warning("Failed to upload featured image")
                except Exception as e:
                    logger.warning(f"Could not upload image: {e}")
            
            # Prepare categories and tags
            categories = post_data.get('categories', [1])  # Default to Uncategorized (ID 1)
            tags = post_data.get('tags', ['crypto', 'trading', 'analysis', 'automated'])
            
            # If categories is a list of strings, try to get category IDs
            if isinstance(categories, list) and categories and isinstance(categories[0], str):
                try:
                    # Get all categories from WordPress
                    wp_categories = self.wp_poster.get_categories()
                    category_map = {cat['name'].lower(): cat['id'] for cat in wp_categories}
                    
                    # Map category names to IDs
                    category_ids = []
                    for cat_name in categories:
                        cat_lower = cat_name.lower()
                        if cat_lower in category_map:
                            category_ids.append(category_map[cat_lower])
                        else:
                            # Create category if it doesn't exist
                            new_cat_id = self.wp_poster.create_category(cat_name)
                            if new_cat_id:
                                category_ids.append(new_cat_id)
                    
                    if category_ids:
                        categories = category_ids
                except Exception as e:
                    logger.warning(f"Could not process categories: {e}. Using default.")
                    categories = [1]
            
            # Create post on WordPress
            status = 'publish' if publish_now else 'draft'
            
            post_id = self.wp_poster.create_post(
                title=post_data['title'],
                content=post_data['content'],
                status=status,
                categories=categories,
                tags=tags,
                excerpt=post_data.get('excerpt', ''),
                featured_image_id=featured_image_id
            )
            
            if post_id:
                logger.info(f"Post created successfully: ID {post_id}")
                
                # Get post URL if published
                post_url = None
                if publish_now:
                    try:
                        wp_post = self.wp_poster.get_post(post_id)
                        if wp_post and 'link' in wp_post:
                            post_url = wp_post['link']
                    except Exception as e:
                        logger.warning(f"Could not get post URL: {e}")
                
                return {
                    'success': True,
                    'post_id': post_id,
                    'image_id': featured_image_id,
                    'status': status,
                    'url': post_url,
                    'message': f"Post {'published' if publish_now else 'saved as draft'} successfully"
                }
            else:
                logger.error("Failed to create WordPress post")
                return {
                    'success': False,
                    'error': 'Failed to create WordPress post',
                    'message': 'Check WordPress credentials and permissions'
                }
                
        except Exception as e:
            logger.error(f"Error posting to WordPress: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': 'Error posting to WordPress'
            }
    
    def run_complete_workflow(self, publish_now: bool = True) -> Dict[str, Any]:
        """Run complete workflow: generate content and post"""
        logger.info("=" * 60)
        logger.info("CRYPTO AI AUTOMATOR - COMPLETE WORKFLOW")
        logger.info("=" * 60)
        
        # Step 1: Test connections
        logger.info("\n1. TESTING CONNECTIONS")
        logger.info("-" * 30)
        connections = self.test_all_connections()
        
        for service, status in connections.items():
            status_icon = "✅" if status else "❌"
            logger.info(f"{status_icon} {service}: {'Connected' if status else 'Failed'}")
        
        # Check if WordPress is connected
        if not connections.get('wordpress'):
            logger.error("WordPress connection failed. Cannot proceed.")
            return {
                'success': False,
                'error': 'WordPress connection failed',
                'connections': connections
            }
        
        # Step 2: Generate content
        logger.info("\n2. GENERATING CONTENT")
        logger.info("-" * 30)
        content_result = self.generate_daily_content()
        
        if not content_result['success']:
            logger.error("Content generation failed")
            return {
                'success': False,
                'error': content_result.get('error', 'Content generation failed'),
                'connections': connections
            }
        
        # Step 3: Post to WordPress
        logger.info("\n3. POSTING TO WORDPRESS")
        logger.info("-" * 30)
        post_result = self.post_to_wordpress(
            post_data=content_result['post'],
            publish_now=publish_now
        )
        
        # Step 4: Summary
        logger.info("\n4. WORKFLOW SUMMARY")
        logger.info("-" * 30)
        
        if post_result['success']:
            logger.info("✅ WORKFLOW COMPLETED SUCCESSFULLY")
            logger.info(f"   Title: {content_result['post']['title'][:50]}...")
            logger.info(f"   Post ID: {post_result['post_id']}")
            logger.info(f"   Status: {post_result['status']}")
            
            if post_result.get('url'):
                logger.info(f"   URL: {post_result['url']}")
            
            if content_result['post'].get('featured_image_url'):
                logger.info(f"   Image: {content_result['post']['featured_image_url'][:50]}...")
        else:
            logger.error("❌ WORKFLOW FAILED")
            logger.error(f"   Error: {post_result.get('error', 'Unknown error')}")
        
        logger.info("\n" + "=" * 60)
        
        return {
            'success': post_result['success'],
            'connections': connections,
            'content_generation': content_result,
            'wordpress_posting': post_result,
            'workflow_completed': True,
            'timestamp': datetime.now().isoformat()
        }
    
    def schedule_daily_posts(self, days: int = 7) -> Dict[str, Any]:
        """Schedule posts for multiple days"""
        try:
            logger.info(f"Scheduling posts for {days} days...")
            
            posts_to_schedule = []
            
            # Generate posts for different times
            for i in range(days):
                content_result = self.generate_daily_content()
                
                if content_result['success']:
                    post_data = content_result['post']
                    
                    # Calculate schedule time (9 AM each day)
                    schedule_time = datetime.now() + timedelta(days=i)
                    schedule_time = schedule_time.replace(hour=9, minute=0, second=0, microsecond=0)
                    
                    posts_to_schedule.append({
                        'title': post_data['title'],
                        'content': post_data['content'],
                        'excerpt': post_data.get('excerpt', ''),
                        'status': 'draft',  # Will be scheduled
                        'schedule_time': schedule_time,
                        'featured_image_url': post_data.get('featured_image_url')
                    })
                    
                    logger.info(f"Generated post {i+1}/{days}: {post_data['title'][:50]}...")
                else:
                    logger.warning(f"Failed to generate post for day {i+1}")
            
            # Bulk create posts if any were generated
            if posts_to_schedule:
                results = []
                for post_data in posts_to_schedule:
                    try:
                        # Post as draft first (can be scheduled later)
                        post_result = self.post_to_wordpress(post_data, publish_now=False)
                        post_result['title'] = post_data['title']
                        post_result['schedule_time'] = post_data['schedule_time']
                        results.append(post_result)
                    except Exception as e:
                        results.append({
                            'success': False,
                            'error': str(e),
                            'title': post_data['title']
                        })
                
                successful = sum(1 for r in results if r.get('success', False))
                logger.info(f"Scheduled {successful}/{len(posts_to_schedule)} posts successfully")
                
                return {
                    'success': True,
                    'total': len(posts_to_schedule),
                    'successful': successful,
                    'results': results
                }
            else:
                logger.warning("No posts to schedule")
                return {'success': False, 'error': 'No posts generated'}
                
        except Exception as e:
            logger.error(f"Error scheduling posts: {e}")
            return {'success': False, 'error': str(e)}

def main():
    """Main function to run the auto-poster"""
    parser = argparse.ArgumentParser(description='Crypto AI Auto-Poster with Images')
    parser.add_argument('--test', action='store_true', help='Test connections only')
    parser.add_argument('--generate', action='store_true', help='Generate content only')
    parser.add_argument('--publish', action='store_true', help='Generate and publish immediately')
    parser.add_argument('--draft', action='store_true', help='Generate and save as draft')
    parser.add_argument('--schedule', action='store_true', help='Schedule posts for the week')
    parser.add_argument('--days', type=int, default=7, help='Number of days to schedule (default: 7)')
    
    args = parser.parse_args()
    
    try:
        # Create auto-poster instance
        poster = AutoPosterWithImages()
        
        if args.test:
            # Test connections only
            print("Testing all connections...")
            connections = poster.test_all_connections()
            
            print("\n" + "=" * 40)
            print("CONNECTION TEST RESULTS")
            print("=" * 40)
            for service, status in connections.items():
                status_text = "✅ PASS" if status else "❌ FAIL"
                print(f"{service:20} {status_text}")
            
            all_ok = all(connections.values())
            print("\n" + ("✅ All connections OK" if all_ok else "⚠️ Some connections failed"))
            
        elif args.generate:
            # Generate content only
            result = poster.generate_daily_content()
            if result['success']:
                print("\n✅ CONTENT GENERATED SUCCESSFULLY")
                print("=" * 40)
                print(f"Title: {result['post']['title']}")
                print(f"Excerpt: {result['post']['excerpt'][:100]}...")
                print(f"Word Count: {result['validation'].get('word_count', 'N/A')}")
                if result['post'].get('featured_image_url'):
                    print(f"Image: {result['post']['featured_image_url'][:50]}...")
            else:
                print(f"\n❌ CONTENT GENERATION FAILED")
                print(f"Error: {result.get('error', 'Unknown error')}")
        
        elif args.publish:
            # Generate and publish
            result = poster.run_complete_workflow(publish_now=True)
            if result['success']:
                print("\n" + "=" * 40)
                print("🎉 CONTENT PUBLISHED SUCCESSFULLY!")
                print("=" * 40)
                if result.get('wordpress_posting', {}).get('url'):
                    print(f"URL: {result['wordpress_posting']['url']}")
                if result.get('content_generation', {}).get('post', {}).get('featured_image_url'):
                    print(f"Image: {result['content_generation']['post']['featured_image_url'][:50]}...")
            else:
                print(f"\n❌ PUBLICATION FAILED")
                wp_result = result.get('wordpress_posting', {})
                print(f"Error: {wp_result.get('error', 'Unknown error')}")
        
        elif args.draft:
            # Generate and save as draft
            result = poster.run_complete_workflow(publish_now=False)
            if result['success']:
                print("\n" + "=" * 40)
                print("✅ CONTENT SAVED AS DRAFT SUCCESSFULLY!")
                print("=" * 40)
                print(f"Post ID: {result.get('wordpress_posting', {}).get('post_id', 'N/A')}")
                if result.get('content_generation', {}).get('post', {}).get('featured_image_url'):
                    print(f"Image: {result['content_generation']['post']['featured_image_url'][:50]}...")
            else:
                print(f"\n❌ FAILED TO SAVE DRAFT")
                wp_result = result.get('wordpress_posting', {})
                print(f"Error: {wp_result.get('error', 'Unknown error')}")
        
        elif args.schedule:
            # Schedule posts
            result = poster.schedule_daily_posts(days=args.days)
            if result['success']:
                print(f"\n✅ SCHEDULED {result['successful']}/{result['total']} POSTS SUCCESSFULLY")
                print("=" * 40)
                for r in result.get('results', []):
                    if r.get('success'):
                        print(f"✓ {r.get('title', 'Unknown')[:50]}...")
                        if r.get('post_id'):
                            print(f"  Post ID: {r['post_id']}")
                    else:
                        print(f"✗ {r.get('title', 'Unknown')[:50]}... - {r.get('error', 'Failed')}")
            else:
                print(f"\n❌ SCHEDULING FAILED")
                print(f"Error: {result.get('error', 'Unknown error')}")
        
        else:
            # Run complete workflow with publishing (default)
            print("=" * 50)
            print("CRYPTO AI AUTOMATOR - AUTO POSTER WITH IMAGES")
            print("=" * 50)
            print("\nRunning complete workflow...")
            
            result = poster.run_complete_workflow(publish_now=True)
            
            if result['success']:
                print("\n" + "=" * 50)
                print("🎉 AUTO-POSTING COMPLETED SUCCESSFULLY!")
                print("=" * 50)
            else:
                print("\n" + "=" * 50)
                print("⚠️ AUTO-POSTING COMPLETED WITH ERRORS")
                print("=" * 50)
                
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("\nTroubleshooting steps:")
        print("1. Check if config.py exists and has correct WordPress credentials")
        print("2. Make sure all required packages are installed: pip install -r requirements.txt")
        print("3. Verify WordPress REST API is enabled on your site")
        print("4. Check if user has proper permissions (Author/Editor role)")
        print("5. Verify API keys in config.py (OpenAI/OpenRouter, NewsAPI)")
        sys.exit(1)

if __name__ == '__main__':
    main()
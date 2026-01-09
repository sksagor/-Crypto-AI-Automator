"""
Scheduler for Crypto AI Automator
"""

from flask_apscheduler import APScheduler
from datetime import datetime, timedelta
import logging
from typing import List, Dict, Any

from database.models import db, ScheduledPost
from publishers.wordpress_poster import WordPressPoster
from ai_research.trend_analyzer import TrendAnalyzer
from ai_research.content_generator import ContentGenerator
from content_management.post_builder import PostBuilder
from config import Config

logger = logging.getLogger(__name__)

# Initialize scheduler
scheduler = APScheduler()

def init_scheduler(app):
    """Initialize the scheduler with Flask app"""
    scheduler.init_app(app)
    
    # Add jobs
    register_jobs(app)
    
    # Start scheduler
    scheduler.start()
    logger.info("Scheduler initialized and started")
    
    return scheduler

def register_jobs(app):
    """Register all scheduled jobs"""
    
    # Daily market analysis at configured times
    schedule_times = Config.SCHEDULE_TIMES
    
    for time_name, time_str in schedule_times.items():
        if time_str:
            try:
                hour, minute = map(int, time_str.split(':'))
                
                @scheduler.task('cron', id=f'daily_{time_name}_post', hour=hour, minute=minute)
                def scheduled_post_job():
                    with app.app_context():
                        logger.info(f"Running scheduled {time_name} post")
                        create_scheduled_content()
                        
            except ValueError:
                logger.warning(f"Invalid time format for {time_name}: {time_str}")
    
    # Check for scheduled posts every 10 minutes
    @scheduler.task('interval', id='check_scheduled_posts', minutes=10)
    def check_scheduled_posts_job():
        with app.app_context():
            logger.info("Checking for scheduled posts to publish")
            publish_scheduled_posts()
    
    # Daily content generation test at 8 AM
    @scheduler.task('cron', id='daily_content_test', hour=8, minute=0)
    def daily_content_test():
        with app.app_context():
            logger.info("Running daily content generation test")
            test_content_generation()
    
    # Weekly analytics at Sunday 9 AM
    @scheduler.task('cron', id='weekly_analytics', day_of_week='sun', hour=9, minute=0)
    def weekly_analytics():
        with app.app_context():
            logger.info("Generating weekly analytics")
            generate_weekly_report()

def create_scheduled_content():
    """Create content based on current trends"""
    try:
        logger.info("Creating scheduled content...")
        
        # Get current market trends
        analyzer = TrendAnalyzer()
        trends = analyzer.analyze_market_sentiment()
        
        # Get news
        from ai_research.news_collector import NewsCollector
        news_collector = NewsCollector(Config.NEWSAPI_KEY)
        news = news_collector.get_crypto_news(limit=5)
        news_summary = news_collector.summarize_news(news)
        
        # Generate content
        generator = ContentGenerator()
        content_data = generator.generate_from_news(news_summary, trends)
        
        if not content_data:
            logger.warning("Failed to generate content")
            return
        
        # Build post
        builder = PostBuilder()
        post = builder.build_post(content_data, post_type='market_analysis')
        
        # Schedule for immediate publishing (or next available slot)
        publish_time = datetime.utcnow() + timedelta(minutes=5)
        
        # Save to database
        from database.db_handler import save_scheduled_post
        post_id = save_scheduled_post(
            title=post['title'],
            content=post['content'],
            publish_date=publish_time,
            platforms=['wordpress'],
            excerpt=post['excerpt']
        )
        
        logger.info(f"Scheduled post created: {post['title'][:50]}... (ID: {post_id})")
        
        return post_id
        
    except Exception as e:
        logger.error(f"Error creating scheduled content: {e}")

def publish_scheduled_posts():
    """Publish posts that are scheduled for now"""
    try:
        # Get posts to publish
        posts = ScheduledPost.query.filter(
            ScheduledPost.publish_date <= datetime.utcnow(),
            ScheduledPost.status == 'scheduled'
        ).all()
        
        if not posts:
            logger.info("No posts to publish")
            return
        
        logger.info(f"Found {len(posts)} posts to publish")
        
        for post in posts:
            logger.info(f"Publishing post: {post.title}")
            success = publish_single_post(post)
            
            if success:
                logger.info(f"Successfully published post: {post.id}")
            else:
                logger.error(f"Failed to publish post: {post.id}")
                
    except Exception as e:
        logger.error(f"Error publishing scheduled posts: {e}")

def publish_single_post(post: ScheduledPost) -> bool:
    """Publish a single post to all platforms"""
    try:
        platforms = post.platforms.split(',') if post.platforms else ['wordpress']
        
        results = {
            'wordpress': {},
            'social': {}
        }
        
        # Publish to WordPress if selected
        if 'wordpress' in platforms:
            wp_sites = Config.WORDPRESS_SITES
            
            for site_config in wp_sites:
                if not site_config.get('enabled', True):
                    continue
                
                try:
                    poster = WordPressPoster(site_config)
                    
                    # Get categories from post or use defaults
                    categories = []
                    if post.wp_categories:
                        categories = [int(cat_id) for cat_id in post.wp_categories.split(',')]
                    
                    # Create post
                    wp_post_id = poster.create_post(
                        title=post.title,
                        content=post.content,
                        status='publish',
                        categories=categories,
                        excerpt=post.excerpt
                    )
                    
                    if wp_post_id:
                        results['wordpress'][site_config['name']] = {
                            'success': True,
                            'post_id': wp_post_id
                        }
                        
                        # Update post in database
                        post.wp_post_id = wp_post_id
                        post.wp_site = site_config['name']
                        
                        logger.info(f"Published to {site_config['name']}: {wp_post_id}")
                    else:
                        results['wordpress'][site_config['name']] = {
                            'success': False,
                            'error': 'Failed to create post'
                        }
                        
                except Exception as e:
                    logger.error(f"Error publishing to {site_config['name']}: {e}")
                    results['wordpress'][site_config['name']] = {
                        'success': False,
                        'error': str(e)
                    }
        
        # Update post status
        post.status = 'published'
        post.published_at = datetime.utcnow()
        post.publish_results = str(results)
        post.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        logger.info(f"Successfully published post: {post.title}")
        return True
        
    except Exception as e:
        logger.error(f"Error publishing post {post.id}: {e}")
        
        # Update post status to failed
        post.status = 'failed'
        post.error_message = str(e)
        post.updated_at = datetime.utcnow()
        db.session.commit()
        
        return False

def test_content_generation():
    """Test content generation without publishing"""
    try:
        logger.info("Testing content generation...")
        
        # Get trends
        analyzer = TrendAnalyzer()
        trends = analyzer.analyze_market_sentiment()
        
        logger.info(f"Market sentiment: {trends.get('sentiment', 'unknown')}")
        
        # Test news collection if API key is available
        if Config.NEWSAPI_KEY:
            from ai_research.news_collector import NewsCollector
            news_collector = NewsCollector(Config.NEWSAPI_KEY)
            news = news_collector.get_crypto_news(limit=3)
            logger.info(f"Retrieved {len(news)} news articles")
        
        # Test WordPress connection
        site_config = Config.WORDPRESS_SITES[0]
        poster = WordPressPoster(site_config)
        
        if poster.test_connection():
            categories = poster.get_categories()
            logger.info(f"WordPress connection successful. Categories: {len(categories)}")
        else:
            logger.warning("WordPress connection test failed")
        
        logger.info("Content generation test completed")
        
    except Exception as e:
        logger.error(f"Content generation test failed: {e}")

def generate_weekly_report():
    """Generate weekly analytics report"""
    try:
        # Get statistics for the past week
        week_ago = datetime.utcnow() - timedelta(days=7)
        
        posts_created = ScheduledPost.query.filter(
            ScheduledPost.created_at >= week_ago
        ).count()
        
        posts_published = ScheduledPost.query.filter(
            ScheduledPost.status == 'published',
            ScheduledPost.published_at >= week_ago
        ).count()
        
        posts_failed = ScheduledPost.query.filter(
            ScheduledPost.status == 'failed',
            ScheduledPost.updated_at >= week_ago
        ).count()
        
        logger.info("=" * 50)
        logger.info("WEEKLY ANALYTICS REPORT")
        logger.info("=" * 50)
        logger.info(f"Period: Last 7 days")
        logger.info(f"Posts Created: {posts_created}")
        logger.info(f"Posts Published: {posts_published}")
        logger.info(f"Posts Failed: {posts_failed}")
        logger.info(f"Success Rate: {(posts_published/max(posts_created,1))*100:.1f}%")
        logger.info("=" * 50)
        
        # Save to analytics table
        from database.db_handler import update_analytics
        today = datetime.utcnow().date()
        
        update_analytics(today, 'posts_created', posts_created)
        update_analytics(today, 'posts_published', posts_published)
        update_analytics(today, 'posts_failed', posts_failed)
        
    except Exception as e:
        logger.error(f"Error generating weekly report: {e}")

def schedule_custom_post(title: str, content: str, publish_time: datetime, 
                        platforms: List[str] = None) -> int:
    """Schedule a custom post"""
    try:
        if platforms is None:
            platforms = ['wordpress']
        
        # Build post
        builder = PostBuilder()
        post_data = {
            'title': title,
            'content': content,
            'type': 'custom'
        }
        post = builder.build_post(post_data, post_type='custom')
        
        # Save to database
        from database.db_handler import save_scheduled_post
        post_id = save_scheduled_post(
            title=post['title'],
            content=post['content'],
            publish_date=publish_time,
            platforms=platforms,
            excerpt=post['excerpt']
        )
        
        logger.info(f"Custom post scheduled: {title} for {publish_time}")
        return post_id
        
    except Exception as e:
        logger.error(f"Error scheduling custom post: {e}")
        return None
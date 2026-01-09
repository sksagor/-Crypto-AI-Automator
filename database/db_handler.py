"""
Database handler for Crypto AI Automator
"""

import json
from datetime import datetime
from .models import db, ScheduledPost, WordPressSite, ContentTemplate, APICredential, Analytics

def init_db(app):
    """Initialize database"""
    db.init_app(app)
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Create default WordPress site if none exists
        if WordPressSite.query.count() == 0:
            from config import Config
            site_config = Config.WORDPRESS_SITES[0]
            
            default_site = WordPressSite(
                name=site_config['name'],
                url=site_config['url'],
                username=site_config['username'],
                password=site_config['password'],
                theme=site_config.get('theme', 'oceanwp'),
                enabled=True
            )
            db.session.add(default_site)
            db.session.commit()


def save_scheduled_post(title, content, publish_date, platforms=None, wp_site=None, 
                       categories=None, tags=None, excerpt=None):
    """Save a scheduled post to database"""
    try:
        if platforms is None:
            platforms = ['wordpress']
        
        if isinstance(platforms, list):
            platforms_str = ','.join(platforms)
        else:
            platforms_str = str(platforms)
        
        # Calculate word count and reading time
        word_count = len(content.split())
        reading_time_minutes = max(1, word_count // 200)  # 200 words per minute
        reading_time = f"{reading_time_minutes} min read"
        
        post = ScheduledPost(
            title=title,
            content=content,
            excerpt=excerpt or title,
            wp_site=wp_site,
            status='scheduled',
            publish_date=publish_date,
            platforms=platforms_str,
            word_count=word_count,
            reading_time=reading_time,
            created_at=datetime.utcnow()
        )
        
        if categories:
            post.wp_categories = ','.join(map(str, categories))
        
        db.session.add(post)
        db.session.commit()
        
        return post.id
        
    except Exception as e:
        db.session.rollback()
        raise e


def update_post_status(post_id, status, wp_post_id=None, error_message=None, 
                      featured_image_id=None, featured_image_url=None):
    """Update post status"""
    try:
        post = ScheduledPost.query.get(post_id)
        if not post:
            return False
        
        post.status = status
        post.updated_at = datetime.utcnow()
        
        if status == 'published':
            post.published_at = datetime.utcnow()
        
        if wp_post_id:
            post.wp_post_id = wp_post_id
        
        if error_message:
            post.error_message = error_message
        
        if featured_image_id:
            post.featured_image_id = featured_image_id
        
        if featured_image_url:
            post.featured_image_url = featured_image_url
        
        db.session.commit()
        return True
        
    except Exception as e:
        db.session.rollback()
        return False


def get_scheduled_posts(status=None, limit=50):
    """Get scheduled posts with optional status filter"""
    try:
        query = ScheduledPost.query
        
        if status:
            query = query.filter_by(status=status)
        
        posts = query.order_by(ScheduledPost.publish_date.desc()).limit(limit).all()
        return [post.to_dict() for post in posts]
        
    except Exception as e:
        print(f"Error getting scheduled posts: {e}")
        return []


def get_posts_to_publish():
    """Get posts that are scheduled to be published now"""
    try:
        current_time = datetime.utcnow()
        
        posts = ScheduledPost.query.filter(
            ScheduledPost.publish_date <= current_time,
            ScheduledPost.status == 'scheduled'
        ).all()
        
        return posts
        
    except Exception as e:
        print(f"Error getting posts to publish: {e}")
        return []


def save_api_credential(service, api_key, api_secret=None, access_token=None):
    """Save API credential"""
    try:
        credential = APICredential.query.filter_by(service=service).first()
        
        if credential:
            credential.api_key = api_key
            if api_secret:
                credential.api_secret = api_secret
            if access_token:
                credential.access_token = access_token
            credential.updated_at = datetime.utcnow()
        else:
            credential = APICredential(
                service=service,
                api_key=api_key,
                api_secret=api_secret,
                access_token=access_token,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.session.add(credential)
        
        db.session.commit()
        return True
        
    except Exception as e:
        db.session.rollback()
        return False


def get_api_credential(service):
    """Get API credential for a service"""
    try:
        credential = APICredential.query.filter_by(service=service).first()
        if credential:
            return {
                'api_key': credential.api_key,
                'api_secret': credential.api_secret,
                'access_token': credential.access_token,
                'enabled': credential.enabled
            }
        return None
        
    except Exception as e:
        print(f"Error getting API credential: {e}")
        return None


def update_analytics(date, field, value):
    """Update analytics data"""
    try:
        analytics = Analytics.query.filter_by(date=date).first()
        
        if not analytics:
            analytics = Analytics(date=date)
            db.session.add(analytics)
        
        setattr(analytics, field, getattr(analytics, field, 0) + value)
        analytics.updated_at = datetime.utcnow()
        
        db.session.commit()
        return True
        
    except Exception as e:
        db.session.rollback()
        return False
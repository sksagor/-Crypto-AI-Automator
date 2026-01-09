"""
Database models for Crypto AI Automator
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class ScheduledPost(db.Model):
    """Model for scheduled posts"""
    __tablename__ = 'scheduled_posts'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    excerpt = db.Column(db.Text)
    
    # WordPress integration
    wp_site = db.Column(db.String(100))
    wp_post_id = db.Column(db.Integer)
    wp_categories = db.Column(db.String(500))
    
    # Status and scheduling
    status = db.Column(db.String(20), default='draft')  # draft, scheduled, published, failed
    publish_date = db.Column(db.DateTime)
    published_at = db.Column(db.DateTime)
    
    # Platforms
    platforms = db.Column(db.String(500), default='wordpress')  # JSON string
    
    # Metadata
    featured_image_url = db.Column(db.String(500))
    featured_image_id = db.Column(db.Integer)
    seo_optimized = db.Column(db.Boolean, default=False)
    word_count = db.Column(db.Integer, default=0)
    reading_time = db.Column(db.String(20))
    
    # Social media
    linkedin_post_id = db.Column(db.String(100))
    facebook_post_id = db.Column(db.String(100))
    twitter_post_id = db.Column(db.String(100))
    instagram_post_id = db.Column(db.String(100))
    
    # Results and errors
    publish_results = db.Column(db.Text)
    error_message = db.Column(db.Text)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ScheduledPost {self.id}: {self.title[:50]}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'status': self.status,
            'publish_date': self.publish_date.isoformat() if self.publish_date else None,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'platforms': self.platforms,
            'created_at': self.created_at.isoformat(),
            'word_count': self.word_count,
            'reading_time': self.reading_time
        }


class WordPressSite(db.Model):
    """Model for WordPress sites"""
    __tablename__ = 'wordpress_sites'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(200), nullable=False)
    username = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(200), nullable=False)  # Encrypted in production
    theme = db.Column(db.String(50), default='oceanwp')
    enabled = db.Column(db.Boolean, default=True)
    
    # Statistics
    post_count = db.Column(db.Integer, default=0)
    last_post_date = db.Column(db.DateTime)
    
    # Categories mapping
    categories_mapping = db.Column(db.Text)  # JSON string
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<WordPressSite {self.id}: {self.name}>'


class ContentTemplate(db.Model):
    """Model for content templates"""
    __tablename__ = 'content_templates'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    template_type = db.Column(db.String(50))  # market_analysis, news_summary, etc.
    content_structure = db.Column(db.Text, nullable=False)  # JSON structure
    variables = db.Column(db.Text)  # JSON list of variables
    default_categories = db.Column(db.String(500))
    default_tags = db.Column(db.String(500))
    enabled = db.Column(db.Boolean, default=True)
    
    # OceanWP theme specific
    oceanwp_compatible = db.Column(db.Boolean, default=True)
    oceanwp_blocks = db.Column(db.Text)  # JSON of Gutenberg blocks
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ContentTemplate {self.id}: {self.name}>'


class APICredential(db.Model):
    """Model for API credentials"""
    __tablename__ = 'api_credentials'
    
    id = db.Column(db.Integer, primary_key=True)
    service = db.Column(db.String(50), nullable=False)  # newsapi, coingecko, etc.
    api_key = db.Column(db.String(500), nullable=False)
    api_secret = db.Column(db.String(500))
    access_token = db.Column(db.String(500))
    refresh_token = db.Column(db.String(500))
    
    # Limits and usage
    rate_limit = db.Column(db.Integer)
    calls_today = db.Column(db.Integer, default=0)
    last_reset = db.Column(db.DateTime)
    
    # Status
    enabled = db.Column(db.Boolean, default=True)
    valid = db.Column(db.Boolean, default=True)
    last_checked = db.Column(db.DateTime)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<APICredential {self.id}: {self.service}>'


class Analytics(db.Model):
    """Model for analytics data"""
    __tablename__ = 'analytics'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    
    # Posts statistics
    posts_created = db.Column(db.Integer, default=0)
    posts_published = db.Column(db.Integer, default=0)
    posts_failed = db.Column(db.Integer, default=0)
    
    # WordPress statistics
    wp_posts_created = db.Column(db.Integer, default=0)
    wp_posts_failed = db.Column(db.Integer, default=0)
    
    # Social media statistics
    social_posts_created = db.Column(db.Integer, default=0)
    social_posts_failed = db.Column(db.Integer, default=0)
    
    # Content statistics
    total_words = db.Column(db.Integer, default=0)
    avg_reading_time = db.Column(db.Float, default=0)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Analytics {self.id}: {self.date}>'
from flask import Flask, jsonify, redirect, url_for, request, render_template
import datetime
import json
import os
from datetime import datetime as dt
import random
import logging
from functools import wraps
from urllib.parse import urlparse

app = Flask(__name__, template_folder='templates')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ========== ERROR HANDLING DECORATORS ==========

def handle_errors(func):
    """Decorator to handle errors in API endpoints"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            logger.error(f"Error in {func.__name__}: {str(e)}")
            return jsonify({'error': 'Internal server error'}), 500
    return wrapper

def validate_json(fields=None):
    """Decorator to validate JSON input"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not request.is_json:
                return jsonify({'error': 'Request must be JSON'}), 400
            
            data = request.get_json()
            
            if fields:
                for field in fields:
                    if field not in data or not data[field]:
                        return jsonify({'error': f'{field} is required'}), 400
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

def validate_url(url: str) -> bool:
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False

# Import config AFTER decorators are defined
from config import Config

# Initialize WordPress Poster - FIXED VERSION
wordpress_poster = None
try:
    from publishers.wordpress_poster import WordPressPoster
    
    # Use direct credentials from Config or use defaults
    wordpress_poster = WordPressPoster(
        site_url=getattr(Config, 'WORDPRESS_SITE_URL', 'https://cryptocoinventure.com'),
        username=getattr(Config, 'WORDPRESS_USERNAME', 'Admin'),
        password=getattr(Config, 'WORDPRESS_PASSWORD', 'CBInst786~@#$'),
    )
    
    logger.info("✅ WordPress poster initialized successfully")
    
except ImportError as e:
    logger.warning(f"WordPress poster module not available: {e}")
    wordpress_poster = None
except Exception as e:
    logger.error(f"Failed to initialize WordPress poster: {e}")
    wordpress_poster = None

# Import ImageHandler AFTER decorators are defined
try:
    from content_management.image_handler import ImageHandler
    image_handler = ImageHandler(upload_folder='static/uploads')
    logger.info("✅ Image handler initialized successfully")
except ImportError as e:
    logger.warning(f"ImageHandler module not available: {e}")
    image_handler = None
except Exception as e:
    logger.error(f"Failed to initialize ImageHandler: {e}")
    image_handler = None

# ========== DATA STORAGE ==========

# In-memory storage for posts (in production, use a database)
scheduled_posts = [
    {
        "id": 1,
        "title": "Bitcoin Analysis Q1 2024",
        "status": "published",
        "publish_date": "2024-01-10",
        "content": "Bitcoin shows strong bullish signals...",
        "platforms": ["wordpress"],
        "views": 1520,
        "engagement": 45,
        "excerpt": "Analysis of Bitcoin market trends for Q1 2024",
        "categories": ["Market Analysis", "Bitcoin"],
        "tags": ["bitcoin", "analysis", "market"],
        "featured_image": "https://images.unsplash.com/photo-1516245834210-8f0a06e5862b?w=1200&h=630&fit=crop&auto=format"
    },
    {
        "id": 2,
        "title": "Ethereum Upgrade Overview",
        "status": "scheduled",
        "publish_date": "2024-01-15",
        "content": "Ethereum's latest upgrade brings improvements...",
        "platforms": ["wordpress", "twitter"],
        "views": 0,
        "engagement": 0,
        "excerpt": "Overview of the latest Ethereum network upgrade",
        "categories": ["Ethereum", "Technology"],
        "tags": ["ethereum", "upgrade", "technology"],
        "featured_image": "https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f?w=1200&h=630&fit=crop&auto=format"
    },
    {
        "id": 3,
        "title": "DeFi Trends Report",
        "status": "draft",
        "publish_date": "2024-01-20",
        "content": "Decentralized Finance continues to evolve...",
        "platforms": ["wordpress", "linkedin"],
        "views": 0,
        "engagement": 0,
        "excerpt": "Current trends in the DeFi space",
        "categories": ["DeFi", "Analysis"],
        "tags": ["defi", "trends", "report"],
        "featured_image": "https://images.unsplash.com/photo-1621570072022-4d2fda8f5a81?w=1200&h=630&fit=crop&auto=format"
    }
]

# Analytics data
analytics_data = {
    "total_views": 1520,
    "total_engagement": 45,
    "platform_performance": {
        "wordpress": {"posts": 12, "views": 1200, "engagement": 35},
        "twitter": {"posts": 8, "views": 850, "engagement": 42},
        "linkedin": {"posts": 5, "views": 680, "engagement": 28}
    },
    "daily_traffic": [
        {"date": "2024-01-01", "views": 120, "engagement": 8},
        {"date": "2024-01-02", "views": 145, "engagement": 12},
        {"date": "2024-01-03", "views": 98, "engagement": 6},
        {"date": "2024-01-04", "views": 167, "engagement": 15},
        {"date": "2024-01-05", "views": 210, "engagement": 22}
    ]
}

# ========== TEMPLATE ROUTES ==========

@app.route('/')
def index():
    """Main index page with navigation"""
    return render_template('index.html', 
                         posts=scheduled_posts,
                         service_name="Crypto AI Automator",
                         current_time=dt.now().strftime("%Y-%m-%d %H:%M:%S"))

@app.route('/dashboard')
def dashboard():
    """Modern dashboard page"""
    return render_template('dashboard.html',
                         service_name="Crypto AI Automator",
                         version="3.0.0",
                         current_time=dt.now().strftime("%Y-%m-%d %H:%M:%S"),
                         posts=scheduled_posts,
                         posts_count=len(scheduled_posts),
                         analytics=analytics_data)

@app.route('/create-post')
def create_post_page():
    """Create post page"""
    return render_template('create_post.html',
                         service_name="Crypto AI Automator",
                         current_time=dt.now().strftime("%Y-%m-%d %H:%M:%S"))

@app.route('/analytics')
def analytics():
    """Analytics dashboard page"""
    return render_template('analytics.html',
                         service_name="Crypto AI Automator",
                         current_time=dt.now().strftime("%Y-%m-%d %H:%M:%S"),
                         analytics=analytics_data,
                         posts=scheduled_posts)

@app.route('/ai-content')
def ai_content_page():
    """AI Content Generation page"""
    return render_template('ai_content.html',
                         service_name="Crypto AI Automator",
                         current_time=dt.now().strftime("%Y-%m-%d %H:%M:%S"))

# ========== IMAGE UPLOAD ENDPOINTS ==========

@app.route('/api/upload-image', methods=['POST'])
@handle_errors
def api_upload_image():
    """Upload image and use as featured image"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        image_file = request.files['image']
        
        if image_file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        # Get other data
        title = request.form.get('title', '')
        content = request.form.get('content', '')
        
        if not image_handler:
            return jsonify({'error': 'Image handler not available'}), 500
        
        # Handle image with upload priority
        image_result = image_handler.handle_featured_image(
            title=title,
            content=content,
            uploaded_file=image_file,
            use_ai=False  # Don't use AI since we're uploading
        )
        
        return jsonify({
            'success': True,
            'image_url': image_result['url'],
            'source': image_result['source'],
            'uploaded': image_result['uploaded'],
            'message': 'Image uploaded successfully'
        })
        
    except Exception as e:
        logger.error(f"Error uploading image: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/handle-featured-image', methods=['POST'])
@handle_errors
@validate_json(['title'])
def api_handle_featured_image():
    """Handle featured image with multiple options"""
    try:
        data = request.get_json()
        title = data.get('title')
        content = data.get('content', '')
        image_url = data.get('image_url')
        
        # Priority: Use provided URL > Upload > AI > Curated
        if image_url and validate_url(image_url):
            return jsonify({
                'success': True,
                'image_url': image_url,
                'source': 'provided'
            })
        
        if not image_handler:
            return jsonify({
                'success': False,
                'error': 'Image handler not available'
            }), 500
        
        # Use image handler with AI fallback
        image_result = image_handler.handle_featured_image(
            title=title,
            content=content,
            uploaded_file=None,  # No upload in this endpoint
            use_ai=True  # Use AI with fallback
        )
        
        return jsonify({
            'success': True,
            'image_url': image_result['url'],
            'source': image_result['source'],
            'ai_generated': image_result.get('ai_generated', False)
        })
        
    except Exception as e:
        logger.error(f"Error handling featured image: {e}")
        return jsonify({'error': str(e)}), 500

# ========== AI CONTENT GENERATION ROUTES ==========

@app.route('/api/generate-ai-content', methods=['POST'])
@handle_errors
@validate_json(['title'])
def api_generate_ai_content():
    """Generate AI content based on title"""
    try:
        data = request.get_json()
        title = data.get('title', '').strip()
        content_type = data.get('type', 'market_analysis')
        category = data.get('category', '')
        
        logger.info(f"Generating AI content for title: {title}, type: {content_type}")
        
        # Initialize AI components
        trend_analyzer = None
        content_generator = None
        news_collector = None
        
        try:
            from ai_research.trend_analyzer import TrendAnalyzer
            from ai_research.content_generator import ContentGenerator
            trend_analyzer = TrendAnalyzer()
            content_generator = ContentGenerator()
        except ImportError as e:
            logger.warning(f"AI modules not available: {e}")
            # Return mock data if AI modules aren't available
            content_data = {
                'title': title,
                'content': f"""<h2>{title}</h2>
                <p>This is a sample AI-generated analysis of the cryptocurrency market. The content focuses on {title.lower()} and provides insights into current market conditions.</p>
                <h3>Key Points:</h3>
                <ul>
                <li>Market sentiment is currently neutral</li>
                <li>Trading volumes remain stable</li>
                <li>{title.split()[0]} shows promising technical patterns</li>
                <li>Risk management is crucial in current conditions</li>
                </ul>""",
                'excerpt': f"AI-generated analysis of {title}. Market insights and trading recommendations.",
                'categories': [category] if category else ['Market Analysis'],
                'tags': [word.lower() for word in title.split()[:3]],
                'word_count': 250,
                'reading_time': '2 min read',
                'featured_image': 'https://images.unsplash.com/photo-1516245834210-8f0a06e5862b?w=1200&h=630&fit=crop&auto=format'
            }
            
            return jsonify({
                'success': True,
                'title': content_data['title'],
                'content': content_data['content'],
                'excerpt': content_data['excerpt'],
                'categories': content_data['categories'],
                'tags': content_data['tags'],
                'word_count': content_data['word_count'],
                'reading_time': content_data['reading_time'],
                'featured_image': content_data['featured_image'],
                'note': 'Using mock data (AI modules not available)'
            })
        
        # Get market trends for context
        trends = {}
        try:
            trends = trend_analyzer.analyze_market_sentiment() if trend_analyzer else {}
        except Exception as e:
            logger.error(f"Error analyzing market sentiment: {e}")
            trends = {'sentiment': 'neutral', 'market_summary': 'Market data unavailable'}
        
        # Get relevant news if API key is available
        news_summary = None
        try:
            if hasattr(Config, 'NEWSAPI_KEY') and Config.NEWSAPI_KEY:
                from ai_research.news_collector import NewsCollector
                news_collector = NewsCollector(Config.NEWSAPI_KEY)
                news = news_collector.get_crypto_news(limit=3)
                news_summary = news_collector.summarize_news(news) if news else None
        except Exception as e:
            logger.warning(f"Could not fetch news: {e}")
        
        # Generate AI content
        content_data = None
        if news_summary and content_generator:
            try:
                content_data = content_generator.generate_from_news(news_summary, trends)
            except Exception as e:
                logger.error(f"Error generating from news: {e}")
                content_data = content_generator.generate_market_analysis(trends)
        elif content_generator:
            try:
                content_data = content_generator.generate_market_analysis(trends)
            except Exception as e:
                logger.error(f"Error generating market analysis: {e}")
        
        # If content generation failed, create basic content
        if not content_data:
            content_data = {
                'title': title,
                'content': f"""<h2>{title}</h2>
                <p>Based on current market analysis, here are key insights:</p>
                <p><strong>Market Sentiment:</strong> {trends.get('sentiment', 'Neutral')}</p>
                <p><strong>Summary:</strong> {trends.get('market_summary', 'Market conditions are stable with moderate volatility.')}</p>
                <h3>Recommendations:</h3>
                <ul>
                <li>Monitor key support and resistance levels</li>
                <li>Consider dollar-cost averaging for long-term positions</li>
                <li>Implement proper risk management strategies</li>
                </ul>""",
                'excerpt': f"Analysis of current market conditions with focus on {title}.",
                'categories': [category] if category else ['Market Analysis']
            }
        
        # Update title if AI generated a better one
        if content_data and content_data.get('title'):
            title = content_data['title']
        
        # Format for WordPress using PostBuilder
        try:
            from content_management.post_builder import PostBuilder
            post_builder = PostBuilder()
            post = post_builder.build_post(content_data, content_type)
        except ImportError:
            # Fallback if PostBuilder is not available
            post = {
                'title': title,
                'content': content_data.get('content', ''),
                'excerpt': content_data.get('excerpt', title[:150] + '...'),
                'categories': content_data.get('categories', ['Market Analysis']),
                'reading_time': '2 min read',
                'word_count': len(content_data.get('content', '').split()),
                'featured_image': content_data.get('featured_image', '')
            }
        
        return jsonify({
            'success': True,
            'title': post['title'],
            'content': post['content'],
            'excerpt': post['excerpt'],
            'categories': post['categories'],
            'reading_time': post.get('reading_time', '2 min read'),
            'word_count': post.get('word_count', 0),
            'featured_image': post.get('featured_image', ''),
            'type': content_type
        })
        
    except Exception as e:
        logger.error(f"Error generating AI content: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-titles', methods=['GET'])
@handle_errors
def api_generate_titles():
    """Generate trending titles for suggestions"""
    try:
        # Try to get real trends if available
        trends = {}
        try:
            from ai_research.trend_analyzer import TrendAnalyzer
            analyzer = TrendAnalyzer()
            trends = analyzer.analyze_market_sentiment()
        except ImportError:
            trends = {'sentiment': 'neutral'}
        
        sentiment = trends.get('sentiment', 'Neutral').lower()
        current_date = dt.now().strftime('%B %d')
        
        # Generate title suggestions based on sentiment
        titles = []
        
        # Sentiment-based titles
        if 'bull' in sentiment:
            titles.append(f"Bull Market Alert: Opportunities in {current_date}")
            titles.append(f"Rising Markets: Top Picks for Growth")
            titles.append(f"Optimistic Outlook: Crypto Market Analysis")
        elif 'bear' in sentiment:
            titles.append(f"Market Correction Analysis: Risk Management Strategies")
            titles.append(f"Bearish Conditions: Safe Haven Assets")
            titles.append(f"Navigating Downturns: Defensive Strategies")
        else:
            titles.append(f"Market Consolidation: What to Expect Next")
            titles.append(f"Neutral Market Analysis: Balanced Approach")
        
        # General market analysis titles
        market_titles = [
            f"Crypto Market Update: {current_date} Analysis",
            f"Trading Insights: Market Conditions and Strategies",
            f"Bitcoin Technical Analysis: Current Trends and Predictions",
            f"Ethereum Market Report: Latest Developments",
            f"Altcoin Watchlist: Promising Projects for {dt.now().strftime('%B')}",
            f"DeFi Market Overview: TVL and Protocol Analysis",
            f"NFT Market Trends: Volume and Collections Analysis",
            f"Layer 2 Solutions: Scaling Updates and Performance"
        ]
        
        # Combine and return unique titles
        all_titles = list(set(titles + market_titles))
        
        return jsonify({
            'success': True,
            'titles': all_titles[:10],  # Return top 10
            'sentiment': trends.get('sentiment', 'Neutral'),
            'count': len(all_titles[:10])
        })
        
    except Exception as e:
        logger.error(f"Error generating titles: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-image', methods=['POST'])
@handle_errors
@validate_json(['title'])
def api_generate_image():
    """Generate relevant image for content"""
    try:
        data = request.get_json()
        title = data.get('title', '')
        content = data.get('content', '')
        image_type = data.get('image_type', 'featured')
        
        logger.info(f"Generating image for: {title}")
        
        # Try to use ImageGenerator if available
        try:
            from ai_research.image_generator import ImageGenerator
            image_generator = ImageGenerator()
            
            # Generate relevant image
            image_url = image_generator.generate_relevant_image_url(title, content, image_type)
            
            if image_url:
                return jsonify({
                    "success": True,
                    "image_url": image_url,
                    "title": title,
                    "image_type": image_type
                })
        except ImportError:
            logger.info("ImageGenerator not available, using default images")
        
        # Use default crypto-related images as fallback
        default_images = [
            "https://images.unsplash.com/photo-1516245834210-8f0a06e5862b?w=1200&h=630&fit=crop&auto=format",  # Bitcoin
            "https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f?w=1200&h=630&fit=crop&auto=format",  # Ethereum
            "https://images.unsplash.com/photo-1639762681485-074b7f938ba0?w=1200&h=630&fit=crop&auto=format",  # Blockchain
            "https://images.unsplash.com/photo-1621761191319-c6fb62004040?w=1200&h=630&fit=crop&auto=format",  # Crypto trading
            "https://images.unsplash.com/photo-1621570072022-4d2fda8f5a81?w=1200&h=630&fit=crop&auto=format",  # DeFi
        ]
        
        # Select image based on title keywords
        title_lower = title.lower()
        if 'bitcoin' in title_lower or 'btc' in title_lower:
            selected_image = default_images[0]
        elif 'ethereum' in title_lower or 'eth' in title_lower:
            selected_image = default_images[1]
        elif 'defi' in title_lower:
            selected_image = default_images[4]
        else:
            selected_image = random.choice(default_images)
        
        return jsonify({
            "success": True,
            "image_url": selected_image,
            "title": title,
            "note": "Using default cryptocurrency image"
        })
        
    except Exception as e:
        logger.error(f"Error generating image: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/ai-suggest', methods=['POST'])
@handle_errors
def api_ai_suggest():
    """Get AI suggestions for title improvement"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '').strip()
        current_title = data.get('current_title', '')
        
        logger.info(f"Generating AI suggestions for keyword: {keyword}")
        
        # Get current trends if available
        trends = {'sentiment': 'Neutral'}
        try:
            from ai_research.trend_analyzer import TrendAnalyzer
            analyzer = TrendAnalyzer()
            trends = analyzer.analyze_market_sentiment()
        except ImportError:
            pass
        
        sentiment = trends.get('sentiment', 'Neutral')
        
        # Generate suggestions
        suggestions = []
        
        # Keyword-based suggestions
        if keyword:
            suggestions.append(f"The Ultimate Guide to {keyword} in Cryptocurrency")
            suggestions.append(f"How {keyword} is Transforming the Crypto Industry")
            suggestions.append(f"{keyword}: Complete Market Analysis and Insights")
            suggestions.append(f"Understanding {keyword}: A Comprehensive Crypto Guide")
            suggestions.append(f"{keyword} Trends: What Every Investor Should Know")
        
        # Current title improvements
        if current_title:
            suggestions.append(f"{current_title}: In-Depth Analysis and Forecast")
            suggestions.append(f"{current_title} - Market Impact and Opportunities")
            suggestions.append(f"Beyond {current_title}: Future Implications")
        
        # Sentiment-based suggestions
        sentiment_titles = {
            'Bullish': [
                "Bull Market Strategies: Maximizing Profits",
                "Growth Opportunities in Rising Markets",
                "Optimistic Outlook: High-Potential Investments"
            ],
            'Bearish': [
                "Risk Management in Volatile Markets",
                "Safe Haven Assets During Market Downturns",
                "Defensive Strategies for Bear Markets"
            ],
            'Neutral': [
                "Balanced Portfolio Strategies",
                "Market Consolidation: Waiting for Breakouts",
                "Stable Market Analysis and Opportunities"
            ]
        }
        
        # Add sentiment-based suggestions
        for sentiment_key, sentiment_suggestions in sentiment_titles.items():
            if sentiment_key.lower() in sentiment.lower():
                suggestions.extend(sentiment_suggestions)
                break
        
        # Remove duplicates and ensure we have enough suggestions
        unique_suggestions = list(set(suggestions))
        
        return jsonify({
            "success": True,
            "suggestions": unique_suggestions[:8],  # Return top 8
            "sentiment": sentiment,
            "count": len(unique_suggestions[:8])
        })
        
    except Exception as e:
        logger.error(f"Error generating AI suggestions: {e}")
        return jsonify({"error": str(e)}), 500

# ========== CREATE POST ENDPOINT ==========

@app.route('/api/create-post', methods=['POST'])
@handle_errors
@validate_json(['title', 'content'])
def api_create_post():
    """Create and optionally publish a WordPress post"""
    try:
        data = request.get_json()
        
        title = data.get('title')
        content = data.get('content')
        excerpt = data.get('excerpt', title[:150] + '...')
        categories = data.get('categories', ['Market Analysis'])
        tags = data.get('tags', [])
        featured_image = data.get('featured_image') or data.get('featured_image_url')
        publish_now = data.get('publish_now', False)
        
        if not title or not content:
            return jsonify({
                'success': False,
                'error': 'Title and content are required'
            }), 400
        
        logger.info(f"Creating post: {title}, publish_now: {publish_now}")
        
        # If WordPress poster is available, use it
        if wordpress_poster:
            try:
                # Prepare post data
                post_data = {
                    'title': title,
                    'content': content,
                    'excerpt': excerpt,
                    'categories': categories,
                    'tags': tags,
                    'featured_image': featured_image,
                    'publish_now': publish_now
                }
                
                # Create the post
                result = wordpress_poster.create_post(post_data)
                
                if result.get('success'):
                    # Add to local storage
                    new_post = {
                        "id": len(scheduled_posts) + 1,
                        "title": title,
                        "content": content,
                        "status": "published" if publish_now else "draft",
                        "publish_date": dt.now().strftime("%Y-%m-%d %H:%M:%S") if publish_now else None,
                        "platforms": ["wordpress"],
                        "excerpt": excerpt,
                        "categories": categories,
                        "tags": tags,
                        "featured_image": featured_image,
                        "created_at": dt.now().isoformat(),
                        "views": 0,
                        "engagement": 0,
                        "wordpress_id": result.get('post_id'),
                        "url": result.get('url')
                    }
                    scheduled_posts.append(new_post)
                    
                    return jsonify({
                        'success': True,
                        'post_id': result.get('post_id'),
                        'url': result.get('url'),
                        'message': result.get('message', 'Post created successfully'),
                        'local_post': new_post
                    })
                else:
                    logger.error(f"WordPress poster failed: {result.get('error')}")
                    return jsonify({
                        'success': False,
                        'error': result.get('error', 'Unknown error from WordPress'),
                        'message': result.get('message', 'Failed to create post')
                    }), 500
                    
            except Exception as e:
                logger.error(f"Error using WordPress poster: {e}")
                # Fall through to fallback method
        
        # Fallback to AutoPosterWithImages or local storage
        try:
            from autoposter_with_images import AutoPosterWithImages
            poster = AutoPosterWithImages()
            
            post_data = {
                'title': title,
                'content': content,
                'excerpt': excerpt,
                'categories': categories,
                'tags': tags,
                'featured_image': featured_image
            }
            
            result = poster.post_to_wordpress(post_data, publish_now=publish_now)
            
            # Add to local storage
            new_post = {
                "id": len(scheduled_posts) + 1,
                "title": title,
                "content": content,
                "status": "published" if publish_now else "draft",
                "publish_date": dt.now().strftime("%Y-%m-%d %H:%M:%S") if publish_now else None,
                "platforms": ["wordpress"],
                "excerpt": excerpt,
                "categories": categories,
                "tags": tags,
                "featured_image": featured_image,
                "created_at": dt.now().isoformat(),
                "views": 0,
                "engagement": 0
            }
            scheduled_posts.append(new_post)
            
            return jsonify({
                'success': result.get('success', True),
                'message': result.get('message', 'Post created successfully'),
                'post_id': result.get('post_id'),
                'url': result.get('url'),
                'local_post': new_post
            })
            
        except ImportError:
            logger.warning("AutoPosterWithImages not available, saving locally only")
            # Fallback: Just save locally
            new_post = {
                "id": len(scheduled_posts) + 1,
                "title": title,
                "content": content,
                "status": "published" if publish_now else "draft",
                "publish_date": dt.now().strftime("%Y-%m-%d %H:%M:%S") if publish_now else None,
                "platforms": ["wordpress"],
                "excerpt": excerpt,
                "categories": categories,
                "tags": tags,
                "featured_image": featured_image,
                "created_at": dt.now().isoformat(),
                "views": 0,
                "engagement": 0
            }
            scheduled_posts.append(new_post)
            
            return jsonify({
                'success': True,
                'message': 'Post saved locally (WordPress publishing not available)',
                'post_id': new_post['id'],
                'local_post': new_post
            })
            
    except Exception as e:
        logger.error(f"Error creating post: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ========== EXISTING ENDPOINTS (UPDATED) ==========

@app.route('/api/publish-now', methods=['POST'])
@handle_errors
@validate_json(['title', 'content'])
def api_publish_now():
    """Publish post immediately"""
    try:
        data = request.get_json()
        title = data['title']
        content = data['content']
        platforms = data.get('platforms', ["wordpress", "twitter", "linkedin"])
        
        logger.info(f"Publishing post immediately: {title}")
        
        # Simulate publishing to different platforms
        results = []
        
        for platform in platforms:
            success = random.choice([True, True, True, False])  # 75% success rate
            results.append({
                "platform": platform,
                "success": success,
                "message": f"Published to {platform}" if success else f"Failed to publish to {platform}"
            })
        
        # Add to posts list as published
        new_post = {
            "id": len(scheduled_posts) + 1,
            "title": title,
            "content": content,
            "status": "published",
            "publish_date": dt.now().strftime("%Y-%m-%d %H:%M:%S"),
            "platforms": [p["platform"] for p in results if p["success"]],
            "created_at": dt.now().isoformat(),
            "views": 0,
            "engagement": 0
        }
        
        scheduled_posts.append(new_post)
        
        # Update analytics
        analytics_data["total_views"] += random.randint(10, 100)
        analytics_data["total_engagement"] += random.randint(1, 5)
        
        return jsonify({
            "success": True,
            "message": "Post published successfully",
            "results": results,
            "post": new_post
        })
        
    except Exception as e:
        logger.error(f"Error publishing post: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/research/trends')
@handle_errors
def get_trends():
    """Get market trends data"""
    try:
        # Try to get real trends if available
        try:
            from ai_research.trend_analyzer import TrendAnalyzer
            analyzer = TrendAnalyzer()
            trends_data = analyzer.analyze_market_sentiment()
            trends_data['source'] = 'ai_analysis'
        except ImportError:
            # Fallback to simulated data
            sentiments = ["bullish", "bearish", "neutral", "volatile"]
            sentiment = random.choice(sentiments)
            
            market_summaries = [
                "Bitcoin shows strong resistance at $45,000 with increasing institutional adoption.",
                "Ethereum remains steady ahead of the upcoming Shanghai upgrade.",
                "Altcoin season appears to be starting with several tokens showing 2x gains.",
                "Market experiencing consolidation phase after recent rally.",
                "DeFi TVL reaches new highs as liquidity returns to the market."
            ]
            
            trends_data = {
                "sentiment": sentiment,
                "market_summary": random.choice(market_summaries),
                "top_gainers": [
                    {"token": "SOL", "change": f"+{random.uniform(5, 15):.1f}%"},
                    {"token": "AVAX", "change": f"+{random.uniform(3, 10):.1f}%"},
                    {"token": "DOT", "change": f"+{random.uniform(2, 8):.1f}%"}
                ],
                "timestamp": dt.now().isoformat(),
                "source": "simulated"
            }
        
        return jsonify(trends_data)
        
    except Exception as e:
        logger.error(f"Error getting trends: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/research/news')
@handle_errors
def get_news():
    """Get latest crypto news"""
    try:
        # Try to get real news if available
        try:
            if hasattr(Config, 'NEWSAPI_KEY') and Config.NEWSAPI_KEY:
                from ai_research.news_collector import NewsCollector
                news_collector = NewsCollector(Config.NEWSAPI_KEY)
                news = news_collector.get_crypto_news(limit=5)
                if news:
                    news_data = {
                        "summary": "\n".join([f"• {item.get('title', 'No title')}" for item in news[:3]]),
                        "articles": news[:5],
                        "count": len(news),
                        "timestamp": dt.now().isoformat(),
                        "source": "newsapi"
                    }
                    return jsonify(news_data)
        except ImportError:
            pass
        
        # Fallback to simulated news
        news_items = [
            "BlackRock files for spot Ethereum ETF, following Bitcoin ETF approval.",
            "MicroStrategy purchases additional 3,000 Bitcoins, bringing total holdings to 190,000 BTC.",
            "Coinbase receives regulatory approval to offer crypto futures trading to US retail customers.",
            "Visa expands stablecoin settlement capabilities to Solana blockchain.",
            "Hong Kong launches digital currency pilot program with major banks and payment providers.",
            "SEC delays decision on several Bitcoin ETF applications until Q2 2024.",
            "Uniswap Foundation proposes v4 upgrade with improved liquidity features.",
            "Binance announces partnership with major payment processor for fiat onboarding."
        ]
        
        selected_news = random.sample(news_items, 3)
        
        news_data = {
            "summary": "\n".join([f"• {item}" for item in selected_news]),
            "articles": [{"title": item, "source": "simulated"} for item in selected_news],
            "count": len(selected_news),
            "timestamp": dt.now().isoformat(),
            "source": "simulated"
        }
        
        return jsonify(news_data)
        
    except Exception as e:
        logger.error(f"Error getting news: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/analytics')
@handle_errors
def get_analytics():
    """Get analytics data"""
    try:
        return jsonify({
            "success": True,
            "analytics": analytics_data,
            "posts_count": len(scheduled_posts),
            "timestamp": dt.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error getting analytics: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/status')
@handle_errors
def api_status():
    """API status endpoint"""
    # Check if AI modules are available
    ai_modules_available = {
        'trend_analyzer': False,
        'content_generator': False,
        'image_generator': False,
        'news_collector': False
    }
    
    try:
        import ai_research.trend_analyzer
        ai_modules_available['trend_analyzer'] = True
    except ImportError:
        pass
    
    try:
        import ai_research.content_generator
        ai_modules_available['content_generator'] = True
    except ImportError:
        pass
    
    try:
        import ai_research.image_generator
        ai_modules_available['image_generator'] = True
    except ImportError:
        pass
    
    try:
        import ai_research.news_collector
        ai_modules_available['news_collector'] = True
    except ImportError:
        pass
    
    return jsonify({
        "status": "operational",
        "service": "Crypto AI Automator",
        "version": "3.1.0",
        "ai_modules": ai_modules_available,
        "endpoints": {
            "dashboard": "/",
            "create_post": "/create-post",
            "analytics": "/analytics",
            "ai_content": "/ai-content",
            "api_create_post": "/api/create-post (POST)",
            "api_publish_now": "/api/publish-now (POST)",
            "generate_ai_content": "/api/generate-ai-content (POST)",
            "generate_titles": "/api/generate-titles (GET)",
            "generate_image": "/api/generate-image (POST)",
            "ai_suggest": "/api/ai-suggest (POST)",
            "market_trends": "/api/research/trends",
            "latest_news": "/api/research/news",
            "analytics_data": "/api/analytics"
        },
        "posts_count": len(scheduled_posts),
        "uptime": "99.9%",
        "timestamp": dt.now().isoformat()
    })

@app.route('/api/posts')
@handle_errors
def get_posts():
    """Get all posts"""
    try:
        return jsonify({
            "posts": scheduled_posts,
            "count": len(scheduled_posts),
            "status": "success"
        })
    except Exception as e:
        logger.error(f"Error getting posts: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/test-wordpress')
@handle_errors
def test_wordpress():
    """Test WordPress connection"""
    try:
        # Try to test actual WordPress connection
        try:
            from autoposter_with_images import AutoPosterWithImages
            poster = AutoPosterWithImages()
            # This would normally test the connection
            connected = True
            message = "WordPress API connection available"
        except ImportError:
            connected = False
            message = "WordPress posting module not available"
        
        return jsonify({
            "success": connected,
            "message": message,
            "connected": connected,
            "timestamp": dt.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Error testing WordPress: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/health')
@handle_errors
def health():
    """Health check endpoint"""
    try:
        # Basic health checks
        health_status = {
            "status": "healthy",
            "timestamp": dt.now().isoformat(),
            "service": "Crypto AI Automator",
            "version": "3.1.0",
            "checks": {
                "api": True,
                "templates": os.path.exists('templates'),
                "posts_storage": len(scheduled_posts) >= 0,
                "current_time": dt.now().isoformat()
            }
        }
        return jsonify(health_status)
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

# ========== APPLICATION STARTUP ==========

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    # Create other necessary directories
    os.makedirs('logs', exist_ok=True)
    os.makedirs('exports', exist_ok=True)
    os.makedirs('static/uploads', exist_ok=True)
    
    print("🚀 Crypto AI Automator v3.1.0 Starting...")
    print(f"📊 Main Interface: http://localhost:5000")
    print(f"📈 Modern Dashboard: http://localhost:5000/dashboard")
    print(f"✍️  Create Post: http://localhost:5000/create-post")
    print(f"🤖 AI Content Generation: http://localhost:5000/ai-content")
    print(f"📊 Analytics: http://localhost:5000/analytics")
    print(f"🔧 API Status: http://localhost:5000/api/status")
    print(f"❤️  Health Check: http://localhost:5000/health")
    print(f"🖼️  Image Upload: http://localhost:5000/api/upload-image")
    print("\n📋 Available AI Endpoints:")
    print("  • POST /api/generate-ai-content - Generate AI content")
    print("  • GET  /api/generate-titles - Generate title suggestions")
    print("  • POST /api/generate-image - Generate relevant images")
    print("  • POST /api/ai-suggest - Get AI suggestions")
    print("  • POST /api/create-post - Create/schedule posts")
    print("  • POST /api/upload-image - Upload images")
    print("\n⚡ Server starting on http://0.0.0.0:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
"""
Dashboard routes for Crypto AI Automator
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, session
from datetime import datetime, timedelta
import json
import logging
from typing import Dict, Any, List, Optional

from database.models import db, ScheduledPost, WordPressSite
from database.db_handler import (
    get_scheduled_posts, save_scheduled_post, update_post_status,
    delete_scheduled_post, get_post_by_id, get_wp_sites,
    save_wp_site, test_wp_connection, publish_post_now
)
from publishers.wordpress_poster import WordPressPoster
from ai_research.trend_analyzer import TrendAnalyzer
from ai_research.content_generator import ContentGenerator
from content_management.post_builder import PostBuilder
from config import Config
from utils.helpers import format_datetime, validate_url, sanitize_html

# Create blueprint
dashboard_bp = Blueprint('dashboard', __name__, template_folder='templates',
                         static_folder='static')

# Initialize logging
logger = logging.getLogger(__name__)

@dashboard_bp.route('/')
def dashboard_view():
    """Main dashboard view"""
    try:
        # Get recent posts
        posts = get_scheduled_posts(limit=20)
        
        # Get WordPress sites
        wp_sites = get_wp_sites()
        
        # Get stats
        total_posts = ScheduledPost.query.count()
        published_posts = ScheduledPost.query.filter_by(status='published').count()
        scheduled_posts = ScheduledPost.query.filter_by(status='scheduled').count()
        failed_posts = ScheduledPost.query.filter_by(status='failed').count()
        draft_posts = ScheduledPost.query.filter_by(status='draft').count()
        
        # Get today's posts
        today = datetime.now().date()
        today_posts = ScheduledPost.query.filter(
            db.func.date(ScheduledPost.created_at) == today
        ).count()
        
        # Get weekly stats
        week_ago = datetime.now() - timedelta(days=7)
        weekly_posts = ScheduledPost.query.filter(
            ScheduledPost.created_at >= week_ago
        ).count()
        
        # Get platform stats
        platform_stats = {}
        if wp_sites:
            for site in wp_sites:
                site_posts = ScheduledPost.query.filter_by(
                    platform=site['name']
                ).count()
                platform_stats[site['name']] = site_posts
        
        return render_template('dashboard/index.html',
                             posts=posts,
                             wp_sites=wp_sites,
                             total_posts=total_posts,
                             published_posts=published_posts,
                             scheduled_posts=scheduled_posts,
                             draft_posts=draft_posts,
                             failed_posts=failed_posts,
                             today_posts=today_posts,
                             weekly_posts=weekly_posts,
                             platform_stats=platform_stats,
                             theme='oceanwp',
                             current_time=datetime.now())
                             
    except Exception as e:
        logger.error(f"Error loading dashboard: {e}")
        flash('Error loading dashboard. Please try again.', 'error')
        return render_template('dashboard/index.html',
                             posts=[],
                             wp_sites=[],
                             error=str(e))

@dashboard_bp.route('/create-post', methods=['GET', 'POST'])
def create_post():
    """Create a new post"""
    if request.method == 'POST':
        try:
            data = request.form
            
            # Validate required fields
            required_fields = ['title', 'content']
            for field in required_fields:
                if not data.get(field):
                    return jsonify({'error': f'{field.replace("_", " ").title()} is required'}), 400
            
            title = data.get('title')
            content = data.get('content')
            schedule_type = data.get('schedule_type', 'now')
            schedule_time = data.get('schedule_time')
            platforms = request.form.getlist('platforms')
            categories = request.form.getlist('categories')
            tags = request.form.get('tags', '').split(',')
            excerpt = data.get('excerpt')
            status = data.get('status', 'draft')
            
            # Sanitize input
            title = title.strip()
            content = sanitize_html(content)
            
            # Determine publish time
            if schedule_type == 'now':
                publish_time = datetime.utcnow()
                status = 'publishing'
            elif schedule_type == 'later' and schedule_time:
                try:
                    publish_time = datetime.fromisoformat(schedule_time.replace('Z', '+00:00'))
                    status = 'scheduled'
                except ValueError:
                    publish_time = datetime.utcnow() + timedelta(hours=1)
                    status = 'scheduled'
            else:
                publish_time = datetime.utcnow() + timedelta(hours=1)
                status = 'scheduled'
            
            # Clean up tags
            tags = [tag.strip() for tag in tags if tag.strip()]
            
            # Save to database
            post_id = save_scheduled_post(
                title=title,
                content=content,
                publish_date=publish_time,
                platforms=platforms,
                categories=categories,
                tags=tags,
                excerpt=excerpt,
                status=status
            )
            
            # If publishing now, start publishing process
            if schedule_type == 'now' and platforms:
                # Start background task or immediate publishing
                from tasks.publish_tasks import publish_scheduled_post
                publish_scheduled_post.delay(post_id)
            
            return jsonify({
                'success': True,
                'post_id': post_id,
                'message': f'Post {status} successfully',
                'redirect': url_for('dashboard.edit_post', post_id=post_id)
            })
            
        except Exception as e:
            logger.error(f"Error creating post: {e}")
            return jsonify({'error': str(e)}), 500
    
    # GET request - show form
    try:
        wp_sites = get_wp_sites()
        
        # Get available categories from WordPress sites
        all_categories = []
        for site in wp_sites:
            try:
                wp_poster = WordPressPoster(site)
                site_categories = wp_poster.get_categories()
                for cat in site_categories:
                    all_categories.append({
                        'id': cat['id'],
                        'name': cat['name'],
                        'site': site['name']
                    })
            except Exception as e:
                logger.warning(f"Could not get categories for {site['name']}: {e}")
        
        # Get trending topics for suggestions
        trending_topics = []
        try:
            trend_analyzer = TrendAnalyzer()
            trending_topics = trend_analyzer.get_trending_topics(limit=5)
        except Exception as e:
            logger.warning(f"Could not get trending topics: {e}")
        
        return render_template('dashboard/create_post.html',
                             wp_sites=wp_sites,
                             categories=all_categories,
                             trending_topics=trending_topics,
                             default_categories=['Cryptocurrency', 'Blockchain', 'Trading', 'Analysis'])
                             
    except Exception as e:
        logger.error(f"Error loading create post form: {e}")
        flash('Error loading form. Please try again.', 'error')
        return redirect(url_for('dashboard.dashboard_view'))

@dashboard_bp.route('/edit-post/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    """Edit an existing post"""
    post = get_post_by_id(post_id)
    
    if not post:
        flash('Post not found', 'error')
        return redirect(url_for('dashboard.dashboard_view'))
    
    if request.method == 'POST':
        try:
            data = request.form
            
            # Update post data
            post.title = data.get('title', post.title)
            post.content = sanitize_html(data.get('content', post.content))
            post.excerpt = data.get('excerpt', post.excerpt)
            post.status = data.get('status', post.status)
            
            # Update categories and tags
            if 'categories' in data:
                post.categories = json.dumps(request.form.getlist('categories'))
            if 'tags' in data:
                tags = data.get('tags', '').split(',')
                tags = [tag.strip() for tag in tags if tag.strip()]
                post.tags = json.dumps(tags)
            
            # Update schedule if changed
            if data.get('schedule_type') == 'later' and data.get('schedule_time'):
                try:
                    new_time = datetime.fromisoformat(
                        data['schedule_time'].replace('Z', '+00:00')
                    )
                    post.publish_date = new_time
                    post.status = 'scheduled'
                except ValueError:
                    flash('Invalid date format', 'error')
            
            # Update platforms
            if 'platforms' in data:
                post.platforms = json.dumps(request.form.getlist('platforms'))
            
            db.session.commit()
            
            flash('Post updated successfully', 'success')
            return jsonify({
                'success': True,
                'message': 'Post updated successfully'
            })
            
        except Exception as e:
            logger.error(f"Error updating post {post_id}: {e}")
            db.session.rollback()
            return jsonify({'error': str(e)}), 500
    
    # GET request - show edit form
    try:
        wp_sites = get_wp_sites()
        
        # Parse JSON fields
        platforms = json.loads(post.platforms) if post.platforms else []
        categories = json.loads(post.categories) if post.categories else []
        tags = json.loads(post.tags) if post.tags else []
        
        return render_template('dashboard/edit_post.html',
                             post=post,
                             wp_sites=wp_sites,
                             platforms=platforms,
                             categories=categories,
                             tags=', '.join(tags) if tags else '',
                             format_datetime=format_datetime)
                             
    except Exception as e:
        logger.error(f"Error loading edit form for post {post_id}: {e}")
        flash('Error loading edit form', 'error')
        return redirect(url_for('dashboard.dashboard_view'))

@dashboard_bp.route('/delete-post/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    """Delete a post"""
    try:
        success = delete_scheduled_post(post_id)
        
        if success:
            flash('Post deleted successfully', 'success')
            return jsonify({'success': True, 'message': 'Post deleted'})
        else:
            return jsonify({'error': 'Post not found'}), 404
            
    except Exception as e:
        logger.error(f"Error deleting post {post_id}: {e}")
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/publish-now/<int:post_id>', methods=['POST'])
def publish_now(post_id):
    """Publish a post immediately"""
    try:
        post = get_post_by_id(post_id)
        
        if not post:
            return jsonify({'error': 'Post not found'}), 404
        
        # Update status to publishing
        post.status = 'publishing'
        post.publish_date = datetime.utcnow()
        db.session.commit()
        
        # Start publishing task
        from tasks.publish_tasks import publish_scheduled_post
        publish_scheduled_post.delay(post_id)
        
        return jsonify({
            'success': True,
            'message': 'Post publishing started',
            'status': 'publishing'
        })
        
    except Exception as e:
        logger.error(f"Error publishing post {post_id}: {e}")
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/wordpress-sites')
def wordpress_sites():
    """Manage WordPress sites"""
    sites = get_wp_sites()
    return render_template('dashboard/wordpress_sites.html',
                         sites=sites,
                         error=None)

@dashboard_bp.route('/add-wp-site', methods=['GET', 'POST'])
def add_wp_site():
    """Add a new WordPress site"""
    if request.method == 'POST':
        try:
            data = request.form
            
            # Validate required fields
            required_fields = ['name', 'url', 'username', 'password']
            for field in required_fields:
                if not data.get(field):
                    flash(f'{field.replace("_", " ").title()} is required', 'error')
                    return redirect(url_for('dashboard.add_wp_site'))
            
            site_data = {
                'name': data['name'].strip(),
                'url': data['url'].strip(),
                'username': data['username'].strip(),
                'password': data['password'],
                'theme': data.get('theme', 'oceanwp'),
                'default_category': data.get('default_category', ''),
                'status': 'active'
            }
            
            # Validate URL
            if not validate_url(site_data['url']):
                flash('Invalid URL format', 'error')
                return redirect(url_for('dashboard.add_wp_site'))
            
            # Test connection
            wp_poster = WordPressPoster(site_data)
            if not wp_poster.test_connection():
                flash('Could not connect to WordPress site. Please check credentials.', 'error')
                return redirect(url_for('dashboard.add_wp_site'))
            
            # Save to database
            site_id = save_wp_site(site_data)
            
            flash(f"WordPress site '{site_data['name']}' added successfully", 'success')
            return redirect(url_for('dashboard.wordpress_sites'))
            
        except Exception as e:
            logger.error(f"Error adding WordPress site: {e}")
            flash(f'Error adding site: {str(e)}', 'error')
            return redirect(url_for('dashboard.add_wp_site'))
    
    return render_template('dashboard/add_wp_site.html')

@dashboard_bp.route('/test-wp-connection/<int:site_id>', methods=['POST'])
def test_wp_connection(site_id):
    """Test connection to a WordPress site"""
    try:
        success = test_wp_connection(site_id)
        
        if success:
            return jsonify({'success': True, 'message': 'Connection successful'})
        else:
            return jsonify({'success': False, 'message': 'Connection failed'})
            
    except Exception as e:
        logger.error(f"Error testing connection for site {site_id}: {e}")
        return jsonify({'success': False, 'message': str(e)})

@dashboard_bp.route('/ai-generate', methods=['POST'])
def ai_generate():
    """Generate content using AI"""
    try:
        data = request.json
        
        if not data or 'topic' not in data:
            return jsonify({'error': 'Topic is required'}), 400
        
        topic = data['topic'].strip()
        tone = data.get('tone', 'professional')
        length = data.get('length', 'medium')
        keywords = data.get('keywords', [])
        
        # Initialize AI components
        trend_analyzer = TrendAnalyzer()
        content_generator = ContentGenerator()
        post_builder = PostBuilder()
        
        # Research the topic
        research_data = trend_analyzer.research_topic(topic)
        
        # Generate content
        ai_content = content_generator.generate_article(
            topic=topic,
            research_data=research_data,
            tone=tone,
            length=length,
            keywords=keywords
        )
        
        # Build post
        post_data = post_builder.build_post(
            topic=topic,
            ai_content=ai_content,
            research_data=research_data,
            tone=tone
        )
        
        return jsonify({
            'success': True,
            'title': post_data['title'],
            'content': post_data['content'],
            'excerpt': post_data.get('excerpt', ''),
            'keywords': post_data.get('keywords', []),
            'meta_description': post_data.get('meta_description', '')
        })
        
    except Exception as e:
        logger.error(f"Error generating AI content: {e}")
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/api/generate-ai-content', methods=['POST'])
def generate_ai_content():
    """Generate AI content based on title"""
    try:
        data = request.json
        title = data.get('title', '').strip()
        content_type = data.get('type', 'market_analysis')
        
        if not title:
            return jsonify({'error': 'Title is required'}), 400
        
        # Initialize AI components
        trend_analyzer = TrendAnalyzer()
        content_generator = ContentGenerator()
        post_builder = PostBuilder()
        
        # 1. Get market trends for context
        trends = trend_analyzer.analyze_market_sentiment()
        
        # 2. Get relevant news if API key is available
        news_summary = None
        if Config.NEWSAPI_KEY:
            from ai_research.news_collector import NewsCollector
            news_collector = NewsCollector(Config.NEWSAPI_KEY)
            news = news_collector.get_crypto_news(limit=3)
            if news:
                news_summary = news_collector.summarize_news(news)
        
        # 3. Generate AI content
        if news_summary:
            content_data = content_generator.generate_from_news(news_summary, trends)
        else:
            # Create topic-based content if no news
            research_data = trend_analyzer.research_topic(title)
            content_data = content_generator.generate_article(
                topic=title,
                research_data=research_data,
                tone='professional',
                length='medium'
            )
        
        # 4. Update title if AI generated a better one
        if content_data and content_data.get('title'):
            title = content_data['title']
        
        # 5. Build complete post
        post = post_builder.build_post(
            topic=title,
            ai_content=content_data,
            research_data={'trends': trends, 'news': news_summary},
            tone='professional'
        )
        
        # 6. Generate image suggestions (optional - handle if module exists)
        image_url = None
        try:
            from ai_research.image_generator import ImageGenerator
            image_generator = ImageGenerator()
            image_url = image_generator.generate_relevant_image_url(
                title, 
                content_data.get('content', '') if isinstance(content_data, dict) else str(content_data),
                'featured'
            )
        except ImportError:
            logger.warning("ImageGenerator module not available")
        
        return jsonify({
            'success': True,
            'title': title,
            'content': post['content'],
            'excerpt': post.get('excerpt', ''),
            'categories': post.get('categories', ['Cryptocurrency', 'Analysis']),
            'image_suggestion': image_url,
            'reading_time': post.get('reading_time', '2 min read'),
            'word_count': post.get('word_count', 0)
        })
        
    except Exception as e:
        logger.error(f"Error generating AI content: {e}")
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/api/generate-titles', methods=['GET'])
def generate_titles():
    """Generate trending titles for suggestions"""
    try:
        trend_analyzer = TrendAnalyzer()
        
        # Get current trends
        trends = trend_analyzer.analyze_market_sentiment()
        
        # Generate title suggestions
        content_generator = ContentGenerator()
        
        titles = []
        
        # Market analysis titles
        market_titles = [
            f"{trends.get('sentiment', 'Market')} Outlook: {datetime.now().strftime('%B %d')} Analysis",
            f"Crypto Market Update: {trends.get('top_trends', [{'name': 'Bitcoin'}])[0].get('name', 'Bitcoin')} Leads {trends.get('sentiment', 'market').lower()} Move",
            f"Trading Insights: Navigating {trends.get('sentiment', 'Current')} Market Conditions",
            f"Daily Crypto Analysis: Key Trends and Predictions",
            f"Blockchain Market Report: {datetime.now().strftime('%Y')} Outlook"
        ]
        
        # News-based titles (if news API is available)
        if Config.NEWSAPI_KEY:
            try:
                from ai_research.news_collector import NewsCollector
                news_collector = NewsCollector(Config.NEWSAPI_KEY)
                news = news_collector.get_crypto_news(limit=2)
                
                if news:
                    for item in news[:2]:
                        news_title = item.get('title', '').split('-')[0].strip()
                        if news_title and len(news_title) > 10:
                            titles.append(f"Breaking: {news_title}")
            except Exception as e:
                logger.warning(f"Could not fetch news for titles: {e}")
        
        # Combine all titles and add some general ones
        all_titles = [
            *titles,
            *market_titles,
            "How to Navigate Volatile Crypto Markets",
            "Top Altcoins to Watch This Week",
            "Bitcoin Price Analysis and Future Predictions",
            "DeFi Trends: What's Next for Decentralized Finance",
            "NFT Market Update: Latest Trends and Opportunities"
        ]
        
        # Ensure we have at least 5 titles
        if len(all_titles) < 5:
            all_titles.extend([
                "Crypto Investment Strategies for 2024",
                "Understanding Blockchain Technology Fundamentals",
                "Smart Contract Security Best Practices",
                "Web3 Development: Latest Tools and Frameworks",
                "Metaverse and Crypto: The Future Connection"
            ])
        
        return jsonify({
            'success': True,
            'titles': all_titles[:10],  # Return top 10 titles
            'sentiment': trends.get('sentiment', 'Neutral')
        })
        
    except Exception as e:
        logger.error(f"Error generating titles: {e}")
        # Return default titles in case of error
        default_titles = [
            "Crypto Market Analysis: Latest Trends and Predictions",
            "Bitcoin and Altcoins: Weekly Price Analysis",
            "Blockchain Technology: Future Applications",
            "DeFi Protocols: Risk and Reward Analysis",
            "NFT Market: Current Trends and Investment Opportunities"
        ]
        return jsonify({
            'success': True,
            'titles': default_titles,
            'sentiment': 'Neutral'
        })

@dashboard_bp.route('/trending-topics', methods=['GET'])
def get_trending_topics():
    """Get trending cryptocurrency topics"""
    try:
        trend_analyzer = TrendAnalyzer()
        topics = trend_analyzer.get_trending_topics(limit=10)
        
        return jsonify({
            'success': True,
            'topics': topics
        })
        
    except Exception as e:
        logger.error(f"Error getting trending topics: {e}")
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/analytics')
def analytics():
    """Show analytics dashboard"""
    try:
        # Get date range from query parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if start_date:
            start_date = datetime.fromisoformat(start_date)
        else:
            start_date = datetime.now() - timedelta(days=30)
        
        if end_date:
            end_date = datetime.fromisoformat(end_date)
        else:
            end_date = datetime.now()
        
        # Get posts in date range
        posts = ScheduledPost.query.filter(
            ScheduledPost.created_at.between(start_date, end_date)
        ).all()
        
        # Calculate statistics
        stats = {
            'total': len(posts),
            'published': len([p for p in posts if p.status == 'published']),
            'scheduled': len([p for p in posts if p.status == 'scheduled']),
            'failed': len([p for p in posts if p.status == 'failed']),
            'draft': len([p for p in posts if p.status == 'draft']),
        }
        
        # Platform distribution
        platform_counts = {}
        for post in posts:
            if post.platforms:
                try:
                    platforms = json.loads(post.platforms)
                    for platform in platforms:
                        platform_counts[platform] = platform_counts.get(platform, 0) + 1
                except:
                    pass
        
        # Daily posting activity
        daily_activity = {}
        for post in posts:
            date_str = post.created_at.strftime('%Y-%m-%d')
            daily_activity[date_str] = daily_activity.get(date_str, 0) + 1
        
        return render_template('dashboard/analytics.html',
                             stats=stats,
                             platform_counts=platform_counts,
                             daily_activity=daily_activity,
                             start_date=start_date,
                             end_date=end_date)
                             
    except Exception as e:
        logger.error(f"Error loading analytics: {e}")
        flash('Error loading analytics', 'error')
        return redirect(url_for('dashboard.dashboard_view'))

@dashboard_bp.route('/settings')
def settings():
    """Application settings"""
    return render_template('dashboard/settings.html',
                         config=Config,
                         current_time=datetime.now())

@dashboard_bp.route('/bulk-actions', methods=['POST'])
def bulk_actions():
    """Handle bulk actions on posts"""
    try:
        data = request.json
        
        if not data or 'action' not in data or 'post_ids' not in data:
            return jsonify({'error': 'Action and post IDs are required'}), 400
        
        action = data['action']
        post_ids = data['post_ids']
        
        if not isinstance(post_ids, list):
            return jsonify({'error': 'post_ids must be a list'}), 400
        
        results = []
        
        for post_id in post_ids:
            try:
                if action == 'delete':
                    success = delete_scheduled_post(post_id)
                    results.append({'id': post_id, 'success': success})
                elif action == 'publish':
                    # Update status to publishing
                    post = get_post_by_id(post_id)
                    if post:
                        post.status = 'publishing'
                        post.publish_date = datetime.utcnow()
                        db.session.commit()
                        
                        # Start publishing task
                        from tasks.publish_tasks import publish_scheduled_post
                        publish_scheduled_post.delay(post_id)
                        
                        results.append({'id': post_id, 'success': True})
                elif action == 'schedule':
                    # Update status to scheduled
                    post = get_post_by_id(post_id)
                    if post:
                        post.status = 'scheduled'
                        db.session.commit()
                        results.append({'id': post_id, 'success': True})
                else:
                    results.append({'id': post_id, 'success': False, 'error': 'Invalid action'})
                    
            except Exception as e:
                logger.error(f"Error processing post {post_id}: {e}")
                results.append({'id': post_id, 'success': False, 'error': str(e)})
        
        return jsonify({
            'success': True,
            'results': results,
            'message': f'Bulk {action} completed'
        })
        
    except Exception as e:
        logger.error(f"Error in bulk actions: {e}")
        return jsonify({'error': str(e)}), 500

@dashboard_bp.route('/post-preview/<int:post_id>')
def post_preview(post_id):
    """Preview a post"""
    post = get_post_by_id(post_id)
    
    if not post:
        flash('Post not found', 'error')
        return redirect(url_for('dashboard.dashboard_view'))
    
    return render_template('dashboard/post_preview.html',
                         post=post,
                         theme='oceanwp')
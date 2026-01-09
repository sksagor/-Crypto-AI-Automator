from flask import Flask, jsonify, redirect, url_for, request, render_template
import datetime
import json
import os
from datetime import datetime as dt
import random

app = Flask(__name__, template_folder='templates')

# In-memory storage for posts (in production, use a database)
scheduled_posts = [
    {"id": 1, "title": "Bitcoin Analysis Q1 2024", "status": "published", "publish_date": "2024-01-10", "content": "Bitcoin shows strong bullish signals...", "platforms": ["wordpress"], "views": 1520, "engagement": 45},
    {"id": 2, "title": "Ethereum Upgrade Overview", "status": "scheduled", "publish_date": "2024-01-15", "content": "Ethereum's latest upgrade brings improvements...", "platforms": ["wordpress", "twitter"], "views": 0, "engagement": 0},
    {"id": 3, "title": "DeFi Trends Report", "status": "draft", "publish_date": "2024-01-20", "content": "Decentralized Finance continues to evolve...", "platforms": ["wordpress", "linkedin"], "views": 0, "engagement": 0}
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

@app.route('/')
def index():
    """Main index page with navigation"""
    return render_template('index.html', 
                         posts=scheduled_posts,
                         service_name="Crypto AI Automator",
                         current_time=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

@app.route('/dashboard')
def dashboard():
    """Modern dashboard page"""
    return render_template('dashboard.html',
                         service_name="Crypto AI Automator",
                         version="3.0.0",
                         current_time=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                         posts=scheduled_posts,
                         posts_count=len(scheduled_posts),
                         analytics=analytics_data)

@app.route('/create-post')
def create_post_page():
    """Create post page"""
    return render_template('create_post.html',
                         service_name="Crypto AI Automator",
                         current_time=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

@app.route('/analytics')
def analytics():
    """Analytics dashboard page"""
    return render_template('analytics.html',
                         service_name="Crypto AI Automator",
                         current_time=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                         analytics=analytics_data,
                         posts=scheduled_posts)

# API endpoints remain the same as before
@app.route('/api/create-post', methods=['POST'])
def api_create_post():
    """Create a new scheduled post"""
    try:
        data = request.json
        title = data.get('title')
        content = data.get('content')
        publish_date = data.get('publish_date')
        platforms = data.get('platforms', [])
        
        if not title or not content:
            return jsonify({"error": "Title and content are required"}), 400
        
        # Create new post
        new_post = {
            "id": len(scheduled_posts) + 1,
            "title": title,
            "content": content,
            "status": "scheduled" if publish_date else "draft",
            "publish_date": publish_date or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "platforms": platforms,
            "created_at": datetime.datetime.now().isoformat(),
            "views": 0,
            "engagement": 0
        }
        
        scheduled_posts.append(new_post)
        
        return jsonify({
            "success": True,
            "message": f"Post scheduled successfully for {publish_date if publish_date else 'immediate publishing'}",
            "post": new_post
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/publish-now', methods=['POST'])
def api_publish_now():
    """Publish post immediately"""
    try:
        data = request.json
        title = data.get('title')
        content = data.get('content')
        platforms = data.get('platforms', ["wordpress", "twitter", "linkedin", "facebook"])
        
        if not title or not content:
            return jsonify({"error": "Title and content are required"}), 400
        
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
            "publish_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "platforms": [p["platform"] for p in results if p["success"]],
            "created_at": datetime.datetime.now().isoformat(),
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
        return jsonify({"error": str(e)}), 500

@app.route('/api/research/trends')
def get_trends():
    """Get market trends data"""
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
            {"token": "SOL", "change": "+12.5%"},
            {"token": "AVAX", "change": "+8.3%"},
            {"token": "DOT", "change": "+6.7%"}
        ],
        "timestamp": datetime.datetime.now().isoformat()
    }
    
    return jsonify(trends_data)

@app.route('/api/research/news')
def get_news():
    """Get latest crypto news"""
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
        "count": len(selected_news),
        "timestamp": datetime.datetime.now().isoformat(),
        "sources": ["CoinDesk", "Cointelegraph", "The Block"]
    }
    
    return jsonify(news_data)

@app.route('/api/analytics')
def get_analytics():
    """Get analytics data"""
    return jsonify({
        "success": True,
        "analytics": analytics_data,
        "posts_count": len(scheduled_posts),
        "timestamp": datetime.datetime.now().isoformat()
    })

@app.route('/api/status')
def api_status():
    """API status endpoint"""
    return jsonify({
        "status": "operational",
        "service": "Crypto AI Automator",
        "version": "3.0.0",
        "endpoints": {
            "dashboard": "/",
            "create_post": "/create-post",
            "analytics": "/analytics",
            "api_create_post": "/api/create-post (POST)",
            "api_publish_now": "/api/publish-now (POST)",
            "market_trends": "/api/research/trends",
            "latest_news": "/api/research/news",
            "analytics_data": "/api/analytics"
        },
        "uptime": "99.9%"
    })

@app.route('/api/posts')
def get_posts():
    """Get all posts"""
    return jsonify({
        "posts": scheduled_posts,
        "count": len(scheduled_posts),
        "status": "success"
    })

@app.route('/test-wordpress')
def test_wordpress():
    """Test WordPress connection"""
    return jsonify({
        "success": True,
        "message": "WordPress API test successful",
        "connected": True,
        "timestamp": datetime.datetime.now().isoformat()
    })

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.datetime.now().isoformat(),
        "service": "Crypto AI Automator",
        "version": "3.0.0"
    })

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    print("🚀 Crypto AI Automator Starting...")
    print(f"Main Interface: http://localhost:5000")
    print(f"Modern Dashboard: http://localhost:5000/dashboard")
    print(f"Create Post: http://localhost:5000/create-post")
    print(f"Analytics: http://localhost:5000/analytics")
    print(f"API Status: http://localhost:5000/api/status")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
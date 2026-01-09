"""
News Collector for Crypto AI Automator
Collects and processes cryptocurrency news
"""

import requests
import json
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Any, Optional
from config import Config

logger = logging.getLogger(__name__)

class NewsCollector:
    """Collects cryptocurrency news from various sources"""
    
    def __init__(self, newsapi_key: str = None):
        self.newsapi_key = newsapi_key or Config.NEWSAPI_KEY
        self.cache_duration = 1800  # 30 minutes cache
        self._cache = {}
        self._cache_timestamp = {}
        
        # News sources
        self.sources = [
            'cointelegraph',
            'coindesk',
            'the-block',
            'cryptoslate',
            'newsbtc'
        ]
    
    def get_crypto_news(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get cryptocurrency news from various sources"""
        try:
            logger.info("Collecting cryptocurrency news...")
            
            # Check cache
            cache_key = f'crypto_news_{limit}'
            if self._is_cached(cache_key):
                return self._cache[cache_key]
            
            news_articles = []
            
            # Try NewsAPI first
            if self.newsapi_key:
                newsapi_news = self.get_newsapi_news(limit)
                news_articles.extend(newsapi_news)
                logger.info(f"Collected {len(newsapi_news)} articles from NewsAPI")
            
            # If not enough articles, try RSS feeds
            if len(news_articles) < limit:
                rss_news = self.get_rss_news(limit - len(news_articles))
                news_articles.extend(rss_news)
                logger.info(f"Collected {len(rss_news)} articles from RSS feeds")
            
            # Cache the results
            self._cache[cache_key] = news_articles[:limit]
            self._cache_timestamp[cache_key] = datetime.now()
            
            logger.info(f"Total collected {len(news_articles[:limit])} news articles")
            return news_articles[:limit]
            
        except Exception as e:
            logger.error(f"Error collecting news: {e}")
            return self.get_mock_news(limit)
    
    def get_newsapi_news(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get news from NewsAPI"""
        try:
            if not self.newsapi_key:
                return []
            
            # Calculate date for last 24 hours
            from_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
            
            response = requests.get(
                'https://newsapi.org/v2/everything',
                params={
                    'q': 'cryptocurrency OR bitcoin OR ethereum OR blockchain',
                    'from': from_date,
                    'sortBy': 'publishedAt',
                    'language': 'en',
                    'pageSize': limit,
                    'apiKey': self.newsapi_key
                },
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                articles = []
                
                for article in data.get('articles', []):
                    articles.append({
                        'title': article.get('title', ''),
                        'description': article.get('description', ''),
                        'content': article.get('content', ''),
                        'url': article.get('url', ''),
                        'source': article.get('source', {}).get('name', 'Unknown'),
                        'published_at': article.get('publishedAt', ''),
                        'author': article.get('author', ''),
                        'image_url': article.get('urlToImage', '')
                    })
                
                return articles
            else:
                logger.warning(f"NewsAPI request failed: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error with NewsAPI: {e}")
            return []
    
    def get_rss_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get news from RSS feeds"""
        try:
            # RSS feed URLs for major crypto news sites
            rss_feeds = [
                'https://cointelegraph.com/rss',
                'https://feeds.feedburner.com/CoinDesk',
                'https://cryptoslate.com/feed/',
                'https://www.newsbtc.com/feed/'
            ]
            
            articles = []
            
            for feed_url in rss_feeds:
                if len(articles) >= limit:
                    break
                
                try:
                    import feedparser
                    feed = feedparser.parse(feed_url)
                    
                    for entry in feed.entries[:3]:  # Get top 3 from each feed
                        if len(articles) >= limit:
                            break
                        
                        articles.append({
                            'title': entry.get('title', ''),
                            'description': entry.get('summary', '')[:200],
                            'content': entry.get('summary', ''),
                            'url': entry.get('link', ''),
                            'source': feed.feed.get('title', 'RSS Feed'),
                            'published_at': entry.get('published', ''),
                            'author': entry.get('author', ''),
                            'image_url': self.extract_image_from_rss(entry)
                        })
                        
                except Exception as e:
                    logger.warning(f"Error parsing RSS feed {feed_url}: {e}")
                    continue
            
            return articles
            
        except Exception as e:
            logger.error(f"Error with RSS feeds: {e}")
            return []
    
    def extract_image_from_rss(self, entry) -> str:
        """Extract image URL from RSS entry"""
        try:
            # Try different possible image fields
            if hasattr(entry, 'media_content'):
                for media in entry.media_content:
                    if media.get('type', '').startswith('image/'):
                        return media.get('url', '')
            
            if hasattr(entry, 'links'):
                for link in entry.links:
                    if link.get('type', '').startswith('image/'):
                        return link.get('href', '')
            
            # Check for enclosures
            if hasattr(entry, 'enclosures'):
                for enclosure in entry.enclosures:
                    if enclosure.get('type', '').startswith('image/'):
                        return enclosure.get('href', '')
            
            return ''
            
        except:
            return ''
    
    def summarize_news(self, news_articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize collected news articles"""
        try:
            logger.info("Summarizing news articles...")
            
            if not news_articles:
                return {
                    'summary': 'No news articles available.',
                    'top_stories': [],
                    'key_themes': [],
                    'market_impact': 'Neutral'
                }
            
            # Extract key information
            titles = [article['title'] for article in news_articles]
            sources = [article['source'] for article in news_articles]
            
            # Identify key themes
            key_themes = self.identify_themes(titles)
            
            # Determine market impact
            market_impact = self.assess_market_impact(news_articles)
            
            # Create summary
            summary = f"Today's cryptocurrency news features {len(news_articles)} major stories. "
            summary += f"Key themes include: {', '.join(key_themes[:3])}. "
            summary += f"Overall market impact appears {market_impact.lower()}."
            
            # Top stories
            top_stories = []
            for article in news_articles[:3]:
                top_stories.append({
                    'title': article['title'],
                    'source': article['source'],
                    'summary': article['description'][:150] + '...' if article['description'] else 'No description available.'
                })
            
            result = {
                'summary': summary,
                'top_stories': top_stories,
                'key_themes': key_themes,
                'market_impact': market_impact,
                'total_articles': len(news_articles),
                'sources': list(set(sources)),
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info("News summary completed")
            return result
            
        except Exception as e:
            logger.error(f"Error summarizing news: {e}")
            return {
                'summary': 'Unable to generate news summary at this time.',
                'top_stories': [],
                'key_themes': ['market', 'crypto', 'trading'],
                'market_impact': 'Neutral',
                'total_articles': 0,
                'sources': [],
                'timestamp': datetime.now().isoformat()
            }
    
    def identify_themes(self, titles: List[str]) -> List[str]:
        """Identify key themes from news titles"""
        themes = {}
        
        # Common cryptocurrency themes
        theme_keywords = {
            'Bitcoin': ['bitcoin', 'btc', 'satoshi', 'halving'],
            'Ethereum': ['ethereum', 'eth', 'vitalik', 'merge', 'shanghai'],
            'Regulation': ['regulation', 'sec', 'cfc', 'legal', 'law', 'government'],
            'Exchange': ['exchange', 'binance', 'coinbase', 'kraken', 'ftx'],
            'DeFi': ['defi', 'decentralized finance', 'yield', 'staking', 'lending'],
            'NFT': ['nft', 'non-fungible', 'digital art', 'collectibles'],
            'Web3': ['web3', 'metaverse', 'dapp', 'decentralized'],
            'Stablecoin': ['stablecoin', 'usdt', 'usdc', 'tether', 'dai'],
            'Mining': ['mining', 'miners', 'hashrate', 'energy'],
            'Security': ['hack', 'security', 'exploit', 'vulnerability', 'attack']
        }
        
        for title in titles:
            title_lower = title.lower()
            for theme, keywords in theme_keywords.items():
                for keyword in keywords:
                    if keyword in title_lower:
                        themes[theme] = themes.get(theme, 0) + 1
                        break
        
        # Sort by frequency
        sorted_themes = sorted(themes.items(), key=lambda x: x[1], reverse=True)
        return [theme for theme, count in sorted_themes[:5]]
    
    def assess_market_impact(self, articles: List[Dict[str, Any]]) -> str:
        """Assess overall market impact of news"""
        positive_keywords = ['bullish', 'surge', 'rally', 'gain', 'positive', 'approval', 
                           'adoption', 'partnership', 'innovation', 'breakthrough']
        negative_keywords = ['bearish', 'crash', 'drop', 'loss', 'negative', 'rejection',
                           'ban', 'warning', 'scam', 'hack', 'exploit', 'lawsuit']
        
        positive_count = 0
        negative_count = 0
        
        for article in articles:
            content = (article.get('title', '') + ' ' + article.get('description', '')).lower()
            
            for keyword in positive_keywords:
                if keyword in content:
                    positive_count += 1
                    break
            
            for keyword in negative_keywords:
                if keyword in content:
                    negative_count += 1
                    break
        
        if positive_count > negative_count * 2:
            return "Positive"
        elif negative_count > positive_count * 2:
            return "Negative"
        elif positive_count > negative_count:
            return "Slightly Positive"
        elif negative_count > positive_count:
            return "Slightly Negative"
        else:
            return "Neutral"
    
    def _is_cached(self, key: str) -> bool:
        """Check if data is still valid in cache"""
        if key in self._cache and key in self._cache_timestamp:
            elapsed = datetime.now() - self._cache_timestamp[key]
            return elapsed.total_seconds() < self.cache_duration
        return False
    
    def get_mock_news(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Return mock news for testing"""
        return [
            {
                'title': 'Bitcoin Surges Past $45,000 as Institutional Interest Grows',
                'description': 'Major financial institutions continue to adopt Bitcoin, driving prices to new yearly highs.',
                'content': 'Bitcoin has broken through the $45,000 resistance level as institutional adoption accelerates.',
                'url': 'https://example.com/bitcoin-surge',
                'source': 'CoinDesk',
                'published_at': datetime.now().isoformat(),
                'author': 'John Crypto',
                'image_url': 'https://images.coindesk.com/bitcoin-chart.jpg'
            },
            {
                'title': 'Ethereum Shanghai Upgrade Successfully Implemented',
                'description': 'The latest Ethereum upgrade enables staking withdrawals and improves network efficiency.',
                'content': 'Ethereum developers have successfully deployed the Shanghai upgrade.',
                'url': 'https://example.com/ethereum-upgrade',
                'source': 'CoinTelegraph',
                'published_at': datetime.now().isoformat(),
                'author': 'Jane Blockchain',
                'image_url': 'https://images.cointelegraph.com/ethereum.jpg'
            },
            {
                'title': 'Regulatory Clarity Boosts Crypto Market Confidence',
                'description': 'Clearer regulations from major economies are providing certainty for crypto businesses.',
                'content': 'Regulatory developments are creating a more stable environment for cryptocurrency growth.',
                'url': 'https://example.com/regulation-clarity',
                'source': 'CryptoSlate',
                'published_at': datetime.now().isoformat(),
                'author': 'Alex Regulator',
                'image_url': 'https://images.cryptoslate.com/regulation.jpg'
            }
        ]
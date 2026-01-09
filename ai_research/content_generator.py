"""
Content Generator for Crypto AI Automator
Generates AI-powered content based on market trends
"""

import openai
import json
from datetime import datetime
import logging
from typing import Dict, List, Any, Optional
from config import Config

logger = logging.getLogger(__name__)

class ContentGenerator:
    """Generates AI-powered content for crypto market analysis"""
    
    def __init__(self):
        self.openai_api_key = Config.OPENROUTER_API_KEY
        self.huggingface_token = Config.HUGGINGFACE_TOKEN
        self.oceanwp_theme = Config.OCEANWP_THEME
        
        # Content templates
        self.templates = {
            'market_analysis': self.market_analysis_template(),
            'news_summary': self.news_summary_template(),
            'technical_analysis': self.technical_analysis_template(),
            'beginner_guide': self.beginner_guide_template()
        }
    
    def generate_market_analysis(self, trends_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate market analysis content based on trends"""
        try:
            logger.info("Generating market analysis content...")
            
            # Generate title
            title = self.generate_market_analysis_title(trends_data)
            
            # Generate content using AI or template
            if self.openai_api_key:
                content = self.generate_with_openai(trends_data, 'market_analysis')
            else:
                content = self.generate_with_template(trends_data, 'market_analysis')
            
            # Format for OceanWP
            content = self.format_for_oceanwp(content)
            
            # Generate excerpt
            excerpt = self.generate_excerpt(content)
            
            # Determine categories
            categories = self.determine_categories(title, content)
            
            return {
                'title': title,
                'content': content,
                'excerpt': excerpt,
                'categories': categories,
                'type': 'market_analysis',
                'trends_data': trends_data,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating market analysis: {e}")
            return self.generate_fallback_content()
    
    def generate_from_news(self, news_data: Dict[str, Any], trends_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate content from news articles"""
        try:
            logger.info("Generating content from news...")
            
            # Combine news and trends
            combined_data = {
                'news': news_data,
                'trends': trends_data,
                'timestamp': datetime.now().isoformat()
            }
            
            # Generate title
            title = self.generate_news_title(news_data)
            
            # Generate content
            if self.openai_api_key:
                content = self.generate_with_openai(combined_data, 'news_summary')
            else:
                content = self.generate_with_template(combined_data, 'news_summary')
            
            # Format for OceanWP
            content = self.format_for_oceanwp(content)
            
            # Generate excerpt
            excerpt = self.generate_excerpt(content)
            
            # Determine categories
            categories = self.determine_categories(title, content)
            
            return {
                'title': title,
                'content': content,
                'excerpt': excerpt,
                'categories': categories,
                'type': 'news_summary',
                'news_data': news_data,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating news content: {e}")
            return self.generate_fallback_content()
    
    def generate_with_openai(self, data: Dict[str, Any], content_type: str) -> str:
        """Generate content using OpenAI API"""
        try:
            openai.api_key = self.openai_api_key
            
            # Prepare prompt based on content type
            prompt = self.create_prompt(data, content_type)
            
            # Call OpenAI API
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a cryptocurrency market analyst writing for a professional audience."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1500,
                temperature=0.7
            )
            
            content = response.choices[0].message.content.strip()
            
            logger.info("Content generated successfully with OpenAI")
            return content
            
        except Exception as e:
            logger.error(f"Error with OpenAI generation: {e}")
            return self.generate_with_template(data, content_type)
    
    def generate_with_template(self, data: Dict[str, Any], content_type: str) -> str:
        """Generate content using template"""
        try:
            template = self.templates.get(content_type, self.templates['market_analysis'])
            
            # Fill template with data
            content = template.format(
                date=datetime.now().strftime('%B %d, %Y'),
                time=datetime.now().strftime('%I:%M %p'),
                sentiment=data.get('trends', {}).get('sentiment', 'Neutral'),
                sentiment_score=data.get('trends', {}).get('sentiment_score', 50),
                market_cap=data.get('trends', {}).get('market_cap', 0),
                bitcoin_dom=data.get('trends', {}).get('bitcoin_dominance', 48.5),
                fear_greed=data.get('trends', {}).get('fear_greed_index', 55),
                fear_greed_label=data.get('trends', {}).get('fear_greed_label', 'Neutral')
            )
            
            logger.info("Content generated successfully with template")
            return content
            
        except Exception as e:
            logger.error(f"Error with template generation: {e}")
            return self.market_analysis_template().format(
                date=datetime.now().strftime('%B %d, %Y'),
                time=datetime.now().strftime('%I:%M %p'),
                sentiment='Neutral',
                sentiment_score=50,
                market_cap=1680000000000,
                bitcoin_dom=48.5,
                fear_greed=55,
                fear_greed_label='Neutral'
            )
    
    def create_prompt(self, data: Dict[str, Any], content_type: str) -> str:
        """Create prompt for AI generation"""
        if content_type == 'market_analysis':
            return f"""Generate a comprehensive cryptocurrency market analysis report.
            
Current Market Data:
- Sentiment: {data.get('sentiment', 'Neutral')} (Score: {data.get('sentiment_score', 50)}/100)
- Total Market Cap: ${data.get('market_cap', 0):,.0f}
- Bitcoin Dominance: {data.get('bitcoin_dominance', 48.5)}%
- Fear & Greed Index: {data.get('fear_greed_index', 55)} ({data.get('fear_greed_label', 'Neutral')})
- Trending Coins: {', '.join([coin['name'] for coin in data.get('top_trends', [])[:3]])}

Please include:
1. Market overview and key developments
2. Bitcoin and Ethereum analysis
3. Altcoin market performance
4. Technical levels and support/resistance
5. Trading recommendations
6. Risk assessment

Write in a professional, analytical tone suitable for cryptocurrency investors."""
        
        elif content_type == 'news_summary':
            news_items = data.get('news', {}).get('articles', [])
            news_summary = "\n".join([
                f"- {article.get('title', '')}: {article.get('description', '')[:100]}..."
                for article in news_items[:5]
            ])
            
            return f"""Summarize today's cryptocurrency news and provide analysis.
            
Recent News:
{news_summary}

Market Context:
- Market Sentiment: {data.get('trends', {}).get('sentiment', 'Neutral')}
- Key Trends: {data.get('trends', {}).get('top_trends', [])[:3]}

Please provide:
1. Summary of key news stories
2. Impact analysis on market
3. Implications for traders/investors
4. Outlook and predictions
5. Actionable insights

Write in a journalistic but analytical style."""
        
        else:
            return "Generate a comprehensive cryptocurrency market report."
    
    def generate_market_analysis_title(self, trends_data: Dict[str, Any]) -> str:
        """Generate a title for market analysis"""
        sentiment = trends_data.get('sentiment', 'Neutral')
        
        titles = {
            'Very Bullish': [
                f"Crypto Market Surge: Key Opportunities as Sentiment Turns {sentiment}",
                f"{sentiment} Market Outlook: Top Positions for Maximum Gains"
            ],
            'Bullish': [
                f"Crypto Market Analysis: {sentiment} Trends and Investment Strategies",
                f"{sentiment} Momentum: Analyzing Market Opportunities"
            ],
            'Neutral-Bullish': [
                f"Market Analysis: Navigating {sentiment} Conditions in Crypto",
                f"{sentiment} Outlook: Strategic Positions for Current Market"
            ],
            'Neutral': [
                f"Crypto Market Update: Analysis of {sentiment} Market Conditions",
                f"Market Intelligence: {sentiment} Trends and Trading Levels"
            ],
            'Neutral-Bearish': [
                f"Market Analysis: {sentiment} Conditions and Risk Management",
                f"{sentiment} Market: Key Levels and Strategic Outlook"
            ],
            'Bearish': [
                f"Crypto Market Analysis: Navigating {sentiment} Conditions",
                f"{sentiment} Market Outlook: Risk Management Strategies"
            ],
            'Very Bearish': [
                f"Market Alert: {sentiment} Conditions and Portfolio Protection",
                f"{sentiment} Market Analysis: Defensive Strategies"
            ]
        }
        
        import random
        title_list = titles.get(sentiment, titles['Neutral'])
        return random.choice(title_list)
    
    def generate_news_title(self, news_data: Dict[str, Any]) -> str:
        """Generate a title for news summary"""
        import random
        
        titles = [
            "Crypto News Digest: Key Developments and Market Impact",
            "Today's Crypto News: Analysis and Market Implications",
            "Crypto Market Update: News Summary and Investor Insights",
            "Breaking Crypto News: Analysis and Trading Implications",
            "Crypto News Roundup: Market Analysis and Outlook"
        ]
        
        return random.choice(titles)
    
    def generate_excerpt(self, content: str, max_length: int = 200) -> str:
        """Generate excerpt from content"""
        # Extract first paragraph or truncate
        paragraphs = content.split('\n\n')
        if paragraphs:
            excerpt = paragraphs[0].strip()
            if len(excerpt) > max_length:
                excerpt = excerpt[:max_length] + '...'
            return excerpt
        
        # Fallback: truncate content
        if len(content) > max_length:
            return content[:max_length] + '...'
        return content
    
    def determine_categories(self, title: str, content: str) -> List[str]:
        """Determine categories based on content"""
        categories = []
        text = (title + ' ' + content).lower()
        
        # Check for Bitcoin-related keywords
        bitcoin_keywords = ['bitcoin', 'btc', 'halving', 'satoshi']
        if any(keyword in text for keyword in bitcoin_keywords):
            categories.append('Bitcoin')
        
        # Check for Altcoin keywords
        altcoin_keywords = ['ethereum', 'eth', 'solana', 'sol', 'cardano', 'ada', 'altcoin', 'altcoins']
        if any(keyword in text for keyword in altcoin_keywords):
            categories.append('Altcoins')
        
        # Check for Exchange keywords
        exchange_keywords = ['coinbase', 'exchange', 'trading', 'binance', 'kraken']
        if any(keyword in text for keyword in exchange_keywords):
            categories.append('Coinbase Crypto')
        
        # Check for Stablecoin keywords
        stablecoin_keywords = ['stablecoin', 'usdt', 'usdc', 'tether', 'dai']
        if any(keyword in text for keyword in stablecoin_keywords):
            categories.append('Stablecoins')
        
        # Check for NFT keywords
        nft_keywords = ['nft', 'non-fungible', 'digital art', 'collectibles']
        if any(keyword in text for keyword in nft_keywords):
            categories.append('NFTs')
        
        # Default to Beginner's Guide if no categories found
        if not categories:
            categories.append("Beginner's Guide")
        
        return categories
    
    def format_for_oceanwp(self, content: str) -> str:
        """Format content for OceanWP theme"""
        # Add OceanWP-compatible Gutenberg blocks
        formatted = f"""<!-- wp:paragraph -->
<p><strong>📊 Market Analysis Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</strong></p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p><em>This automated analysis provides institutional-grade insights into cryptocurrency market conditions.</em></p>
<!-- /wp:paragraph -->

{content}

<!-- wp:separator -->
<hr class="wp-block-separator"/>
<!-- /wp:separator -->

<!-- wp:paragraph -->
<p><em>Disclaimer: This content is generated automatically for informational purposes only. Cryptocurrency investments carry risk. Always conduct your own research and consult with financial advisors.</em></p>
<!-- /wp:paragraph -->"""
        
        return formatted
    
    def market_analysis_template(self) -> str:
        """Template for market analysis"""
        return """<!-- wp:heading -->
<h2>Market Overview</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>The cryptocurrency market is currently showing {sentiment} sentiment with a score of {sentiment_score}/100. Total market capitalization stands at ${market_cap:,.0f}, with Bitcoin maintaining {bitcoin_dom}% dominance. The Fear &amp; Greed Index reads {fear_greed} ({fear_greed_label}), indicating {fear_greed_label.lower()} market conditions.</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2>Bitcoin (BTC) Analysis</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Bitcoin continues to demonstrate resilience as the market leader. Current technical indicators suggest consolidation within established ranges. Key support and resistance levels remain critical for determining next directional moves.</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2>Ethereum (ETH) &amp; Altcoin Performance</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Ethereum maintains its position as the leading smart contract platform, with network activity showing steady growth. Major altcoins are following broader market trends, with selective outperformance in specific sectors including DeFi and Layer 2 solutions.</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2>Technical Analysis</h2>
<!-- /wp:heading -->

<!-- wp:list -->
<ul>
<li><strong>Bitcoin Support:</strong> $41,500 - $42,000</li>
<li><strong>Bitcoin Resistance:</strong> $44,500 - $45,000</li>
<li><strong>Ethereum Support:</strong> $2,300 - $2,350</li>
<li><strong>Ethereum Resistance:</strong> $2,600 - $2,650</li>
<li><strong>Market Structure:</strong> {sentiment} with consolidation tendencies</li>
</ul>
<!-- /wp:list -->

<!-- wp:heading -->
<h2>Trading Recommendations</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Given current {sentiment.lower()} conditions, consider the following strategies:</p>
<!-- /wp:paragraph -->

<!-- wp:list -->
<ul>
<li>Maintain core Bitcoin and Ethereum positions</li>
<li>Consider dollar-cost averaging during dips</li>
<li>Implement strict risk management (15-20% stop losses)</li>
<li>Focus on established projects with strong fundamentals</li>
<li>Monitor key support/resistance levels for entry/exit points</li>
</ul>
<!-- /wp:list -->

<!-- wp:heading -->
<h2>Risk Assessment</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Market volatility remains elevated. Key risks include regulatory developments, macroeconomic factors, and potential liquidity events. Maintain appropriate position sizing and never allocate more than you can afford to lose.</p>
<!-- /wp:paragraph -->"""
    
    def generate_fallback_content(self) -> Dict[str, Any]:
        """Generate fallback content when generation fails"""
        return {
            'title': "Crypto Market Analysis and Outlook",
            'content': self.market_analysis_template().format(
                date=datetime.now().strftime('%B %d, %Y'),
                time=datetime.now().strftime('%I:%M %p'),
                sentiment='Neutral',
                sentiment_score=50,
                market_cap=1680000000000,
                bitcoin_dom=48.5,
                fear_greed=55,
                fear_greed_label='Neutral'
            ),
            'excerpt': "Comprehensive analysis of current cryptocurrency market conditions, technical levels, and investment strategies.",
            'categories': ["Beginner's Guide"],
            'type': 'market_analysis',
            'generated_at': datetime.now().isoformat()
        }
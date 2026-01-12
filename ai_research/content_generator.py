"""Enhanced Content Generator for Crypto AI Automator
With OpenRouter AI support
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
import requests
import random
import time

logger = logging.getLogger(__name__)

class ContentGenerator:
    """AI content generator with OpenRouter support"""
    
    def __init__(self, api_key: str = None):
        # Configuration for OpenRouter
        self.config = {
            'OPENROUTER_API_KEY': api_key or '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',  # Your OpenRouter API key
            'OPENROUTER_API_URL': 'https://openrouter.ai/api/v1/chat/completions',
            'AI_MODELS': {
                'primary': 'deepseek/deepseek-chat',  # Free model via OpenRouter
                'secondary': 'openai/gpt-3.5-turbo',  # Fallback model
                'free': 'huggingfaceh4/zephyr-7b-beta'  # Completely free
            },
            'AI_SETTINGS': {
                'max_tokens': 2000,
                'temperature': 0.7,
                'system_prompt': """You are a professional cryptocurrency analyst and financial writer. 
                Generate engaging, informative, and SEO-optimized content about cryptocurrency markets, 
                trading strategies, and investment opportunities. Write in a clear, professional tone 
                with actionable insights."""
            }
        }
        
        # Featured images for each content type
        self.featured_images = {
            'market_analysis': 'https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f?w=1200&h=630&fit=crop',
            'news_summary': 'https://images.unsplash.com/photo-1640340434855-6084b1f4901c?w=1200&h=630&fit=crop',
            'technical_analysis': 'https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=1200&h=630&fit=crop',
            'beginner_guide': 'https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f?w=1200&h=630&fit=crop'
        }
        
        # Content templates for fallback
        self.templates = self._initialize_templates()
        
        logger.info("ContentGenerator initialized with OpenRouter support")
    
    def _initialize_templates(self):
        """Initialize content templates"""
        return {
            'market_analysis': self._market_analysis_template(),
            'news_summary': self._news_summary_template(),
            'technical_analysis': self._technical_analysis_template(),
            'beginner_guide': self._beginner_guide_template()
        }
    
    def generate_market_analysis(self, trends_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate market analysis content using AI"""
        try:
            logger.info("Generating market analysis content...")
            
            if trends_data is None:
                trends_data = self._get_default_trends_data()
            
            # Generate title
            title = self._generate_market_title(trends_data)
            
            # Generate content with AI
            content = self._generate_with_openrouter(
                data=trends_data,
                content_type='market_analysis',
                title=title
            )
            
            # Format content
            formatted_content = self._format_content(content)
            
            # Generate metadata
            excerpt = self._generate_excerpt(formatted_content)
            categories = self._determine_categories('market_analysis')
            tags = self._generate_tags(formatted_content, 'market_analysis')
            
            return {
                'title': title,
                'content': formatted_content,
                'excerpt': excerpt,
                'featured_image': self.featured_images['market_analysis'],
                'categories': categories,
                'tags': tags,
                'type': 'market_analysis',
                'word_count': len(formatted_content.split()),
                'reading_time': f"{max(2, len(formatted_content.split()) // 200)} min read",
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating market analysis: {e}")
            return self._generate_fallback_content('market_analysis')
    
    def generate_from_news(self, news_data: Dict[str, Any] = None, 
                          trends_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Generate content from news summary using AI"""
        try:
            logger.info("Generating news summary content...")
            
            if news_data is None:
                news_data = self._get_default_news_data()
            
            if trends_data is None:
                trends_data = {'sentiment': 'neutral'}
            
            # Generate title
            title = self._generate_news_title(news_data)
            
            # Generate content with AI
            content = self._generate_with_openrouter(
                data={'news': news_data, 'trends': trends_data},
                content_type='news_summary',
                title=title
            )
            
            # Format content
            formatted_content = self._format_content(content)
            
            # Generate metadata
            excerpt = self._generate_excerpt(formatted_content)
            categories = self._determine_categories('news_summary')
            tags = self._generate_tags(formatted_content, 'news_summary')
            
            return {
                'title': title,
                'content': formatted_content,
                'excerpt': excerpt,
                'featured_image': self.featured_images['news_summary'],
                'categories': categories,
                'tags': tags,
                'type': 'news_summary',
                'word_count': len(formatted_content.split()),
                'reading_time': f"{max(2, len(formatted_content.split()) // 200)} min read",
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating news content: {e}")
            return self._generate_fallback_content('news_summary')
    
    def generate_technical_analysis(self, title: str = None) -> Dict[str, Any]:
        """Generate technical analysis content using AI"""
        try:
            logger.info("Generating technical analysis content...")
            
            if title is None:
                title = f"Technical Analysis: {datetime.now().strftime('%B %d, %Y')}"
            
            # Prepare data
            data = {
                'title': title,
                'date': datetime.now().strftime('%B %d, %Y'),
                'market_conditions': self._get_market_conditions()
            }
            
            # Generate content with AI
            content = self._generate_with_openrouter(
                data=data,
                content_type='technical_analysis',
                title=title
            )
            
            # Format content
            formatted_content = self._format_content(content)
            
            # Generate metadata
            excerpt = self._generate_excerpt(formatted_content)
            categories = self._determine_categories('technical_analysis')
            tags = self._generate_tags(formatted_content, 'technical_analysis')
            
            return {
                'title': title,
                'content': formatted_content,
                'excerpt': excerpt,
                'featured_image': self.featured_images['technical_analysis'],
                'categories': categories,
                'tags': tags,
                'type': 'technical_analysis',
                'word_count': len(formatted_content.split()),
                'reading_time': f"{max(3, len(formatted_content.split()) // 200)} min read",
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating technical analysis: {e}")
            return self._generate_fallback_content('technical_analysis')
    
    def generate_beginner_guide(self, topic: str = None) -> Dict[str, Any]:
        """Generate beginner guide content using AI"""
        try:
            logger.info("Generating beginner guide content...")
            
            if topic is None:
                topic = "Getting Started with Cryptocurrency"
            
            # Prepare data
            data = {
                'topic': topic,
                'date': datetime.now().strftime('%B %d, %Y')
            }
            
            # Generate content with AI
            content = self._generate_with_openrouter(
                data=data,
                content_type='beginner_guide',
                title=topic
            )
            
            # Format content
            formatted_content = self._format_content(content, is_beginner=True)
            
            # Generate metadata
            excerpt = self._generate_excerpt(formatted_content)
            categories = self._determine_categories('beginner_guide')
            tags = self._generate_tags(formatted_content, 'beginner_guide')
            
            return {
                'title': topic,
                'content': formatted_content,
                'excerpt': excerpt,
                'featured_image': self.featured_images['beginner_guide'],
                'categories': categories,
                'tags': tags,
                'type': 'beginner_guide',
                'word_count': len(formatted_content.split()),
                'reading_time': f"{max(5, len(formatted_content.split()) // 200)} min read",
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error generating beginner guide: {e}")
            return self._generate_fallback_content('beginner_guide')
    
    def _generate_with_openrouter(self, data: Dict[str, Any], 
                                 content_type: str, 
                                 title: str) -> str:
        """Generate content using OpenRouter API"""
        
        if not self.config['OPENROUTER_API_KEY']:
            logger.warning("No OpenRouter API key provided, using template")
            return self.templates.get(content_type, '')
        
        # Create prompt
        prompt = self._create_ai_prompt(data, content_type, title)
        
        try:
            logger.info(f"Calling OpenRouter API for {content_type}...")
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.config['OPENROUTER_API_KEY']}",
                "HTTP-Referer": "https://cryptocoinventure.com",  # Your website
                "X-Title": "Crypto AI Automator"  # Your app name
            }
            
            payload = {
                "model": self.config['AI_MODELS']['primary'],
                "messages": [
                    {
                        "role": "system",
                        "content": self.config['AI_SETTINGS']['system_prompt']
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "max_tokens": self.config['AI_SETTINGS']['max_tokens'],
                "temperature": self.config['AI_SETTINGS']['temperature']
            }
            
            response = requests.post(
                self.config['OPENROUTER_API_URL'],
                headers=headers,
                json=payload,
                timeout=60  # Increased timeout for better reliability
            )
            
            if response.status_code == 200:
                response_data = response.json()
                content = response_data.get('choices', [{}])[0].get('message', {}).get('content', '')
                
                if content and len(content) > 100:
                    logger.info("✅ OpenRouter API successful")
                    return content
                else:
                    logger.warning("OpenRouter returned empty or short content")
                    return self.templates.get(content_type, '')
            else:
                logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                # Try with free model
                return self._try_free_model(prompt)
                
        except requests.exceptions.Timeout:
            logger.error("OpenRouter API timeout")
            return self.templates.get(content_type, '')
        except Exception as e:
            logger.error(f"OpenRouter API exception: {e}")
            return self.templates.get(content_type, '')
    
    def _try_free_model(self, prompt: str) -> str:
        """Try free AI model as fallback"""
        try:
            # Try HuggingFace free endpoint
            headers = {"Content-Type": "application/json"}
            payload = {
                "inputs": prompt[:1000],  # Limit length for free endpoint
                "parameters": {
                    "max_new_tokens": 500,
                    "temperature": 0.7
                }
            }
            
            response = requests.post(
                "https://api-inference.huggingface.co/models/HuggingFaceH4/zephyr-7b-beta",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    content = data[0].get('generated_text', '')
                    if content and len(content) > 100:
                        logger.info("✅ Free model successful")
                        return content
                        
        except Exception as e:
            logger.warning(f"Free model failed: {e}")
        
        return ""
    
    def _create_ai_prompt(self, data: Dict[str, Any], content_type: str, title: str) -> str:
        """Create optimized prompt for AI"""
        
        base_prompt = f"""Generate a comprehensive cryptocurrency article titled: "{title}"

Write in professional but engaging style. Include:
- Clear introduction
- Detailed analysis with specific data points
- Actionable insights and recommendations
- Risk considerations
- Conclusion with key takeaways

Format with proper headings (## for main sections, ### for subsections).
Target length: 600-800 words.
"""
        
        if content_type == 'market_analysis':
            trends = data
            return f"""{base_prompt}

SPECIFIC INSTRUCTIONS FOR MARKET ANALYSIS:
Analyze current cryptocurrency market conditions.

Market Data to Include:
- Overall Market Sentiment: {trends.get('sentiment', 'Neutral')}
- Bitcoin Performance: {trends.get('bitcoin_status', 'stable')}
- Ethereum and Altcoins: Mention key performers
- Trading Volume Trends: {trends.get('volume_trend', 'average')}
- Key Support/Resistance Levels
- Trading Recommendations

Structure:
## Market Overview
## Bitcoin Analysis
## Altcoin Performance
## Technical Analysis
## Trading Strategy
## Risk Management
## Conclusion
"""
        
        elif content_type == 'news_summary':
            news = data.get('news', {})
            return f"""{base_prompt}

SPECIFIC INSTRUCTIONS FOR NEWS SUMMARY:
Summarize and analyze recent cryptocurrency news.

News Highlights:
{chr(10).join([f"- {item.get('title', 'News item')}" for item in news.get('top_stories', [])[:3]])}

Structure:
## Introduction & Key Developments
## Detailed News Analysis
## Market Impact Assessment
## Future Implications
## Actionable Takeaways
## Conclusion
"""
        
        elif content_type == 'technical_analysis':
            return f"""{base_prompt}

SPECIFIC INSTRUCTIONS FOR TECHNICAL ANALYSIS:
Provide detailed technical analysis of cryptocurrency markets.

Include:
## Current Market Structure
## Chart Patterns and Formations
## Technical Indicators (RSI, MACD, Moving Averages)
## Support and Resistance Levels
## Trading Strategy with Entry/Exit Points
## Risk Management Guidelines
## Conclusion
"""
        
        elif content_type == 'beginner_guide':
            topic = data.get('topic', 'Cryptocurrency Basics')
            return f"""{base_prompt}

SPECIFIC INSTRUCTIONS FOR BEGINNER GUIDE:
Write a beginner-friendly guide about: {topic}

Keep it simple and educational. Include:
## Introduction to {topic}
## Basic Concepts Explained Simply
## Step-by-Step Getting Started Guide
## Common Mistakes to Avoid
## Security Best Practices
## Resources for Further Learning
## Conclusion

Write for absolute beginners with no prior knowledge.
"""
        
        return base_prompt
    
    def _format_content(self, content: str, is_beginner: bool = False) -> str:
        """Format AI-generated content"""
        if not content:
            return "<p>Content generation failed. Please try again.</p>"
        
        # Ensure proper HTML formatting
        content = content.replace('## ', '<h2>').replace('##', '</h2>')
        content = content.replace('### ', '<h3>').replace('###', '</h3>')
        content = content.replace('\n\n', '</p><p>')
        content = content.replace('\n', '<br>')
        
        # Wrap in paragraph tags if needed
        if not content.startswith('<'):
            content = f"<p>{content}</p>"
        
        # Add WordPress/OceanWP formatting
        formatted = f"""<!-- wp:paragraph -->
<p><strong>📊 AI-Generated Crypto Analysis: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</strong></p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p><em>This content is automatically generated by AI to provide cryptocurrency market insights.</em></p>
<!-- /wp:paragraph -->

{content}

<!-- wp:separator -->
<hr class="wp-block-separator"/>
<!-- /wp:separator -->

<!-- wp:paragraph -->
<p><em>Disclaimer: Automated content for informational purposes only. Cryptocurrency investments carry risk. Always conduct your own research.</em></p>
<!-- /wp:paragraph -->"""
        
        return formatted
    
    def _generate_excerpt(self, content: str, max_words: int = 25) -> str:
        """Generate excerpt from content"""
        import re
        # Remove HTML tags
        text = re.sub('<[^<]+?>', '', content)
        words = text.split()
        
        if len(words) > max_words:
            excerpt = ' '.join(words[:max_words]) + '...'
        else:
            excerpt = text
        
        # Clean up
        excerpt = excerpt.replace('##', '').replace('###', '').strip()
        return excerpt if excerpt else "Cryptocurrency market analysis and insights."
    
    def _determine_categories(self, content_type: str) -> List[str]:
        """Determine categories based on content type"""
        categories_map = {
            'market_analysis': ['Market Analysis', 'Crypto'],
            'news_summary': ['News', 'Market Updates'],
            'technical_analysis': ['Technical Analysis', 'Trading'],
            'beginner_guide': ['Beginner Guide', 'Education', 'Crypto Basics']
        }
        return categories_map.get(content_type, ['Crypto', 'Analysis'])
    
    def _generate_tags(self, content: str, content_type: str) -> List[str]:
        """Generate tags from content"""
        base_tags = {
            'market_analysis': ['market', 'analysis', 'crypto', 'trading', 'investing'],
            'news_summary': ['news', 'updates', 'crypto', 'market', 'analysis'],
            'technical_analysis': ['technical', 'analysis', 'trading', 'charts', 'indicators'],
            'beginner_guide': ['beginner', 'guide', 'education', 'basics', 'how-to']
        }
        
        tags = base_tags.get(content_type, ['crypto', 'analysis'])
        
        # Add content-specific tags
        content_lower = content.lower()
        if 'bitcoin' in content_lower:
            tags.append('bitcoin')
        if 'ethereum' in content_lower:
            tags.append('ethereum')
        if 'defi' in content_lower:
            tags.append('defi')
        if 'nft' in content_lower:
            tags.append('nft')
        
        return list(set(tags))[:10]  # Remove duplicates, limit to 10
    
    # Template methods for fallback
    def _market_analysis_template(self):
        date = datetime.now().strftime('%B %d, %Y')
        sentiment = random.choice(['bullish', 'bearish', 'neutral', 'mixed'])
        return f"""<h2>Market Analysis: {date}</h2>
<p>The cryptocurrency market is showing {sentiment} signals as of {date}. Bitcoin maintains its dominance while altcoins show selective strength.</p>
<h3>Key Observations</h3>
<ul>
<li>Market sentiment: {sentiment.capitalize()}</li>
<li>Bitcoin holding key support levels</li>
<li>Trading volumes within normal range</li>
<li>Institutional interest remains strong</li>
</ul>
<h3>Trading Recommendations</h3>
<p>Consider {random.choice(['accumulating on dips', 'holding positions', 'taking partial profits'])} for optimal risk management.</p>"""
    
    def _news_summary_template(self):
        date = datetime.now().strftime('%B %d, %Y')
        return f"""<h2>Crypto News Summary: {date}</h2>
<p>Recent developments continue to shape cryptocurrency markets with regulatory updates and institutional adoption.</p>
<h3>Top Stories</h3>
<ul>
<li>Regulatory clarity progresses in key markets</li>
<li>Major institutions expanding crypto offerings</li>
<li>Technological innovations in blockchain scaling</li>
</ul>
<h3>Market Impact</h3>
<p>The market shows cautious optimism with balanced risk-reward dynamics.</p>"""
    
    def _technical_analysis_template(self):
        date = datetime.now().strftime('%B %d, %Y')
        return f"""<h2>Technical Analysis: {date}</h2>
<p>The daily chart shows consolidation with key levels holding. Market structure remains constructive for medium-term growth.</p>
<h3>Key Levels</h3>
<ul>
<li>Support: $42,500, $41,000</li>
<li>Resistance: $45,000, $46,500</li>
<li>Breakout level: $45,500</li>
</ul>
<h3>Trading Strategy</h3>
<p>Wait for confirmation above resistance before adding positions. Use proper stop-loss management.</p>"""
    
    def _beginner_guide_template(self):
        return """<h1>Getting Started with Cryptocurrency</h1>
<p>Welcome to cryptocurrency! This guide explains the basics for beginners.</p>
<h2>What is Cryptocurrency?</h2>
<p>Cryptocurrency is digital money secured by cryptography, operating on decentralized blockchain networks.</p>
<h2>How to Get Started</h2>
<ol>
<li>Choose a reputable cryptocurrency exchange</li>
<li>Create and secure a digital wallet</li>
<li>Start with small investments</li>
<li>Learn about different cryptocurrencies</li>
<li>Practice risk management</li>
</ol>
<h2>Essential Tips</h2>
<ul>
<li>Never invest more than you can afford to lose</li>
<li>Use strong security practices (2FA, cold storage)</li>
<li>Diversify your portfolio</li>
<li>Stay informed about market developments</li>
</ul>"""
    
    def _generate_fallback_content(self, content_type: str) -> Dict[str, Any]:
        """Generate fallback content when AI fails"""
        date = datetime.now().strftime('%B %d, %Y')
        
        templates = {
            'market_analysis': {
                'title': f"Crypto Market Analysis: {date}",
                'content': self._market_analysis_template(),
                'excerpt': f"Analysis of cryptocurrency market conditions for {date}."
            },
            'news_summary': {
                'title': f"Crypto News Summary: {date}",
                'content': self._news_summary_template(),
                'excerpt': f"Latest cryptocurrency news and updates for {date}."
            },
            'technical_analysis': {
                'title': f"Technical Analysis: {date}",
                'content': self._technical_analysis_template(),
                'excerpt': f"Technical analysis of cryptocurrency markets for {date}."
            },
            'beginner_guide': {
                'title': "Getting Started with Cryptocurrency",
                'content': self._beginner_guide_template(),
                'excerpt': "Beginner guide to understanding and investing in cryptocurrency."
            }
        }
        
        template = templates.get(content_type, templates['market_analysis'])
        
        return {
            'title': template['title'],
            'content': template['content'],
            'excerpt': template['excerpt'],
            'featured_image': self.featured_images[content_type],
            'categories': self._determine_categories(content_type),
            'tags': self._generate_tags(template['content'], content_type),
            'type': content_type,
            'word_count': len(template['content'].split()),
            'reading_time': f"{max(2, len(template['content'].split()) // 200)} min read",
            'generated_at': datetime.now().isoformat()
        }
    
    # Helper methods
    def _get_default_trends_data(self):
        """Get default trends data"""
        return {
            'sentiment': random.choice(['bullish', 'bearish', 'neutral', 'mixed']),
            'bitcoin_status': random.choice(['strong', 'stable', 'weak', 'consolidating']),
            'volume_trend': random.choice(['increasing', 'decreasing', 'stable', 'volatile']),
            'date': datetime.now().strftime('%B %d, %Y')
        }
    
    def _get_default_news_data(self):
        """Get default news data"""
        return {
            'top_stories': [
                {'title': 'Regulatory Developments Impact Market', 'summary': 'New regulations shaping crypto landscape'},
                {'title': 'Institutional Adoption Continues', 'summary': 'Major firms expanding crypto services'},
                {'title': 'Technological Innovations Advance', 'summary': 'Blockchain scaling solutions progress'}
            ]
        }
    
    def _get_market_conditions(self):
        """Get current market conditions"""
        return {
            'trend': random.choice(['uptrend', 'downtrend', 'sideways']),
            'volatility': random.choice(['high', 'medium', 'low']),
            'sentiment': random.choice(['bullish', 'bearish', 'neutral'])
        }
    
    def _generate_market_title(self, trends_data: Dict[str, Any]) -> str:
        """Generate title for market analysis"""
        sentiment = trends_data.get('sentiment', 'neutral')
        date = datetime.now().strftime('%B %d, %Y')
        
        titles = {
            'bullish': [
                f"Bull Market Momentum: Crypto Opportunities {datetime.now().strftime('%B %Y')}",
                f"Crypto Market Analysis: Strong Growth Signals for {date}",
                f"Optimistic Outlook: Crypto Market Trends {date}"
            ],
            'bearish': [
                f"Market Correction Analysis: Risk Management Strategies {date}",
                f"Crypto Market Update: Navigating Volatility {date}",
                f"Bearish Signals: Crypto Market Assessment {date}"
            ],
            'neutral': [
                f"Crypto Market Analysis: Balanced Outlook {date}",
                f"Market Assessment: Crypto Trends and Insights {date}",
                f"Cryptocurrency Market Update: {date}"
            ]
        }
        
        sentiment_key = sentiment if sentiment in titles else 'neutral'
        return random.choice(titles.get(sentiment_key, titles['neutral']))
    
    def _generate_news_title(self, news_data: Dict[str, Any]) -> str:
        """Generate title for news summary"""
        date = datetime.now().strftime('%B %d, %Y')
        titles = [
            f"Crypto News Roundup: Key Developments {date}",
            f"Cryptocurrency Market News: Latest Updates {date}",
            f"Blockchain & Crypto News Summary: {date}",
            f"Weekly Crypto News Digest: {date}"
        ]
        return random.choice(titles)
    
    def generate_content_by_type(self, content_type: str, **kwargs) -> Dict[str, Any]:
        """Generate content based on type"""
        if content_type == 'market_analysis':
            return self.generate_market_analysis(kwargs.get('trends_data'))
        elif content_type == 'news_summary':
            return self.generate_from_news(
                kwargs.get('news_data'), 
                kwargs.get('trends_data')
            )
        elif content_type == 'technical_analysis':
            return self.generate_technical_analysis(kwargs.get('title'))
        elif content_type == 'beginner_guide':
            return self.generate_beginner_guide(kwargs.get('topic'))
        else:
            # Default to market analysis
            return self.generate_market_analysis(kwargs.get('trends_data'))
    
    def get_content_types(self) -> List[str]:
        """Get available content types"""
        return ['market_analysis', 'news_summary', 'technical_analysis', 'beginner_guide']
    # In _create_ai_prompt method, replace base_prompt with:
def _create_ai_prompt(self, data: Dict[str, Any], content_type: str, title: str) -> str:
    """Create optimized prompt for analytical content"""
    
    base_prompt = f"""Generate a THIN, CONCISE, and HIGHLY ANALYTICAL cryptocurrency article titled: "{title}"

CRITICAL INSTRUCTIONS:
- Write in a DENSE, INFORMATION-RICH style (no fluff)
- Focus on DATA, STATISTICS, and SPECIFIC INSIGHTS
- Each paragraph must contain ACTIONABLE ANALYSIS
- Use BULLET POINTS for key data
- Include NUMBERS, PERCENTAGES, SPECIFIC FIGURES
- Target: 400-600 words of pure analysis
- Tone: Professional, data-driven, institutional-grade

STRUCTURE:
1. Executive Summary (2-3 sentences max)
2. Key Data Points (bullet format)
3. Technical Analysis Section
4. Market Sentiment Analysis
5. Risk Assessment
6. Specific Trading/Investment Recommendations

AVOID:
- Long introductions
- General statements
- Repetitive content
- Marketing language
- Unsupported claims
"""

# Example usage
if __name__ == "__main__":
    # Initialize with your OpenRouter API key
    generator = ContentGenerator(api_key="your-openrouter-api-key-here")
    
    # Generate market analysis
    trends_data = {
        'sentiment': 'bullish',
        'bitcoin_status': 'strong',
        'volume_trend': 'increasing'
    }
    
    result = generator.generate_market_analysis(trends_data)
    print(f"Title: {result['title']}")
    print(f"Excerpt: {result['excerpt']}")
    print(f"Word Count: {result['word_count']}")
    print(f"Featured Image: {result['featured_image']}")
    print(f"Content preview: {result['content'][:200]}...")
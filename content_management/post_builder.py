"""
Post Builder for Crypto AI Automator
Builds and formats posts for different platforms
"""

import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from config import Config

class PostBuilder:
    """Builds and formats posts for different platforms"""
    
    def __init__(self):
        self.oceanwp_theme = Config.OCEANWP_THEME
        self.content_settings = Config.CONTENT_SETTINGS
        
    def build_post(self, content_data: Dict[str, Any], post_type: str = 'market_analysis') -> Dict[str, Any]:
        """Build a complete post from content data"""
        try:
            # Get base structure based on post type
            post_structure = self.get_post_structure(post_type)
            
            # Build the post
            post = {
                'title': content_data.get('title', 'Crypto Market Analysis'),
                'content': self.format_content(content_data.get('content', ''), post_type),
                'excerpt': content_data.get('excerpt', ''),
                'categories': content_data.get('categories', []),
                'tags': content_data.get('tags', []),
                'meta': self.build_meta_data(content_data, post_type),
                'featured_image': content_data.get('featured_image'),
                'type': post_type,
                'timestamp': datetime.now().isoformat(),
                'word_count': len(content_data.get('content', '').split()),
                'reading_time': self.calculate_reading_time(content_data.get('content', ''))
            }
            
            # Add platform-specific formatting
            if post_type == 'market_analysis':
                post['content'] = self.format_market_analysis(post['content'], content_data)
            
            return post
            
        except Exception as e:
            print(f"Error building post: {e}")
            return self.build_fallback_post()
    
    def format_content(self, content: str, post_type: str) -> str:
        """Format content based on post type and platform"""
        formatted_content = content
        
        # Add OceanWP-specific formatting if enabled
        if self.oceanwp_theme['enabled']:
            formatted_content = self.format_for_oceanwp(formatted_content, post_type)
        
        # Add SEO optimization if enabled
        if self.content_settings['seo_optimized']:
            formatted_content = self.optimize_for_seo(formatted_content)
        
        # Add featured image placeholder if needed
        if self.content_settings['include_featured_image']:
            formatted_content = self.add_featured_image_placeholder(formatted_content)
        
        return formatted_content
    
    def format_for_oceanwp(self, content: str, post_type: str) -> str:
        """Format content specifically for OceanWP theme"""
        # OceanWP uses standard Gutenberg blocks
        # Ensure content uses proper block structure
        
        # Add OceanWP container classes if custom CSS is enabled
        if self.oceanwp_theme['custom_css']:
            # Wrap tables with OceanWP classes
            content = content.replace('<table>', '<table class="oceanwp-table">')
        
        # Add responsive image classes
        content = content.replace('<img ', '<img class="oceanwp-image aligncenter" ')
        
        return content
    
    def format_market_analysis(self, content: str, content_data: Dict[str, Any]) -> str:
        """Format market analysis content"""
        # Add market data summary at the beginning
        trends_data = content_data.get('trends_data', {})
        
        if trends_data:
            summary = f"""<!-- wp:paragraph {{"align":"center"}} -->
<p class="has-text-align-center"><strong>📊 MARKET SUMMARY - {datetime.now().strftime('%B %d, %Y')}</strong></p>
<!-- /wp:paragraph -->

<!-- wp:table -->
<figure class="wp-block-table">
<table>
<tbody>
<tr>
<td><strong>Overall Sentiment</strong></td>
<td>{trends_data.get('sentiment', 'Neutral')} ({trends_data.get('sentiment_score', 50)}/100)</td>
</tr>
<tr>
<td><strong>Market Cap</strong></td>
<td>${trends_data.get('market_cap', 0):,.0f}</td>
</tr>
<tr>
<td><strong>24h Volume</strong></td>
<td>${trends_data.get('volume_24h', 0):,.0f}</td>
</tr>
<tr>
<td><strong>Bitcoin Dominance</strong></td>
<td>{trends_data.get('bitcoin_dominance', 48.5)}%</td>
</tr>
<tr>
<td><strong>Fear & Greed Index</strong></td>
<td>{trends_data.get('fear_greed_index', 55)} ({trends_data.get('fear_greed_label', 'Neutral')})</td>
</tr>
</tbody>
</table>
</figure>
<!-- /wp:table -->

<!-- wp:separator -->
<hr class="wp-block-separator"/>
<!-- /wp:separator -->"""
            
            content = summary + "\n\n" + content
        
        return content
    
    def optimize_for_seo(self, content: str) -> str:
        """Optimize content for SEO"""
        # Add H1, H2, H3 tags if missing
        # Ensure proper keyword density
        # Add internal linking suggestions
        
        # For now, just ensure proper heading structure
        # In production, use a proper SEO optimization library
        
        return content
    
    def add_featured_image_placeholder(self, content: str) -> str:
        """Add featured image placeholder to content"""
        placeholder = f"""<!-- wp:image {{"align":"center","sizeSlug":"large"}} -->
<figure class="wp-block-image aligncenter size-large">
<img src="{self.get_random_image()}" alt="Cryptocurrency Market Analysis"/>
<figcaption class="wp-element-caption">Market Analysis - {datetime.now().strftime('%B %d, %Y')}</figcaption>
</figure>
<!-- /wp:image -->

<!-- wp:spacer {{"height":"20px"}} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->"""
        
        return placeholder + "\n\n" + content
    
    def get_random_image(self) -> str:
        """Get a random image from the default URLs"""
        import random
        return random.choice(self.content_settings['default_image_urls'])
    
    def build_meta_data(self, content_data: Dict[str, Any], post_type: str) -> Dict[str, Any]:
        """Build meta data for the post"""
        meta = {
            '_yoast_wpseo_title': f"{content_data.get('title', 'Crypto Analysis')} | {Config.WORDPRESS_SITES[0]['name']}",
            '_yoast_wpseo_metadesc': content_data.get('excerpt', 'Cryptocurrency market analysis and insights.'),
            '_yoast_wpseo_focuskw': self.extract_keywords(content_data.get('title', '')),
            '_ocean_post_layout': 'right-sidebar',
            '_ocean_both_sidebars_style': 'scs-style',
            '_ocean_sidebar': 'sidebar-1',
            '_ocean_second_sidebar': '0'
        }
        
        # Add type-specific meta
        if post_type == 'market_analysis':
            meta['_crypto_analysis_type'] = 'market_analysis'
            meta['_generated_by'] = 'Crypto AI Automator'
            meta['_analysis_date'] = datetime.now().isoformat()
        
        return meta
    
    def extract_keywords(self, title: str) -> str:
        """Extract keywords from title"""
        # Simple keyword extraction
        keywords = []
        crypto_terms = ['bitcoin', 'ethereum', 'crypto', 'cryptocurrency', 'market', 'analysis', 
                       'trading', 'investment', 'blockchain', 'defi', 'nft']
        
        title_lower = title.lower()
        for term in crypto_terms:
            if term in title_lower:
                keywords.append(term)
        
        return ', '.join(keywords[:3]) if keywords else 'cryptocurrency, market, analysis'
    
    def calculate_reading_time(self, content: str) -> str:
        """Calculate reading time"""
        word_count = len(content.split())
        minutes = max(1, word_count // 200)  # 200 words per minute
        
        if minutes == 1:
            return "1 min read"
        else:
            return f"{minutes} min read"
    
    def get_post_structure(self, post_type: str) -> Dict[str, Any]:
        """Get post structure based on type"""
        structures = {
            'market_analysis': {
                'sections': ['introduction', 'market_overview', 'technical_analysis', 
                            'trading_recommendations', 'conclusion'],
                'min_length': 800,
                'max_length': 3000,
                'recommended_images': 1
            },
            'news_summary': {
                'sections': ['lead', 'key_points', 'analysis', 'implications', 'outlook'],
                'min_length': 500,
                'max_length': 2000,
                'recommended_images': 1
            },
            'technical_analysis': {
                'sections': ['setup', 'analysis', 'levels', 'strategy', 'risk'],
                'min_length': 600,
                'max_length': 2500,
                'recommended_images': 2
            },
            'beginner_guide': {
                'sections': ['introduction', 'basics', 'how_to', 'tips', 'conclusion'],
                'min_length': 1000,
                'max_length': 4000,
                'recommended_images': 1
            }
        }
        
        return structures.get(post_type, structures['market_analysis'])
    
    def validate_post(self, post: Dict[str, Any]) -> Dict[str, Any]:
        """Validate post meets requirements"""
        errors = []
        warnings = []
        
        # Check title
        title = post.get('title', '')
        if len(title) < 10:
            errors.append("Title is too short (minimum 10 characters)")
        elif len(title) > 100:
            warnings.append("Title is long (recommended maximum 100 characters)")
        
        # Check content
        content = post.get('content', '')
        word_count = len(content.split())
        
        if word_count < self.content_settings['min_content_length']:
            errors.append(f"Content is too short (minimum {self.content_settings['min_content_length']} words)")
        elif word_count > self.content_settings['max_content_length']:
            warnings.append(f"Content is long (maximum {self.content_settings['max_content_length']} words)")
        
        # Check categories
        categories = post.get('categories', [])
        if not categories:
            warnings.append("No categories specified")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'word_count': word_count,
            'reading_time': self.calculate_reading_time(content)
        }
    
    def build_fallback_post(self) -> Dict[str, Any]:
        """Build a fallback post when generation fails"""
        current_date = datetime.now().strftime('%B %d, %Y')
        
        return {
            'title': f"Crypto Market Analysis - {current_date}",
            'content': f"""<!-- wp:paragraph -->
<p><strong>Market Analysis Report - {current_date}</strong></p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>The cryptocurrency market is experiencing typical volatility with mixed signals across different sectors. Bitcoin continues to dominate market attention while altcoins show selective strength.</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2>Key Observations</h2>
<!-- /wp:heading -->

<!-- wp:list -->
<ul>
<li>Market sentiment remains neutral with balanced buyer/seller activity</li>
<li>Technical indicators suggest consolidation within established ranges</li>
<li>Volume patterns indicate cautious participation from institutional investors</li>
<li>Key support and resistance levels holding across major cryptocurrencies</li>
</ul>
<!-- /wp:list -->

<!-- wp:heading -->
<h2>Trading Strategy</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Given current market conditions, a balanced approach is recommended:</p>
<!-- /wp:paragraph -->

<!-- wp:list -->
<ul>
<li>Maintain core positions in Bitcoin and Ethereum</li>
<li>Consider dollar-cost averaging for long-term accumulation</li>
<li>Implement strict risk management protocols</li>
<li>Monitor key technical levels for potential breakout opportunities</li>
</ul>
<!-- /wp:list -->

<!-- wp:heading -->
<h2>Risk Management</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Always remember that cryptocurrency investments carry significant risk. Only allocate capital you can afford to lose and maintain appropriate position sizing.</p>
<!-- /wp:paragraph -->""",
            'excerpt': f"Analysis of current cryptocurrency market conditions and trading strategies for {current_date}.",
            'categories': ["Beginner's Guide"],
            'meta': {
                '_yoast_wpseo_title': f"Crypto Market Analysis - {current_date}",
                '_yoast_wpseo_metadesc': f"Comprehensive analysis of cryptocurrency market conditions for {current_date}."
            },
            'type': 'market_analysis',
            'timestamp': datetime.now().isoformat(),
            'word_count': 250,
            'reading_time': "2 min read"
        }
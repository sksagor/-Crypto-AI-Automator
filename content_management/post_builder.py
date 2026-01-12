"""
Post Builder for Crypto AI Automator
Builds and formats posts for different platforms
"""

import json
import random
import re
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple

class PostBuilder:
    """Builds and formats posts for different platforms"""
    
    def __init__(self):
        # Default configuration if Config module is not available
        self.oceanwp_theme = {
            'enabled': True,
            'custom_css': True,
            'generate_toc': True  # Added missing property
        }
        self.content_settings = {
            'seo_optimized': True,
            'include_featured_image': True,
            'min_content_length': 300,
            'max_content_length': 3000,
            'default_image_urls': [
                "https://images.unsplash.com/photo-1516245834210-8f0a06e5862b?w=1200&h=630&fit=crop&auto=format",
                "https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f?w=1200&h=630&fit=crop&auto=format",
                "https://images.unsplash.com/photo-1639762681485-074b7f938ba0?w=1200&h=630&fit=crop&auto=format",
                "https://images.unsplash.com/photo-1621761191319-c6fb62004040?w=1200&h=630&fit=crop&auto=format"
            ]
        }
        
        # Try to get configuration from Config if available
        try:
            from config import Config
            if hasattr(Config, 'OCEANWP_THEME'):
                self.oceanwp_theme = Config.OCEANWP_THEME
            if hasattr(Config, 'CONTENT_SETTINGS'):
                self.content_settings = Config.CONTENT_SETTINGS
        except ImportError:
            pass
    
    def build_post(self, content_data: Dict[str, Any], post_type: str = 'market_analysis') -> Dict[str, Any]:
        """Build a complete post from content data"""
        try:
            # Get base structure based on post type
            post_structure = self.get_post_structure(post_type)
            
            # Use provided title or generate a default
            title = content_data.get('title', 'Crypto Market Analysis')
            raw_content = content_data.get('content', '')  # Store raw content for word count
            
            # Build the post
            post = {
                'title': title,
                'content': self.format_content(raw_content, post_type, content_data),
                'excerpt': content_data.get('excerpt', self.generate_excerpt(title, raw_content)),
                'categories': content_data.get('categories', ['Market Analysis']),
                'tags': content_data.get('tags', self.extract_tags(title)),
                'meta': self.build_meta_data(content_data, post_type),
                'featured_image': content_data.get('featured_image'),
                'type': post_type,
                'timestamp': datetime.now().isoformat(),
                'word_count': len(raw_content.split()),  # Use raw content for accurate count
                'reading_time': self.calculate_reading_time(raw_content)  # Use raw content
            }
            
            # Add platform-specific formatting
            if post_type == 'market_analysis':
                post['content'] = self.format_market_analysis(post['content'], content_data)
            
            # Validate the post
            validation_result = self.validate_post(post)
            if not validation_result['valid']:
                print(f"Post validation warnings: {validation_result['warnings']}")
            
            return post
            
        except Exception as e:
            print(f"Error building post: {e}")
            import traceback
            traceback.print_exc()
            return self.build_fallback_post(content_data)
    
    def format_content(self, content: str, post_type: str, content_data: Dict[str, Any]) -> str:
        """Format content based on post type and platform"""
        formatted_content = content
        
        # Add OceanWP-specific formatting if enabled
        if self.oceanwp_theme.get('enabled', False):
            formatted_content = self.format_for_oceanwp(formatted_content, post_type)
        
        # Add SEO optimization if enabled
        if self.content_settings.get('seo_optimized', False):
            formatted_content = self.optimize_for_seo(formatted_content, content_data.get('title', ''))
        
        # Add featured image placeholder if needed
        if self.content_settings.get('include_featured_image', False) and not content_data.get('featured_image'):
            formatted_content = self.add_featured_image_placeholder(formatted_content, content_data)
        
        return formatted_content
    
    def format_for_oceanwp(self, content: str, post_type: str) -> str:
        """Format content specifically for OceanWP theme"""
        formatted_content = content
        
        # Generate table of contents if enabled
        if self.oceanwp_theme.get('generate_toc', False):
            toc_html, content_with_anchors = self.generate_table_of_contents(content)
            if toc_html:
                # Insert TOC after first h2 or at beginning
                h2_match = re.search(r'<h2[^>]*>.*?</h2>', content_with_anchors)
                if h2_match:
                    pos = h2_match.end()
                    content_with_anchors = content_with_anchors[:pos] + '\n\n' + toc_html + content_with_anchors[pos:]
                else:
                    content_with_anchors = toc_html + '\n\n' + content_with_anchors
                formatted_content = content_with_anchors
        
        # OceanWP uses standard Gutenberg blocks
        # Ensure proper block structure
        
        # Add OceanWP container classes if custom CSS is enabled
        if self.oceanwp_theme.get('custom_css', False):
            # Wrap tables with OceanWP classes
            formatted_content = formatted_content.replace('<table>', '<table class="oceanwp-table">')
            formatted_content = formatted_content.replace('<table ', '<table class="oceanwp-table" ')
        
        # Add responsive image classes
        formatted_content = formatted_content.replace('<img ', '<img class="oceanwp-image aligncenter" ')
        
        # Wrap in OceanWP container if needed
        if self.oceanwp_theme.get('enabled', False):
            oceanwp_wrapper = f"""<div class="single-post-content-wrap oceanwp-theme">
<div class="container">
    <div class="row">
        <div class="col span_9_of_12">
            <article id="post-{int(time.time())}" class="single-post-article">
                <div class="entry-content">
                    {formatted_content}
                </div>
            </article>
        </div>
        <div class="col span_3_of_12">
            <aside class="sidebar" id="right-sidebar">
                <!-- Table of Contents or widgets will be injected here -->
            </aside>
        </div>
    </div>
</div>
</div>"""
            formatted_content = oceanwp_wrapper
        
        return formatted_content
    
    def generate_table_of_contents(self, content: str) -> Tuple[str, str]:
        """Generate table of contents from headings"""
        
        # Find all h2 and h3 headings
        headings = re.findall(r'<h([2-3])[^>]*>(.*?)</h\1>', content, re.IGNORECASE | re.DOTALL)
        
        if not headings:
            return "", content
        
        toc = '<div class="oceanwp-toc-widget"><h3 class="toc-title">Table of Contents</h3><ul class="toc-list">'
        
        for i, (level, heading_html) in enumerate(headings, 1):
            # Clean HTML tags from heading text
            heading_text = re.sub(r'<[^>]+>', '', heading_html)
            
            # Create anchor link
            anchor = heading_text.lower().replace(' ', '-').replace('&', 'and')
            anchor = re.sub(r'[^a-z0-9-]', '', anchor)
            anchor = f"section-{i}-{anchor}"  # Add prefix to avoid duplicate IDs
            
            toc += f'<li class="toc-h{level}"><a href="#{anchor}">{heading_text}</a></li>'
            
            # Add anchor to original content
            # Find the exact heading tag with its content
            heading_pattern = re.escape(f'>{heading_html}<')
            replacement = f' id="{anchor}">{heading_html}<'
            
            # Replace only the first occurrence
            content = re.sub(heading_pattern, replacement, content, count=1)
        
        toc += '</ul></div>'
        
        return toc, content
    
    def format_market_analysis(self, content: str, content_data: Dict[str, Any]) -> str:
        """Format market analysis content"""
        # Add market data summary at the beginning if trends data is available
        trends_data = content_data.get('trends_data', {})
        
        if trends_data and isinstance(trends_data, dict):
            try:
                # Format numbers safely
                market_cap = trends_data.get('market_cap', 0)
                volume_24h = trends_data.get('volume_24h', 0)
                
                # Check if values are numeric before formatting
                try:
                    market_cap_str = f"${float(market_cap):,.0f}" if market_cap else "$0"
                except (ValueError, TypeError):
                    market_cap_str = str(market_cap)
                
                try:
                    volume_str = f"${float(volume_24h):,.0f}" if volume_24h else "$0"
                except (ValueError, TypeError):
                    volume_str = str(volume_24h)
                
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
<td>{market_cap_str}</td>
</tr>
<tr>
<td><strong>24h Volume</strong></td>
<td>{volume_str}</td>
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
                
                # Only add summary if not already present
                if 'MARKET SUMMARY' not in content:
                    content = summary + "\n\n" + content
            except Exception as e:
                print(f"Error formatting market analysis: {e}")
        
        return content
    
    def optimize_for_seo(self, content: str, title: str) -> str:
        """Optimize content for SEO"""
        # Ensure proper heading structure
        # Check if content has H1, H2, H3 tags
        
        # Add H1 tag if missing (based on title)
        content_lower = content.lower()
        if '<h1' not in content_lower and '<h1>' not in content_lower:
            content = f'<h1>{title}</h1>\n\n{content}'
        
        # Ensure proper paragraph tags - but be careful not to break existing HTML
        lines = content.split('\n')
        formatted_lines = []
        in_html_tag = False
        
        for line in lines:
            stripped = line.strip()
            if not stripped:
                formatted_lines.append('')
                continue
            
            # Check if line already starts with HTML tag
            if (stripped.startswith('<') and 
                not stripped.startswith('<!--') and  # Not a comment
                '>' in stripped[:50]):  # Has closing bracket
                formatted_lines.append(line)
            elif stripped and not in_html_tag:
                # Only wrap plain text lines
                if not any(stripped.startswith(tag) for tag in ['<p>', '<h', '<div', '<ul', '<ol', '<table', '<img']):
                    formatted_lines.append(f'<p>{stripped}</p>')
                else:
                    formatted_lines.append(line)
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
    
    def add_featured_image_placeholder(self, content: str, content_data: Dict[str, Any]) -> str:
        """Add featured image placeholder to content"""
        image_url = self.get_random_image()
        title = content_data.get('title', 'Market Analysis')
        
        placeholder = f"""<!-- wp:image {{"align":"center","sizeSlug":"large"}} -->
<figure class="wp-block-image aligncenter size-large">
<img src="{image_url}" alt="{title}" class="oceanwp-image"/>
<figcaption class="wp-element-caption">Market Analysis - {datetime.now().strftime('%B %d, %Y')}</figcaption>
</figure>
<!-- /wp:image -->

<!-- wp:spacer {{"height":"20px"}} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->"""
        
        return placeholder + "\n\n" + content
    
    def get_random_image(self) -> str:
        """Get a random image from the default URLs"""
        urls = self.content_settings.get('default_image_urls', [])
        if urls:
            return random.choice(urls)
        return "https://images.unsplash.com/photo-1516245834210-8f0a06e5862b?w=1200&h=630&fit=crop&auto=format"
    
    def build_meta_data(self, content_data: Dict[str, Any], post_type: str) -> Dict[str, Any]:
        """Build meta data for the post"""
        site_name = "Crypto AI Automator"
        try:
            from config import Config
            if hasattr(Config, 'WORDPRESS_SITES') and Config.WORDPRESS_SITES:
                site_name = Config.WORDPRESS_SITES[0].get('name', 'Crypto AI Automator')
        except ImportError:
            pass
        
        title = content_data.get('title', 'Crypto Analysis')
        excerpt = content_data.get('excerpt', 'Cryptocurrency market analysis and insights.')
        
        meta = {
            '_yoast_wpseo_title': f"{title} | {site_name}",
            '_yoast_wpseo_metadesc': excerpt[:155] if excerpt else 'Cryptocurrency market analysis and insights.',
            '_yoast_wpseo_focuskw': self.extract_keywords(title),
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
        if not title:
            return 'cryptocurrency, market, analysis'
        
        keywords = []
        crypto_terms = ['bitcoin', 'ethereum', 'crypto', 'cryptocurrency', 'market', 'analysis', 
                       'trading', 'investment', 'blockchain', 'defi', 'nft', 'altcoin', 'token']
        
        title_lower = title.lower()
        for term in crypto_terms:
            if term in title_lower:
                keywords.append(term)
        
        return ', '.join(keywords[:3]) if keywords else 'cryptocurrency, market, analysis'
    
    def extract_tags(self, title: str) -> List[str]:
        """Extract tags from title"""
        if not title:
            return ['crypto', 'market']
        
        tags = []
        common_tags = ['bitcoin', 'ethereum', 'crypto', 'trading', 'analysis', 'market', 
                      'defi', 'nft', 'blockchain', 'investment', 'altcoin']
        
        title_lower = title.lower()
        for tag in common_tags:
            if tag in title_lower and tag not in tags:
                tags.append(tag)
        
        return tags[:5] if tags else ['crypto', 'market']
    
    def generate_excerpt(self, title: str, content: str) -> str:
        """Generate excerpt from title and content"""
        if not content:
            return f"Analysis of {title}. Market insights and trading recommendations."
        
        # Take first 150 characters of content (clean HTML)
        clean_content = re.sub(r'<[^>]+>', '', content)
        excerpt = clean_content[:150].strip()
        if len(clean_content) > 150:
            excerpt += '...'
        
        return excerpt
    
    def calculate_reading_time(self, content: str) -> str:
        """Calculate reading time"""
        if not content:
            return "1 min read"
        
        # Count words in clean text (no HTML)
        clean_content = re.sub(r'<[^>]+>', ' ', content)
        word_count = len(clean_content.split())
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
        # Clean HTML for word count
        clean_content = re.sub(r'<[^>]+>', ' ', content)
        word_count = len(clean_content.split())
        
        min_length = self.content_settings.get('min_content_length', 300)
        max_length = self.content_settings.get('max_content_length', 3000)
        
        if word_count < min_length:
            warnings.append(f"Content is short (minimum {min_length} words recommended)")
        elif word_count > max_length:
            warnings.append(f"Content is long (maximum {max_length} words recommended)")
        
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
    
    def build_fallback_post(self, content_data: Dict[str, Any]) -> Dict[str, Any]:
        """Build a fallback post when generation fails"""
        current_date = datetime.now().strftime('%B %d, %Y')
        title = content_data.get('title', f"Crypto Market Analysis - {current_date}")
        
        return {
            'title': title,
            'content': f"""<h1>{title}</h1>
<p><strong>Market Analysis Report - {current_date}</strong></p>
<p>The cryptocurrency market is experiencing typical volatility with mixed signals across different sectors. Bitcoin continues to dominate market attention while altcoins show selective strength.</p>

<h2>Key Observations</h2>
<ul>
<li>Market sentiment remains neutral with balanced buyer/seller activity</li>
<li>Technical indicators suggest consolidation within established ranges</li>
<li>Volume patterns indicate cautious participation from institutional investors</li>
<li>Key support and resistance levels holding across major cryptocurrencies</li>
</ul>

<h2>Trading Strategy</h2>
<p>Given current market conditions, a balanced approach is recommended:</p>
<ul>
<li>Maintain core positions in Bitcoin and Ethereum</li>
<li>Consider dollar-cost averaging for long-term accumulation</li>
<li>Implement strict risk management protocols</li>
<li>Monitor key technical levels for potential breakout opportunities</li>
</ul>

<h2>Risk Management</h2>
<p>Always remember that cryptocurrency investments carry significant risk. Only allocate capital you can afford to lose and maintain appropriate position sizing.</p>""",
            'excerpt': f"Analysis of current cryptocurrency market conditions and trading strategies for {current_date}.",
            'categories': ["Market Analysis"],
            'tags': ['crypto', 'market', 'analysis', 'trading'],
            'meta': {
                '_yoast_wpseo_title': f"{title} | Crypto AI Automator",
                '_yoast_wpseo_metadesc': f"Comprehensive analysis of cryptocurrency market conditions for {current_date}."
            },
            'type': 'market_analysis',
            'timestamp': datetime.now().isoformat(),
            'word_count': 250,
            'reading_time': "2 min read"
        }
def build_analytical_post(self, content_data: Dict[str, Any]) -> Dict[str, Any]:
    """Build analytical post with OceanWP compatibility"""
    return {
        'title': content_data['title'],
        'content': self.format_analytical_content(content_data['content']),
        'excerpt': content_data.get('excerpt', ''),
        'categories': content_data.get('categories', ['Market Analysis']),
        'tags': content_data.get('tags', []),
        'meta': self.build_analytical_meta(content_data),
        'featured_image': content_data.get('featured_image'),
        'oceanwp_compatible': True
    }

def format_analytical_content(self, content: str) -> str:
    """Format for OceanWP with analytical layout"""
    return f"""
    <!-- wp:group {{"layout":{{"type":"constrained"}}}} -->
    <div class="wp-block-group">
        <!-- wp:columns -->
        <div class="wp-block-columns">
            <!-- wp:column {{"width":"70%"}} -->
            <div class="wp-block-column" style="flex-basis:70%">
                <!-- wp:heading -->
                <h2>Analytical Overview</h2>
                <!-- /wp:heading -->
                {content}
            </div>
            <!-- /wp:column -->
            
            <!-- wp:column {{"width":"30%"}} -->
            <div class="wp-block-column" style="flex-basis:30%">
                <!-- wp:group {{"className":"analytical-sidebar"}} -->
                <div class="wp-block-group analytical-sidebar">
                    <!-- wp:heading {{"level":3}} -->
                    <h3>Key Metrics</h3>
                    <!-- /wp:heading -->
                    <!-- wp:table -->
                    <figure class="wp-block-table">
                        <table>
                            <tbody>
                                <tr><td><strong>Data Density</strong></td><td>High</td></tr>
                                <tr><td><strong>Analysis Depth</strong></td><td>Professional</td></tr>
                                <tr><td><strong>Word Count</strong></td><td>Optimized</td></tr>
                            </tbody>
                        </table>
                    </figure>
                    <!-- /wp:table -->
                </div>
                <!-- /wp:group -->
            </div>
            <!-- /wp:column -->
        </div>
        <!-- /wp:columns -->
    </div>
    <!-- /wp:group -->
    """        
def build_oceanwp_post(self, content_data: Dict[str, Any]) -> Dict[str, Any]:
    """Build OceanWP-compatible post"""
    from content_management.oceanwp_formatter import OceanWPFormatter
    
    formatter = OceanWPFormatter()
    
    # Format content for OceanWP
    formatted_content = formatter.format_post(
        content=content_data['content'],
        title=content_data['title'],
        categories=content_data.get('categories', ['Crypto'])
    )
    
    # Add Table of Contents
    toc_html, content_with_anchors = formatter.generate_table_of_contents(formatted_content)
    
    # Insert TOC after first paragraph
    final_content = formatted_content.replace(
        '</header>',
        f'</header>\n{toc_html}' if toc_html else '</header>'
    )
    
    return {
        'title': content_data['title'],
        'content': final_content,
        'excerpt': content_data.get('excerpt', ''),
        'categories': content_data.get('categories', ['Crypto']),
        'tags': content_data.get('tags', []),
        'meta_description': content_data.get('meta_description', ''),
        'featured_image': content_data.get('featured_image'),
        'oceanwp_compatible': True,
        'has_toc': bool(toc_html)
    }
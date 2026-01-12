"""
OceanWP Theme Formatter for Crypto AI Automator
Ensures compatibility with OceanWP post page design
"""

class OceanWPFormatter:
    """Format posts specifically for OceanWP theme"""
    
    OCEANWP_STRUCTURE = {
        'container_class': 'container',
        'content_class': 'oceanwp-content-wrap',
        'sidebar_layout': 'right-sidebar',
        'featured_image_size': 'full',
        'thumbnail_size': 'medium_large'
    }
    
    def format_post(self, content: str, title: str, categories: list = None) -> str:
        """Format content for OceanWP theme"""
        
        # OceanWP-specific structure
        oceanwp_content = f"""
        <!-- OceanWP Structured Content -->
        <div class="{self.OCEANWP_STRUCTURE['container_class']}">
            <div class="{self.OCEANWP_STRUCTURE['content_class']}">
                
                <!-- OceanWP Title Area -->
                <header class="entry-header clr">
                    <h1 class="single-post-title entry-title" itemprop="headline">{title}</h1>
                </header>
                
                <!-- OceanWP Content Area -->
                <div class="entry-content entry clr" itemprop="text">
                    {self._format_content_for_oceanwp(content)}
                </div>
                
                <!-- OceanWP Meta Area -->
                <footer class="entry-footer">
                    {self._generate_post_meta(categories)}
                </footer>
                
            </div>
        </div>
        """
        
        return oceanwp_content
    
    def _format_content_for_oceanwp(self, content: str) -> str:
        """Apply OceanWP-specific formatting"""
        
        # Add OceanWP CSS classes
        content = content.replace('<h2>', '<h2 class="oceanwp-h2">')
        content = content.replace('<h3>', '<h3 class="oceanwp-h3">')
        content = content.replace('<p>', '<p class="oceanwp-paragraph">')
        
        # Format tables for OceanWP
        content = content.replace('<table>', '<table class="oceanwp-table">')
        
        # Format lists for OceanWP
        content = content.replace('<ul>', '<ul class="oceanwp-ul">')
        content = content.replace('<ol>', '<ol class="oceanwp-ol">')
        
        return content
    
    def _generate_post_meta(self, categories: list = None) -> str:
        """Generate OceanWP-compatible post meta"""
        if not categories:
            categories = ['Crypto']
            
        meta = f"""
        <div class="post-categories">
            <span class="screen-reader-text">Categories</span>
            {" ".join([f'<a href="#" rel="category tag">{cat}</a>' for cat in categories])}
        </div>
        """
        
        return meta
    
    def generate_table_of_contents(self, content: str) -> str:
        """Generate OceanWP-compatible Table of Contents"""
        import re
        
        headings = re.findall(r'<h[2-3][^>]*>(.*?)</h[2-3]>', content)
        
        if not headings:
            return ""
        
        toc = """
        <!-- wp:group {"className":"oceanwp-toc-widget"} -->
        <div class="wp-block-group oceanwp-toc-widget">
            <div class="wp-block-group__inner-container">
                <h3>Table of Contents</h3>
                <nav class="table-of-contents">
                    <ul>
        """
        
        for i, heading in enumerate(headings, 1):
            clean_heading = re.sub(r'<[^>]+>', '', heading)
            anchor = f"section-{i}"
            toc += f'<li><a href="#{anchor}">{clean_heading}</a></li>'
        
        toc += """
                    </ul>
                </nav>
            </div>
        </div>
        <!-- /wp:group -->
        """
        
        # Add anchors to original content
        for i, heading in enumerate(headings, 1):
            anchor = f'id="section-{i}"'
            content = content.replace(f'>{heading}<', f' {anchor}>{heading}<', 1)
        
        return toc, content
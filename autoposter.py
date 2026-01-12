# autoposter.py - Main automation script
import requests
import json
import os
from datetime import datetime
from requests.auth import HTTPBasicAuth

class WordPressAutoPoster:
    def __init__(self):
        # Update: Added /wp-json to the URL
        self.wp_url = "https://cryptocoinventure.com/wp-json" 
        self.wp_username = "Admin"
        # Ensure there are no extra spaces in your password string
        self.wp_password = "CBInst786~@#$"
        
    def get_crypto_news(self):
        """Get simple crypto news for testing"""
        news_items = [
            {
                "title": "Bitcoin Analysis",
                "content": "Bitcoin shows strong support at $40,000 level...",
                "source": "Market Update"
            },
            {
                "title": "Ethereum Upgrade",
                "content": "Latest Ethereum upgrade improves transaction speeds...",
                "source": "Network News"
            }
        ]
        return news_items
    
    def format_post_content(self, news_items):
        """Format content for WordPress"""
        
        # Create HTML content for WordPress
        content = f"""
        <!-- wp:paragraph -->
        <p><strong>Weekly Crypto Market Update - {datetime.now().strftime('%B %d, %Y')}</strong></p>
        <!-- /wp:paragraph -->
        
        <!-- wp:paragraph -->
        <p>Here's your automated weekly cryptocurrency market analysis:</p>
        <!-- /wp:paragraph -->
        
        <!-- wp:heading -->
        <h2>Market Highlights</h2>
        <!-- /wp:heading -->
        """
        
        # Add each news item
        for i, item in enumerate(news_items[:3], 1):
            content += f"""
            <!-- wp:heading {{"level":3}} -->
            <h3>{i}. {item['title']}</h3>
            <!-- /wp:heading -->
            
            <!-- wp:paragraph -->
            <p>{item['content']}</p>
            <!-- /wp:paragraph -->
            """
        
        # Add conclusion
        content += f"""
        <!-- wp:heading -->
        <h2>Trading Strategy</h2>
        <!-- /wp:heading -->
        
        <!-- wp:paragraph -->
        <p>Based on current market conditions, consider:</p>
        <!-- /wp:paragraph -->
        
        <!-- wp:list -->
        <ul>
        <li>Dollar-cost averaging into major cryptocurrencies</li>
        <li>Setting stop-loss orders at key support levels</li>
        <li>Diversifying across different blockchain sectors</li>
        </ul>
        <!-- /wp:list -->
        
        <!-- wp:paragraph -->
        <p><em>This analysis was automatically generated. Always do your own research before making trading decisions.</em></p>
        <!-- /wp:paragraph -->
        
        <!-- wp:paragraph -->
        <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        <!-- /wp:paragraph -->
        """
        
        return content
    
    def get_or_create_tag(self, tag_name):
        """Get existing tag ID or create new tag if it doesn't exist"""
        try:
            # First, search for existing tag
            search_response = requests.get(
                f'{self.wp_url}/wp-json/wp/v2/tags',
                params={
                    'search': tag_name,
                    'per_page': 1
                },
                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                timeout=10
            )
            
            if search_response.status_code == 200:
                tags = search_response.json()
                if tags:
                    # Tag exists, return its ID
                    print(f"   Found existing tag: '{tag_name}' (ID: {tags[0]['id']})")
                    return tags[0]['id']
            
            # Try to create tag (but user might not have permission)
            try:
                tag_data = {
                    'name': tag_name,
                    'slug': tag_name.lower().replace(' ', '-')
                }
                
                create_response = requests.post(
                    f'{self.wp_url}/wp-json/wp/v2/tags',
                    json=tag_data,
                    auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                    headers={'Content-Type': 'application/json'},
                    timeout=10
                )
                
                if create_response.status_code == 201:
                    tag_info = create_response.json()
                    print(f"   Created new tag: '{tag_name}' (ID: {tag_info['id']})")
                    return tag_info['id']
                else:
                    print(f"   Note: Cannot create tag '{tag_name}' (Permission issue - will use existing tags only)")
                    return None
                    
            except Exception as create_error:
                print(f"   Note: Cannot create tag '{tag_name}' - {str(create_error)}")
                return None
                
        except Exception as e:
            print(f"   Error handling tag '{tag_name}': {str(e)}")
            return None
    
    def get_tag_ids(self, tag_names):
        """Convert tag names to tag IDs (skip if cannot create)"""
        tag_ids = []
        print("\n🏷️  Processing tags...")
        
        for tag_name in tag_names:
            tag_id = self.get_or_create_tag(tag_name)
            if tag_id:
                tag_ids.append(tag_id)
        
        print(f"   Using tag IDs: {tag_ids}")
        return tag_ids
    
    def create_post(self, title, content, status='draft'):
        """Create a post in WordPress"""
        
        # Define the tags we want to use
        tag_names = ['crypto', 'automated', 'trading', 'analysis']
        
        # Get tag IDs (this will use existing tags only if creation fails)
        tag_ids = self.get_tag_ids(tag_names)
        
        # Prepare post data
        post_data = {
            'title': title,
            'content': content,
            'status': status,  # 'draft', 'publish', or 'future'
            'categories': [1],  # 1 = Uncategorized
        }
        
        # Only add tags if we have tag IDs
        if tag_ids:
            post_data['tags'] = tag_ids
        
        try:
            print(f"\n📤 Creating post with data: { {k: v for k, v in post_data.items() if k != 'content'} }")
            
            response = requests.post(
                f'{self.wp_url}/wp-json/wp/v2/posts',
                json=post_data,
                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code == 201:
                post_info = response.json()
                print(f"✅ Post created successfully!")
                print(f"   Title: {post_info['title']['rendered']}")
                print(f"   Status: {post_info['status']}")
                print(f"   URL: {post_info['link']}")
                print(f"   Post ID: {post_info['id']}")
                return True
            else:
                print(f"❌ Failed to create post")
                print(f"   Status Code: {response.status_code}")
                print(f"   Error: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
            return False
    
    def test_connection(self):
        """Test WordPress REST API connection"""
        try:
            print("\n🔌 Testing WordPress connection...")
            response = requests.get(
                f'{self.wp_url}/wp-json/wp/v2',
                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                timeout=10
            )
            
            if response.status_code == 200:
                print("✅ WordPress REST API connection successful!")
                return True
            else:
                print(f"❌ Connection failed. Status: {response.status_code}")
                print(f"   Error: {response.text[:200]}")
                return False
                
        except Exception as e:
            print(f"❌ Connection error: {str(e)}")
            return False
    
    def check_user_permissions(self):
        """Check what permissions the user has"""
        try:
            print("\n👤 Checking user permissions...")
            
            # Test if user can create posts
            test_post_data = {
                'title': 'Test Permission Check',
                'content': 'Testing user permissions...',
                'status': 'draft'
            }
            
            response = requests.post(
                f'{self.wp_url}/wp-json/wp/v2/posts',
                json=test_post_data,
                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 201:
                post_id = response.json()['id']
                print(f"✅ User can create posts (created test post ID: {post_id})")
                
                # Clean up test post
                requests.delete(
                    f'{self.wp_url}/wp-json/wp/v2/posts/{post_id}',
                    auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                    timeout=5
                )
                return True
            elif response.status_code == 401:
                print("❌ User cannot create posts - permission denied")
                print("   Error: The user account 'AutoPostBot' needs 'Author' or 'Editor' role")
                return False
            else:
                print(f"❌ Permission check failed. Status: {response.status_code}")
                print(f"   Error: {response.text[:200]}")
                return False
                
        except Exception as e:
            print(f"❌ Permission check error: {str(e)}")
            return False
    
    def run(self):
        """Main function to run the automation"""
        print("=" * 50)
        print(f"WordPress Auto-Poster - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print("=" * 50)
        
        # Test connection first
        if not self.test_connection():
            print("\n⚠️  Cannot proceed without valid connection")
            return False
        
        # Check user permissions
        if not self.check_user_permissions():
            print("\n⚠️  User doesn't have permission to create posts")
            print("\n🔧 Solutions:")
            print("   1. Go to WordPress Dashboard → Users")
            print("   2. Edit 'AutoPostBot' user")
            print("   3. Change Role to 'Author' or 'Editor'")
            print("   4. Regenerate Application Password if needed")
            return False
        
        # 1. Get news/content
        print("\n📰 Collecting crypto news...")
        news_items = self.get_crypto_news()
        print(f"   Found {len(news_items)} news items")
        
        # 2. Format content
        print("\n📝 Formatting post content...")
        title = f"Weekly Crypto Analysis {datetime.now().strftime('%B %d')}"
        content = self.format_post_content(news_items)
        
        # 3. Create post (as draft first for testing)
        print("\n🚀 Publishing to WordPress...")
        success = self.create_post(title, content, status='draft')  # Change to 'publish' when ready
        
        if success:
            print("\n🎉 Automation completed successfully!")
        else:
            print("\n⚠️  Automation completed with errors")
        
        return success

# Run the script
if __name__ == "__main__":
    poster = WordPressAutoPoster()
    poster.run()
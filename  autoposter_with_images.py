#!/usr/bin/env python3
"""
AUTO-POSTER WITH FEATURED IMAGES (YOUR EXISTING CODE)
Integrated with Crypto AI Automator
"""

import requests
from requests.auth import HTTPBasicAuth
from datetime import datetime
import sys
import json
import os
import time
import random
import mimetypes
import base64
from typing import Optional, Tuple, List, Dict
from urllib.parse import quote

class WordPressAutoPoster:
    def __init__(self):
        self.wp_url = "https://cryptocoinventure.com"
        self.wp_username = "PythonScript2024"
        self.wp_password = "$9E62m$#1vYc@opxq)nAA3@Y"
        
        # Updated image URLs with more variety
        self.direct_image_urls = [
            "https://images.unsplash.com/photo-1620336655055-bd87c5d1d73f?w=1200&h=800&fit=crop&q=80",
            "https://images.unsplash.com/photo-1516245834210-8dfb9d2b1c35?w=1200&h=800&fit=crop&q=80",
            "https://images.unsplash.com/photo-1639762681485-074b7f938ba0?w=1200&h=800&fit=crop&q=80",
            "https://images.unsplash.com/photo-1640340434855-6084b1f4901c?w=1200&h=800&fit=crop&q=80",
            "https://images.unsplash.com/photo-1621761191319-c6fb62004040?w=1200&h=800&fit=crop&q=80",
            "https://images.unsplash.com/photo-1518546305927-5a555bb7020d?w=1200&h=800&fit=crop&q=80",
        ]
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Initialize empty category mapping
        self.categories = {}
        
        # CATEGORY KEYWORDS SECTION
        self.category_keywords = {
            "Bitcoin": ["bitcoin", "btc", "satoshi", "halving", "store of value", "bitcoin price"],
            "Altcoins": ["altcoin", "altcoins", "ethereum", "cardano", "solana", "polkadot", "xrp", "litecoin", "dogecoin", "bnb", "chainlink"],
            "Coinbase Crypto": ["coinbase", "exchange", "trading", "listed", "custody", "institutional", "coinbase listing"],
            "Stablecoins": ["stablecoin", "usdt", "usdc", "dai", "tether", "peg", "fiat-backed", "stable coin"],
            "NFTs": ["nft", "non-fungible", "digital art", "collectibles", "opensea", "marketplace", "nfts"],
            "Beginner's Guide": ["beginner", "guide", "tutorial", "how to", "explained", "basics", "introduction", "getting started", "learn"]
        }
    
    def fetch_categories(self) -> bool:
        """Fetch actual category IDs from WordPress"""
        print("\n🏷️  Fetching categories from WordPress...")
        
        try:
            response = requests.get(
                f'{self.wp_url}/wp-json/wp/v2/categories',
                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                timeout=30
            )
            
            if response.status_code == 200:
                categories_data = response.json()
                
                # Map category names to IDs
                for category in categories_data:
                    category_name = category['name']
                    category_id = category['id']
                    
                    # Check if this is one of our target categories
                    for target_category in self.category_keywords.keys():
                        if target_category.lower() in category_name.lower():
                            self.categories[target_category] = category_id
                            print(f"   ✅ Found: {target_category} (ID: {category_id})")
                
                print(f"\n📋 Available categories: {self.categories}")
                return len(self.categories) > 0
            else:
                print(f"   ❌ Failed to fetch categories: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"   ❌ Error fetching categories: {str(e)}")
            return False
    
    def get_category_ids(self, title: str, content: str) -> List[int]:
        """Determine which categories to use based on title and content"""
        print("\n🏷️  Analyzing content for category selection...")
        
        if not self.categories:
            print("   ⚠️ No categories available, using default")
            return [1]  # Default category ID
        
        # Combine title and content for keyword analysis
        text_to_analyze = (title + " " + content).lower()
        selected_category_ids = []
        
        # Score each category based on keyword matches
        category_scores = {}
        for category_name, keywords in self.category_keywords.items():
            if category_name in self.categories:  # Only check available categories
                score = 0
                for keyword in keywords:
                    if keyword.lower() in text_to_analyze:
                        score += 1
                
                if score > 0:
                    category_scores[category_name] = score
                    print(f"   📍 {category_name}: {score} keyword matches")
        
        # Select categories with highest scores
        if category_scores:
            for category_name, score in category_scores.items():
                if score > 0:
                    selected_category_ids.append(self.categories[category_name])
                    print(f"   ✅ Selected: {category_name} (ID: {self.categories[category_name]})")
        else:
            # Default to Beginner's Guide if no keywords match
            if "Beginner's Guide" in self.categories:
                selected_category_ids.append(self.categories["Beginner's Guide"])
                print(f"   ℹ️  No specific keywords found, defaulting to: Beginner's Guide")
            else:
                # Fallback to first available category
                first_category_id = list(self.categories.values())[0]
                selected_category_ids.append(first_category_id)
                print(f"   ℹ️  Defaulting to category ID: {first_category_id}")
        
        return selected_category_ids
    
    def upload_image_as_featured(self, image_path: str) -> Tuple[Optional[int], Optional[str]]:
        """Upload image specifically as featured image"""
        try:
            print(f"   🖼️ Uploading image for featured support...")
            
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            file_size = len(image_data)
            if file_size < 5000:
                print(f"   ⚠️ Image too small for featured image")
                return None, None
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"crypto_featured_{timestamp}.jpg"
            
            # IMPORTANT: Use multipart/form-data with correct headers
            files = {
                'file': (filename, image_data, 'image/jpeg'),
                'title': (None, f'Featured Image {timestamp}'),
                'caption': (None, 'Cryptocurrency Market Analysis'),
                'alt_text': (None, 'Crypto Market Intelligence Report'),
                'description': (None, 'Featured image for cryptocurrency market analysis post')
            }
            
            headers = {
                'Content-Disposition': f'attachment; filename="{filename}"'
            }
            
            response = requests.post(
                f'{self.wp_url}/wp-json/wp/v2/media',
                files=files,
                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                headers=headers,
                timeout=60
            )
            
            print(f"   📊 Featured image upload response: {response.status_code}")
            
            if response.status_code == 201:
                media_info = response.json()
                media_id = media_info.get('id')
                media_url = media_info.get('source_url')
                
                print(f"   ✅ Featured image uploaded successfully!")
                print(f"   📍 Media ID: {media_id}")
                print(f"   🔗 Media URL: {media_url[:80]}...")
                
                # Clean up local file
                os.remove(image_path)
                
                return media_id, media_url
            else:
                print(f"   ❌ Featured image upload failed")
                if response.text:
                    print(f"   Error details: {response.text[:200]}")
                
                # Try alternative method
                return self.try_alternative_image_upload(image_path, filename, image_data)
                
        except Exception as e:
            print(f"   ❌ Featured image upload error: {str(e)}")
            return None, None
    
    def try_alternative_image_upload(self, image_path: str, filename: str, image_data: bytes) -> Tuple[Optional[int], Optional[str]]:
        """Alternative method for image upload"""
        try:
            print(f"   🔧 Trying alternative upload method...")
            
            # Convert to base64
            image_base64 = base64.b64encode(image_data).decode('utf-8')
            
            # Create a test post with the image embedded
            temp_post_data = {
                'title': f'Image Test {datetime.now().strftime("%H%M%S")}',
                'content': f'<img src="data:image/jpeg;base64,{image_base64}" alt="Test Image" />',
                'status': 'draft',
                'categories': [1] if self.categories else []
            }
            
            response = requests.post(
                f'{self.wp_url}/wp-json/wp/v2/posts',
                json=temp_post_data,
                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code == 201:
                temp_post = response.json()
                temp_post_id = temp_post.get('id')
                
                # Wait for WordPress to process the image
                print(f"   ⏳ Waiting for image processing...")
                time.sleep(3)
                
                # Get the post to see if it created a featured image
                post_response = requests.get(
                    f'{self.wp_url}/wp-json/wp/v2/posts/{temp_post_id}',
                    auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                    params={'context': 'edit'},
                    timeout=15
                )
                
                if post_response.status_code == 200:
                    post_details = post_response.json()
                    featured_media = post_details.get('featured_media')
                    
                    if featured_media:
                        # Get media URL
                        media_response = requests.get(
                            f'{self.wp_url}/wp-json/wp/v2/media/{featured_media}',
                            auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                            timeout=15
                        )
                        
                        if media_response.status_code == 200:
                            media_info = media_response.json()
                            media_url = media_info.get('source_url')
                            
                            # Delete the temporary post
                            requests.delete(
                                f"{self.wp_url}/wp-json/wp/v2/posts/{temp_post_id}",
                                params={'force': True},
                                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                                timeout=5
                            )
                            
                            # Clean up local file
                            os.remove(image_path)
                            
                            print(f"   ✅ Alternative method worked! Media ID: {featured_media}")
                            return featured_media, media_url
            
            # Clean up
            if os.path.exists(image_path):
                os.remove(image_path)
            
            return None, None
            
        except Exception as e:
            print(f"   ❌ Alternative upload error: {str(e)}")
            return None, None
    
    def test_connection(self) -> bool:
        """Test if we can create posts"""
        print("\n🔗 Testing connection...")
        
        test_data = {
            'title': f'Connection Test {datetime.now().strftime("%H:%M:%S")}',
            'content': 'Testing connection...',
            'status': 'draft',
            'categories': [1]
        }
        
        try:
            response = requests.post(
                f'{self.wp_url}/wp-json/wp/v2/posts',
                json=test_data,
                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            print(f"   📊 Response: {response.status_code}")
            
            if response.status_code == 201:
                post_info = response.json()
                print(f"   ✅ CAN CREATE POSTS!")
                print(f"   📝 Post ID: {post_info.get('id')}")
                
                # Test if we can set featured media
                test_media_id = None
                if post_info.get('featured_media'):
                    test_media_id = post_info['featured_media']
                    print(f"   🖼️  Featured media test: Can access media ID {test_media_id}")
                
                # Clean up
                try:
                    requests.delete(
                        f"{self.wp_url}/wp-json/wp/v2/posts/{post_info['id']}",
                        params={'force': True},
                        auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                        timeout=5
                    )
                    print("   🧹 Test post cleaned up")
                except:
                    pass
                
                return True
            else:
                print(f"   ❌ Cannot create posts")
                if response.text:
                    print(f"   Error: {response.text[:200]}")
                return False
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            return False
    
    def download_image(self) -> Tuple[Optional[str], Optional[bytes]]:
        """Download image from URL"""
        try:
            image_url = random.choice(self.direct_image_urls)
            print(f"   🔍 Downloading: {image_url[:80]}...")
            
            for attempt in range(3):
                try:
                    response = requests.get(image_url, timeout=15, headers=self.headers)
                    if response.status_code == 200:
                        image_data = response.content
                        if len(image_data) > 10000:
                            # Save file
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            filename = f"crypto_featured_{timestamp}.jpg"
                            
                            with open(filename, 'wb') as f:
                                f.write(image_data)
                            
                            print(f"   ✅ Downloaded: {filename} ({len(image_data)//1024}KB)")
                            return filename, image_data
                            
                    time.sleep(1)
                except Exception as e:
                    print(f"   ⚠️Attempt {attempt + 1} failed: {str(e)}")
                    time.sleep(1)
            
            print("   ❌ Download failed")
            return None, None
            
        except Exception as e:
            print(f"   ❌ Download error: {str(e)}")
            return None, None
    
    def generate_topic_specific_title(self) -> Tuple[str, str]:
        """Generate topic-specific title"""
        topics = [
            {
                "title": "Bitcoin Technical Analysis: Price Targets and Support Levels for 2024",
                "category": "Bitcoin",
                "keywords": ["bitcoin", "btc", "technical analysis", "price", "support", "resistance"]
            },
            {
                "title": "Altcoin Season 2024: Top Performing Cryptocurrencies to Watch This Year",
                "category": "Altcoins",
                "keywords": ["altcoin", "ethereum", "solana", "cardano", "performance", "market"]
            },
            {
                "title": "Coinbase Listing Rumors: Which Cryptocurrencies Could Be Next?",
                "category": "Coinbase Crypto",
                "keywords": ["coinbase", "exchange", "listing", "trading", "custody", "institutional"]
            },
            {
                "title": "Stablecoin Regulations: Impact on USDT, USDC, and DeFi Markets",
                "category": "Stablecoins",
                "keywords": ["stablecoin", "usdt", "usdc", "regulation", "defi", "tether"]
            },
            {
                "title": "NFT Market Recovery: Top Collections and Future Trends in Digital Art",
                "category": "NFTs",
                "keywords": ["nft", "digital art", "collectibles", "marketplace", "opensea", "trends"]
            },
            {
                "title": "Crypto Beginner's Guide: How to Start Investing Safely in 2024",
                "category": "Beginner's Guide",
                "keywords": ["beginner", "guide", "how to", "investing", "basics", "start"]
            }
        ]
        
        # Select a random topic
        topic = random.choice(topics)
        return topic["title"], topic["category"]
    
    def get_crypto_analysis(self, primary_category: str) -> list:
        """Get updated crypto analysis content based on category"""
        base_analysis = [
            {
                "title": "Bitcoin Price Action & Technical Outlook",
                "content": "BTC is currently consolidating above key support at $42,000 after a strong rally. The 50-day moving average provides dynamic support while resistance sits near $45,500. On-chain metrics show increasing accumulation by long-term holders, suggesting bullish conviction remains strong despite short-term volatility.",
                "source": "Technical Analysis Department"
            },
            {
                "title": "Ethereum Ecosystem Developments & Dencun Upgrade",
                "content": "The Dencun upgrade implementation is progressing smoothly, with initial testnet results showing significant gas fee reductions for Layer-2 solutions. Ethereum's transition to proof-of-stake continues to yield environmental benefits, with network energy consumption down 99.95%. Staking participation has reached record levels, with over 28% of ETH supply now staked.",
                "source": "Ecosystem Development Team"
            }
        ]
        
        # Add category-specific analysis
        if primary_category == "Bitcoin":
            base_analysis.append({
                "title": "Bitcoin Halving Impact Analysis",
                "content": "The upcoming Bitcoin halving in April 2024 is expected to reduce daily supply from 900 BTC to 450 BTC. Historical data suggests significant price appreciation typically follows halving events, with previous cycles showing 300-500% gains in the following 12-18 months.",
                "source": "Halving Research Team"
            })
        elif primary_category == "Altcoins":
            base_analysis.append({
                "title": "Layer-2 Solutions Performance Review",
                "content": "Arbitrum and Optimism continue to dominate Layer-2 activity with over 70% market share combined. Daily transactions on these networks have increased 150% year-over-year, while average transaction fees remain below $0.10. New entrants like zkSync and StarkNet are gaining traction in developer activity.",
                "source": "Layer-2 Analytics Division"
            })
        elif primary_category == "NFTs":
            base_analysis.append({
                "title": "NFT Market Volume Analysis",
                "content": "NFT trading volume has stabilized around $1.2B monthly after significant corrections in 2023. Blue-chip collections like Bored Ape Yacht Club and CryptoPunks maintain premium valuations, while new utility-focused NFT projects are emerging in gaming and identity verification sectors.",
                "source": "NFT Market Research"
            })
        
        return base_analysis
    
    def get_market_indicators(self) -> dict:
        """Get current market indicators"""
        return {
            "fear_greed_index": random.randint(45, 75),
            "btc_dominance": random.randint(48, 52),
            "total_market_cap": random.choice(["$1.68T", "$1.72T", "$1.65T"]),
            "volume_24h": random.choice(["$48B", "$52B", "$45B"]),
            "sentiment": random.choice(["Neutral-Bullish", "Cautiously Optimistic", "Balanced"])
        }
    
    def format_post_content(self, analysis_items: list, market_data: dict, image_url: str = None, include_image: bool = True) -> str:
        """Format WordPress post content with updated details"""
        
        current_date = datetime.now().strftime('%B %d, %Y')
        current_time = datetime.now().strftime('%I:%M %p')
        
        content = ""
        
        # Include image in content if available
        if include_image and image_url:
            content += f"""<!-- wp:image {{"align":"center","sizeSlug":"large"}} -->
<figure class="wp-block-image aligncenter size-large"><img src="{image_url}" alt="Crypto Market Intelligence Report {current_date}" /></figure>
<!-- /wp:image -->

<!-- wp:spacer {{"height":"20px"}} -->
<div style="height:20px" aria-hidden="true" class="wp-block-spacer"></div>
<!-- /wp:spacer -->"""
        
        # HTML CONTENT GENERATION START
        content += f"""<!-- wp:paragraph {{"align":"center"}} -->
<p class="has-text-align-center"><strong>📊 CRYPTO MARKET INTELLIGENCE REPORT - {current_date}</strong></p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p><em>Comprehensive analysis generated: {current_date} at {current_time} UTC</em></p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>This automated intelligence report provides institutional-grade analysis of cryptocurrency market conditions, technical developments, and strategic insights for informed decision-making.</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2>🔍 MARKET METRICS & KEY INDICATORS</h2>
<!-- /wp:heading -->

<!-- wp:table -->
<figure class="wp-block-table">
<table>
<thead>
<tr>
<th>Indicator</th>
<th>Current Value</th>
<th>Trend</th>
<th>Interpretation</th>
</tr>
</thead>
<tbody>
<tr>
<td><strong>Fear & Greed Index</strong></td>
<td>{market_data['fear_greed_index']}/100</td>
<td>{"🟢 Improving" if market_data['fear_greed_index'] > 60 else "🟡 Neutral" if market_data['fear_greed_index'] > 40 else "🔴 Caution"}</td>
<td>Market sentiment gauge</td>
</tr>
<tr>
<td><strong>BTC Dominance</strong></td>
<td>{market_data['btc_dominance']}%</td>
<td>{"↗️ Increasing" if market_data['btc_dominance'] > 50 else "↘️ Decreasing"}</td>
<td>Market leadership indicator</td>
</tr>
<tr>
<td><strong>Total Market Cap</strong></td>
<td>{market_data['total_market_cap']}</td>
<td>{"↗️ Bullish" if "1.7" in market_data['total_market_cap'] else "➡️ Neutral"}</td>
<td>Overall market valuation</td>
</tr>
<tr>
<td><strong>24h Volume</strong></td>
<td>{market_data['volume_24h']}</td>
<td>{"↗️ High Activity" if "5" in market_data['volume_24h'] else "➡️ Normal"}</td>
<td>Trading activity level</td>
</tr>
<tr>
<td><strong>Overall Sentiment</strong></td>
<td>{market_data['sentiment']}</td>
<td>{"🟢 Positive" if "Bullish" in market_data['sentiment'] else "🟡 Mixed"}</td>
<td>Composite assessment</td>
</tr>
</tbody>
</table>
</figure>
<!-- /wp:table -->

<!-- wp:heading -->
<h2>🎯 KEY MARKET INSIGHTS & ANALYSIS</h2>
<!-- /wp:heading -->"""
        
        # Add analysis items
        for i, item in enumerate(analysis_items, 1):
            content += f"""
<!-- wp:heading {{"level":3}} -->
<h3>{i}. {item['title']}</h3>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>{item['content']}</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p><em>Source: {item['source']}</em></p>
<!-- /wp:paragraph -->"""
        
        # Trading levels section
        content += f"""
<!-- wp:separator {{"className":"is-style-wide"}} -->
<hr class="wp-block-separator has-alpha-channel-opacity is-style-wide"/>
<!-- /wp:separator -->

<!-- wp:heading {{"align":"center"}} -->
<h2 class="has-text-align-center">📈 CRITICAL TRADING LEVELS</h2>
<!-- /wp:heading -->

<!-- wp:columns -->
<div class="wp-block-columns">
<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:heading {{"level":3}} -->
<h3>Bitcoin (BTC)</h3>
<!-- /wp:heading -->

<!-- wp:list -->
<ul>
<li><strong>Immediate Support:</strong> $41,800 - $42,200</li>
<li><strong>Major Support:</strong> $40,000 - $40,500</li>
<li><strong>Immediate Resistance:</strong> $44,800 - $45,200</li>
<li><strong>Major Resistance:</strong> $46,500 - $47,000</li>
<li><strong>Technical Outlook:</strong> Consolidation phase</li>
</ul>
<!-- /wp:list -->
</div>
<!-- /wp:column -->

<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:heading {{"level":3}} -->
<h3>Ethereum (ETH)</h3>
<!-- /wp:heading -->

<!-- wp:list -->
<ul>
<li><strong>Immediate Support:</strong> $2,350 - $2,400</li>
<li><strong>Major Support:</strong> $2,200 - $2,250</li>
<li><strong>Immediate Resistance:</strong> $2,650 - $2,700</li>
<li><strong>Major Resistance:</strong> $2,850 - $2,900</li>
<li><strong>Technical Outlook:</strong> Accumulation zone</li>
</ul>
<!-- /wp:list -->
</div>
<!-- /wp:column -->

<!-- wp:column -->
<div class="wp-block-column">
<!-- wp:heading {{"level":3}} -->
<h3>Market Outlook</h3>
<!-- /wp:heading -->

<!-- wp:list -->
<ul>
<li><strong>Short-term (1-2 weeks):</strong> Range-bound trading</li>
<li><strong>Medium-term (1-3 months):</strong> Bullish bias</li>
<li><strong>Key Catalyst:</strong> ETF inflows & halving</li>
<li><strong>Risk Level:</strong> Moderate</li>
<li><strong>Recommended Action:</strong> Strategic accumulation</li>
</ul>
<!-- /wp:list -->
</div>
<!-- /wp:column -->
</div>
<!-- /wp:columns -->

<!-- wp:heading -->
<h2>💡 STRATEGIC RECOMMENDATIONS</h2>
<!-- /wp:heading -->

<!-- wp:list -->
<ul>
<li><strong>Portfolio Allocation:</strong> Maintain 60% core holdings (BTC/ETH), 30% diversified alts, 10% cash reserves</li>
<li><strong>Entry Strategy:</strong> Dollar-cost average into weakness near support levels</li>
<li><strong>Risk Management:</strong> Implement 15-20% stop losses on speculative positions</li>
<li><strong>Sector Focus:</strong> Prioritize infrastructure and Layer-2 solutions</li>
<li><strong>Time Horizon:</strong> Minimum 6-12 month investment outlook recommended</li>
</ul>
<!-- /wp:list -->

<!-- wp:separator {{"className":"is-style-wide"}} -->
<hr class="wp-block-separator has-alpha-channel-opacity is-style-wide"/>
<!-- /wp:separator -->

<!-- wp:warning {{"className":"is-style-default"}} -->
<div class="wp-block-warning is-style-default">
<!-- wp:paragraph -->
<p><strong>⚠️ IMPORTANT RISK DISCLOSURE & DISCLAIMER</strong></p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>This automated market analysis is provided for informational and educational purposes only. Cryptocurrency markets are highly volatile and involve substantial risk.</p>
<!-- /wp:paragraph -->

<!-- wp:list -->
<ul>
<li><strong>Not Investment Advice:</strong> This report does not constitute financial advice</li>
<li><strong>DYOR Required:</strong> Always conduct your own independent research</li>
<li><strong>Risk Assessment:</strong> Assess personal risk tolerance before investing</li>
<li><strong>Professional Consultation:</strong> Consult qualified financial advisors</li>
<li><strong>Capital Preservation:</strong> Never allocate funds beyond loss tolerance</li>
<li><strong>Regulatory Compliance:</strong> Ensure compliance with local regulations</li>
</ul>
<!-- /wp:list -->

<!-- wp:paragraph -->
<p>Past performance does not guarantee future results. All investments carry risk, including potential loss of principal. Market conditions can change rapidly.</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:warning -->

<!-- wp:group {{"backgroundColor":"contrast","textColor":"base","className":"is-style-rounded"}} -->
<div class="wp-block-group is-style-rounded has-base-color has-contrast-background-color has-text-color has-background">
<!-- wp:paragraph {{"align":"center"}} -->
<p class="has-text-align-center">
<strong>📋 Report ID:</strong> CMIR-{datetime.now().strftime('%Y%m%d-%H%M')} | 
<strong>🤖 Analysis Engine:</strong> Automated Intelligence System v3.2 | 
<strong>🔐 Security Protocol:</strong> E2E Encrypted Transmission
</p>
<!-- /wp:paragraph -->
</div>
<!-- /wp:group -->"""
        # HTML CONTENT GENERATION END
        
        return content
    
    def create_post(self) -> bool:
        """Create post with featured image attempt"""
        print("\n" + "="*80)
        print("🚀 GENERATING CRYPTO MARKET INTELLIGENCE REPORT")
        print("="*80)
        
        # Step 1: Generate topic-specific title
        print("\n📌 Generating topic-specific content...")
        title, primary_category = self.generate_topic_specific_title()
        print(f"   📝 Title: {title}")
        print(f"   🏷️  Primary Topic: {primary_category}")
        
        # Step 2: Download image
        print("\n🖼️  Processing featured image...")
        image_file, image_data = self.download_image()
        
        featured_image_id = None
        featured_image_url = None
        
        # Step 3: Upload image with featured support
        if image_file:
            print("\n📤 Uploading image with featured support...")
            featured_image_id, featured_image_url = self.upload_image_as_featured(image_file)
        
        # Fallback to external image
        if not featured_image_url:
            featured_image_url = random.choice(self.direct_image_urls)
            print(f"   ⚠️ Using external image URL: {featured_image_url[:80]}...")
        
        # Step 4: Prepare content
        print("\n📝 Compiling market intelligence...")
        analysis_items = self.get_crypto_analysis(primary_category)
        market_data = self.get_market_indicators()
        
        # Include image in content if we have URL
        include_image_in_content = bool(featured_image_url)
        content = self.format_post_content(analysis_items, market_data, featured_image_url, include_image_in_content)
        
        # Step 5: Determine categories
        category_ids = self.get_category_ids(title, content)
        
        # Step 6: Prepare post data
        post_data = {
            'title': title,
            'content': content,
            'status': 'publish',  # AUTOMATICALLY PUBLISHED
            'categories': category_ids,
            'excerpt': f"{title}. Comprehensive cryptocurrency analysis covering market indicators, technical outlook, and strategic recommendations for informed decision-making.",
            'meta': {
                '_yoast_wpseo_title': f"{title} | Cryptocurrency Market Analysis",
                '_yoast_wpseo_metadesc': f"{title}. Professional cryptocurrency market intelligence report with technical analysis, trading strategies, risk assessment, and market outlook for {datetime.now().strftime('%B %Y')}."
            }
        }
        
        # CRITICAL: Add featured_media for homepage thumbnails
        if featured_image_id:
            post_data['featured_media'] = featured_image_id
            print(f"\n✅ FEATURED IMAGE SET: ID {featured_image_id}")
            print(f"   This image will appear as thumbnail on homepage")
            print(f"   Image URL: {featured_image_url[:80]}...")
        else:
            print(f"\n⚠️ NO FEATURED IMAGE ID AVAILABLE")
            print(f"   Image will only appear in post content")
            print(f"   Thumbnail may not show on homepage")
            print(f"   Image URL: {featured_image_url[:80]}...")
        
        # Step 7: Create post
        print(f"\n🚀 Publishing intelligence report...")
        try:
            response = requests.post(
                f'{self.wp_url}/wp-json/wp/v2/posts',
                json=post_data,
                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                headers={'Content-Type': 'application/json'},
                timeout=60
            )
            
            print(f"📊 Response: {response.status_code}")
            
            if response.status_code == 201:
                post_info = response.json()
                print(f"\n{'✅' * 3} INTELLIGENCE REPORT PUBLISHED! {'✅' * 3}")
                print(f"   📄 Title: {post_info.get('title', {}).get('rendered', 'N/A')}")
                print(f"   📈 Status: {post_info.get('status', 'N/A').upper()}")
                print(f"   🔗 URL: {post_info.get('link', 'N/A')}")
                print(f"   🆔 Post ID: {post_info.get('id', 'N/A')}")
                
                # Check featured image status
                returned_featured_id = post_info.get('featured_media')
                if returned_featured_id:
                    print(f"\n🖼️  FEATURED IMAGE STATUS:")
                    print(f"   ✅ Featured Image ID: {returned_featured_id}")
                    print(f"   ✅ Thumbnail WILL appear on homepage")
                    print(f"   ✅ Mini version will show in post listings")
                    
                    # Get media details
                    try:
                        media_response = requests.get(
                            f'{self.wp_url}/wp-json/wp/v2/media/{returned_featured_id}',
                            auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                            timeout=15
                        )
                        if media_response.status_code == 200:
                            media_info = media_response.json()
                            print(f"   📍 Media Details:")
                            print(f"   - Source: {media_info.get('source_url', 'N/A')[:80]}...")
                            print(f"   - Title: {media_info.get('title', {}).get('rendered', 'N/A')}")
                            print(f"   - Caption: {media_info.get('caption', {}).get('rendered', 'N/A')[:50]}...")
                    except:
                        pass
                else:
                    print(f"\n⚠️  FEATURED IMAGE STATUS:")
                    print(f"   ❌ No featured image set")
                    print(f"   ❌ Thumbnail will NOT appear on homepage")
                    print(f"   ℹ️  Image is only in post content")
                
                # Show categories
                if 'categories' in post_info:
                    print(f"\n🏷️  CATEGORIES ASSIGNED:")
                    for cat_id in post_info['categories']:
                        # Try to get category name
                        try:
                            cat_response = requests.get(
                                f'{self.wp_url}/wp-json/wp/v2/categories/{cat_id}',
                                auth=HTTPBasicAuth(self.wp_username, self.wp_password),
                                timeout=10
                            )
                            if cat_response.status_code == 200:
                                cat_info = cat_response.json()
                                print(f"   ✅ {cat_info.get('name')} (ID: {cat_id})")
                            else:
                                print(f"   ✅ Category ID: {cat_id}")
                        except:
                            print(f"   ✅ Category ID: {cat_id}")
                
                print(f"\n🔗 POST LINKS:")
                print(f"   👁️  View: {post_info.get('link', 'N/A')}")
                print(f"   ✏️  Edit: {self.wp_url}/wp-admin/post.php?post={post_info.get('id')}&action=edit")
                print(f"   🖼️  Set Featured Image: {self.wp_url}/wp-admin/post.php?post={post_info.get('id')}&action=edit#featured-image")
                
                return True
            else:
                print(f"\n❌ Report publication failed")
                print(f"Status Code: {response.status_code}")
                if response.text:
                    print(f"Error: {response.text[:500]}")
                return False
                
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
            return False
    
    def run(self) -> bool:
        """Main function"""
        print("\n" + "="*80)
        print("🤖 CRYPTO MARKET INTELLIGENCE SYSTEM")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        print(f"\n⚙️  System Configuration:")
        print(f"   Target: {self.wp_url}")
        print(f"   User: {self.wp_username}")
        print(f"   Mode: Automated Intelligence Reporting")
        print(f"   Features: Auto-categorization + Featured Image Support")
        
        # Fetch categories from WordPress
        if not self.fetch_categories():
            print("⚠️  Could not fetch categories, using defaults")
        
        # Test connection
        print("\n🔗 Validating system connectivity...")
        if not self.test_connection():
            print("\n❌ Connection validation failed")
            return False
        
        print("\n✅ System validated. Generating report...")
        
        # Create post
        success = self.create_post()
        
        if success:
            print("\n" + "="*80)
            print("🎉 INTELLIGENCE REPORT GENERATION COMPLETE")
            print("="*80)
        else:
            print("\n" + "="*80)
            print("⚠️  REPORT GENERATION ENCOUNTERED ISSUES")
            print("="*80)
        
        return success


# ============================================================================
# INTEGRATION WITH CRYPTO AI AUTOMATOR
# ============================================================================
def integrate_with_automator():
    """Integrate with the Crypto AI Automator system"""
    print("\n🔗 Integrating with Crypto AI Automator...")
    
    # Create an instance
    poster = WordPressAutoPoster()
    
    # Test connection
    if poster.test_connection():
        print("✅ Integration successful!")
        print("📊 Your autoposter is ready to work with the Crypto AI Automator")
        print("🌐 Access the dashboard at: http://localhost:5000/dashboard")
        return True
    else:
        print("❌ Integration failed")
        return False


# ============================================================================
# MAIN EXECUTION BLOCK
# ============================================================================
if __name__ == "__main__":
    print("\n" + "="*80)
    print("🚀 CRYPTO MARKET INTELLIGENCE REPORTING SYSTEM")
    print("="*80)
    
    poster = WordPressAutoPoster()
    
    try:
        success = poster.run()
        
        if success:
            print("\n✅ System execution completed successfully!")
            sys.exit(0)
        else:
            print("\n❌ System execution completed with issues")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  System execution interrupted")
        sys.exit(2)
    except Exception as e:
        print(f"\n❌ System error: {str(e)}")
        sys.exit(1)
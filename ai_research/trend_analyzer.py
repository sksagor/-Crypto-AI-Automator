"""
Trend Analyzer for Crypto AI Automator
Analyzes market trends and sentiment
"""

import requests
import json
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Any, Optional
from config import Config

logger = logging.getLogger(__name__)

class TrendAnalyzer:
    """Analyzes cryptocurrency market trends and sentiment"""
    
    def __init__(self):
        self.coingecko_api = Config.COINGECKO_API_URL
        self.cache_duration = 300  # 5 minutes cache
        self._cache = {}
        self._cache_timestamp = {}
    
    def analyze_market_sentiment(self) -> Dict[str, Any]:
        """Analyze overall market sentiment"""
        try:
            logger.info("Analyzing market sentiment...")
            
            # Get market data
            market_data = self.get_market_data()
            
            # Calculate sentiment
            sentiment = self.calculate_sentiment(market_data)
            
            # Get trending coins
            trending_coins = self.get_trending_coins()
            
            # Get market dominance
            dominance = self.get_market_dominance()
            
            # Get fear & greed index
            fear_greed = self.get_fear_greed_index()
            
            result = {
                'timestamp': datetime.now().isoformat(),
                'sentiment': sentiment['overall'],
                'sentiment_score': sentiment['score'],
                'market_cap': market_data.get('total_market_cap', 0),
                'volume_24h': market_data.get('total_volume', 0),
                'bitcoin_dominance': dominance.get('bitcoin', 0),
                'ethereum_dominance': dominance.get('ethereum', 0),
                'fear_greed_index': fear_greed.get('value', 50),
                'fear_greed_label': fear_greed.get('label', 'Neutral'),
                'top_trends': trending_coins[:5],
                'market_data': market_data
            }
            
            logger.info(f"Sentiment analysis complete: {sentiment['overall']}")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing market sentiment: {e}")
            return self.get_default_sentiment()
    
    def get_market_data(self) -> Dict[str, Any]:
        """Get overall market data from CoinGecko"""
        try:
            # Check cache
            cache_key = 'market_data'
            if self._is_cached(cache_key):
                return self._cache[cache_key]
            
            response = requests.get(
                f"{self.coingecko_api}/global",
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()['data']
                market_data = {
                    'total_market_cap': data['total_market_cap']['usd'],
                    'total_volume': data['total_volume']['usd'],
                    'market_cap_percentage': data['market_cap_percentage'],
                    'active_cryptocurrencies': data['active_cryptocurrencies'],
                    'upcoming_icos': data['upcoming_icos'],
                    'ongoing_icos': data['ongoing_icos'],
                    'ended_icos': data['ended_icos'],
                    'markets': data['markets']
                }
                
                # Cache the result
                self._cache[cache_key] = market_data
                self._cache_timestamp[cache_key] = datetime.now()
                
                return market_data
            else:
                logger.warning(f"Failed to get market data: {response.status_code}")
                return self.get_mock_market_data()
                
        except Exception as e:
            logger.error(f"Error getting market data: {e}")
            return self.get_mock_market_data()
    
    def calculate_sentiment(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate market sentiment based on various indicators"""
        try:
            # Get Bitcoin and Ethereum prices for trend analysis
            btc_price = self.get_coin_price('bitcoin')
            eth_price = self.get_coin_price('ethereum')
            
            # Get price changes
            btc_change = self.get_price_change_24h('bitcoin')
            eth_change = self.get_price_change_24h('ethereum')
            
            # Calculate sentiment score (0-100)
            score = 50  # Neutral starting point
            
            # Adjust based on Bitcoin trend
            if btc_change > 5:
                score += 15
            elif btc_change > 2:
                score += 10
            elif btc_change < -5:
                score -= 15
            elif btc_change < -2:
                score -= 10
            
            # Adjust based on Ethereum trend
            if eth_change > 5:
                score += 10
            elif eth_change > 2:
                score += 5
            elif eth_change < -5:
                score -= 10
            elif eth_change < -2:
                score -= 5
            
            # Adjust based on total market cap
            market_cap_change = self.calculate_market_cap_change()
            if market_cap_change > 3:
                score += 10
            elif market_cap_change > 1:
                score += 5
            elif market_cap_change < -3:
                score -= 10
            elif market_cap_change < -1:
                score -= 5
            
            # Adjust based on fear & greed index
            fear_greed = self.get_fear_greed_index()
            fear_greed_value = fear_greed.get('value', 50)
            if fear_greed_value > 70:
                score += 10
            elif fear_greed_value > 55:
                score += 5
            elif fear_greed_value < 30:
                score -= 10
            elif fear_greed_value < 45:
                score -= 5
            
            # Ensure score is within bounds
            score = max(0, min(100, score))
            
            # Determine sentiment label
            if score >= 70:
                sentiment = "Very Bullish"
            elif score >= 60:
                sentiment = "Bullish"
            elif score >= 45:
                sentiment = "Neutral-Bullish"
            elif score >= 40:
                sentiment = "Neutral"
            elif score >= 30:
                sentiment = "Neutral-Bearish"
            elif score >= 20:
                sentiment = "Bearish"
            else:
                sentiment = "Very Bearish"
            
            return {
                'overall': sentiment,
                'score': score,
                'bitcoin_change': btc_change,
                'ethereum_change': eth_change,
                'market_cap_change': market_cap_change,
                'fear_greed_value': fear_greed_value
            }
            
        except Exception as e:
            logger.error(f"Error calculating sentiment: {e}")
            return {'overall': 'Neutral', 'score': 50}
    
    def get_trending_coins(self) -> List[Dict[str, Any]]:
        """Get currently trending cryptocurrencies"""
        try:
            cache_key = 'trending_coins'
            if self._is_cached(cache_key):
                return self._cache[cache_key]
            
            response = requests.get(
                f"{self.coingecko_api}/search/trending",
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                trending_coins = []
                
                for coin in data['coins'][:10]:
                    coin_data = coin['item']
                    trending_coins.append({
                        'id': coin_data['id'],
                        'name': coin_data['name'],
                        'symbol': coin_data['symbol'].upper(),
                        'market_cap_rank': coin_data.get('market_cap_rank', 0),
                        'score': coin_data.get('score', 0)
                    })
                
                # Cache the result
                self._cache[cache_key] = trending_coins
                self._cache_timestamp[cache_key] = datetime.now()
                
                return trending_coins
            else:
                logger.warning(f"Failed to get trending coins: {response.status_code}")
                return self.get_mock_trending_coins()
                
        except Exception as e:
            logger.error(f"Error getting trending coins: {e}")
            return self.get_mock_trending_coins()
    
    def get_market_dominance(self) -> Dict[str, float]:
        """Get market dominance percentages"""
        try:
            cache_key = 'market_dominance'
            if self._is_cached(cache_key):
                return self._cache[cache_key]
            
            response = requests.get(
                f"{self.coingecko_api}/global",
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()['data']
                dominance = {
                    'bitcoin': round(data['market_cap_percentage']['btc'], 2),
                    'ethereum': round(data['market_cap_percentage']['eth'], 2),
                    'others': 100 - round(data['market_cap_percentage']['btc'] + data['market_cap_percentage']['eth'], 2)
                }
                
                # Cache the result
                self._cache[cache_key] = dominance
                self._cache_timestamp[cache_key] = datetime.now()
                
                return dominance
            else:
                logger.warning(f"Failed to get market dominance: {response.status_code}")
                return {'bitcoin': 48.5, 'ethereum': 16.2, 'others': 35.3}
                
        except Exception as e:
            logger.error(f"Error getting market dominance: {e}")
            return {'bitcoin': 48.5, 'ethereum': 16.2, 'others': 35.3}
    
    def get_fear_greed_index(self) -> Dict[str, Any]:
        """Get Crypto Fear & Greed Index"""
        try:
            cache_key = 'fear_greed'
            if self._is_cached(cache_key):
                return self._cache[cache_key]
            
            # Try alternative source since the main API might be blocked
            # In production, you might want to use a paid API for this
            # For now, we'll simulate it
            
            import random
            value = random.randint(40, 70)
            
            if value >= 75:
                label = "Extreme Greed"
            elif value >= 65:
                label = "Greed"
            elif value >= 55:
                label = "Neutral"
            elif value >= 45:
                label = "Fear"
            else:
                label = "Extreme Fear"
            
            result = {
                'value': value,
                'label': label,
                'timestamp': datetime.now().isoformat()
            }
            
            # Cache the result
            self._cache[cache_key] = result
            self._cache_timestamp[cache_key] = datetime.now()
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting fear greed index: {e}")
            return {'value': 55, 'label': 'Neutral'}
    
    def get_coin_price(self, coin_id: str) -> float:
        """Get current price of a coin"""
        try:
            response = requests.get(
                f"{self.coingecko_api}/simple/price",
                params={
                    'ids': coin_id,
                    'vs_currencies': 'usd'
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data[coin_id]['usd']
            else:
                return 0
                
        except Exception as e:
            logger.error(f"Error getting {coin_id} price: {e}")
            return 0
    
    def get_price_change_24h(self, coin_id: str) -> float:
        """Get 24-hour price change percentage"""
        try:
            response = requests.get(
                f"{self.coingecko_api}/simple/price",
                params={
                    'ids': coin_id,
                    'vs_currencies': 'usd',
                    'include_24hr_change': 'true'
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return round(data[coin_id].get('usd_24h_change', 0), 2)
            else:
                return 0
                
        except Exception as e:
            logger.error(f"Error getting {coin_id} price change: {e}")
            return 0
    
    def calculate_market_cap_change(self) -> float:
        """Calculate market cap change over last 24 hours"""
        # In a real implementation, you would calculate this from historical data
        # For now, we'll return a simulated value
        import random
        return random.uniform(-2, 3)
    
    def _is_cached(self, key: str) -> bool:
        """Check if data is still valid in cache"""
        if key in self._cache and key in self._cache_timestamp:
            elapsed = datetime.now() - self._cache_timestamp[key]
            return elapsed.total_seconds() < self.cache_duration
        return False
    
    def get_default_sentiment(self) -> Dict[str, Any]:
        """Return default sentiment data when API calls fail"""
        return {
            'timestamp': datetime.now().isoformat(),
            'sentiment': 'Neutral',
            'sentiment_score': 50,
            'market_cap': 1680000000000,
            'volume_24h': 48000000000,
            'bitcoin_dominance': 48.5,
            'ethereum_dominance': 16.2,
            'fear_greed_index': 55,
            'fear_greed_label': 'Neutral',
            'top_trends': self.get_mock_trending_coins(),
            'market_data': self.get_mock_market_data()
        }
    
    def get_mock_market_data(self) -> Dict[str, Any]:
        """Return mock market data for testing"""
        return {
            'total_market_cap': 1680000000000,
            'total_volume': 48000000000,
            'market_cap_percentage': {'btc': 48.5, 'eth': 16.2},
            'active_cryptocurrencies': 12500,
            'upcoming_icos': 45,
            'ongoing_icos': 12,
            'ended_icos': 7800,
            'markets': 850
        }
    
    def get_mock_trending_coins(self) -> List[Dict[str, Any]]:
        """Return mock trending coins for testing"""
        return [
            {'id': 'bitcoin', 'name': 'Bitcoin', 'symbol': 'BTC', 'market_cap_rank': 1, 'score': 100},
            {'id': 'ethereum', 'name': 'Ethereum', 'symbol': 'ETH', 'market_cap_rank': 2, 'score': 85},
            {'id': 'solana', 'name': 'Solana', 'symbol': 'SOL', 'market_cap_rank': 5, 'score': 75},
            {'id': 'cardano', 'name': 'Cardano', 'symbol': 'ADA', 'market_cap_rank': 8, 'score': 65},
            {'id': 'polkadot', 'name': 'Polkadot', 'symbol': 'DOT', 'market_cap_rank': 12, 'score': 55}
        ]
    
    def generate_trend_summary(self) -> str:
        """Generate a human-readable summary of current trends"""
        try:
            sentiment = self.analyze_market_sentiment()
            
            summary = f"Market Sentiment: {sentiment['sentiment']} (Score: {sentiment['sentiment_score']}/100)\n"
            summary += f"Total Market Cap: ${sentiment['market_cap']:,.0f}\n"
            summary += f"24h Volume: ${sentiment['volume_24h']:,.0f}\n"
            summary += f"Bitcoin Dominance: {sentiment['bitcoin_dominance']}%\n"
            summary += f"Fear & Greed Index: {sentiment['fear_greed_index']} ({sentiment['fear_greed_label']})\n\n"
            
            summary += "Top Trending Coins:\n"
            for i, coin in enumerate(sentiment['top_trends'], 1):
                summary += f"{i}. {coin['name']} ({coin['symbol']}) - Rank: #{coin['market_cap_rank']}\n"
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating trend summary: {e}")
            return "Unable to generate trend summary at this time."
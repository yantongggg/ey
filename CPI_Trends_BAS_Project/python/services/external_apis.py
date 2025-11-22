import asyncio
import aiohttp
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from typing import List, Dict, Optional, Any
import os
import json
from bs4 import BeautifulSoup
import tweepy
from urllib.parse import quote, urlencode
import time

logger = logging.getLogger(__name__)

class ExternalDataService:
    """Service for integrating with external data sources"""

    def __init__(self):
        self.api_keys = self._load_api_keys()
        self.session = None
        self.rate_limits = {
            'google_trends': {'calls': 0, 'reset_time': datetime.now()},
            'twitter': {'calls': 0, 'reset_time': datetime.now()},
            'facebook': {'calls': 0, 'reset_time': datetime.now()},
            'instagram': {'calls': 0, 'reset_time': datetime.now()},
            'tiktok': {'calls': 0, 'reset_time': datetime.now()}
        }

    def _load_api_keys(self) -> Dict[str, str]:
        """Load API keys from environment or config file"""
        keys = {
            'google_trends_api_key': os.getenv('GOOGLE_TRENDS_API_KEY', ''),
            'twitter_bearer_token': os.getenv('TWITTER_BEARER_TOKEN', ''),
            'facebook_access_token': os.getenv('FACEBOOK_ACCESS_TOKEN', ''),
            'instagram_access_token': os.getenv('INSTAGRAM_ACCESS_TOKEN', ''),
            'tiktok_api_key': os.getenv('TIKTOK_API_KEY', ''),
            'weather_api_key': os.getenv('WEATHER_API_KEY', ''),
            'openai_api_key': os.getenv('OPENAI_API_KEY', '')
        }

        # Try to load from config file
        config_file = "config/api_keys.json"
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    config_keys = json.load(f)
                    keys.update(config_keys)
            except Exception as e:
                logger.warning(f"Failed to load API keys from config file: {e}")

        return keys

    async def get_data(
        self,
        source_type: str,
        category: Optional[str] = None,
        time_range: str = "30days"
    ) -> List[Dict[str, Any]]:
        """Get data from external sources"""
        try:
            logger.info(f"Fetching {source_type} data for {category or 'all categories'}")

            # Check rate limits
            if not await self._check_rate_limit(source_type):
                logger.warning(f"Rate limit exceeded for {source_type}")
                return []

            # Route to appropriate data fetcher
            if source_type == "google_trends":
                return await self._fetch_google_trends(category, time_range)
            elif source_type == "twitter":
                return await self._fetch_twitter_data(category, time_range)
            elif source_type == "facebook":
                return await self._fetch_facebook_data(category, time_range)
            elif source_type == "instagram":
                return await self._fetch_instagram_data(category, time_range)
            elif source_type == "tiktok":
                return await self._fetch_tiktok_data(category, time_range)
            elif source_type == "weather":
                return await self._fetch_weather_data(category, time_range)
            elif source_type == "social_media":
                return await self._fetch_social_media_data(category, time_range)
            else:
                logger.warning(f"Unsupported source type: {source_type}")
                return []

        except Exception as e:
            logger.error(f"Failed to fetch {source_type} data: {e}")
            return []

    async def refresh_external_data(self) -> Dict[str, Any]:
        """Refresh all external data sources"""
        try:
            logger.info("Refreshing external data from all sources...")

            refresh_tasks = []
            categories = ['Food', 'Housing']

            # Queue refresh tasks for each source and category
            for category in categories:
                refresh_tasks.extend([
                    self._fetch_google_trends(category, "30days"),
                    self._fetch_twitter_data(category, "30days"),
                    self._fetch_social_media_data(category, "30days")
                ])

            # Execute all tasks
            results = await asyncio.gather(*refresh_tasks, return_exceptions=True)

            # Compile results
            total_records = 0
            successful_sources = 0
            failed_sources = 0

            for result in results:
                if isinstance(result, Exception):
                    failed_sources += 1
                    logger.error(f"Data refresh failed: {result}")
                else:
                    successful_sources += 1
                    total_records += len(result)

            return {
                "success": True,
                "total_records": total_records,
                "successful_sources": successful_sources,
                "failed_sources": failed_sources,
                "refreshed_at": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"External data refresh failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "refreshed_at": datetime.now().isoformat()
            }

    async def _fetch_google_trends(self, category: str, time_range: str) -> List[Dict[str, Any]]:
        """Fetch Google Trends data"""
        try:
            logger.info(f"Fetching Google Trends for {category}")

            # Define keywords based on category
            keywords = self._get_keywords_for_category(category)

            # Generate mock Google Trends data (in production, use Google Trends API)
            data = []
            base_date = datetime.now() - timedelta(days=30)

            for keyword in keywords:
                for day in range(30):
                    date = base_date + timedelta(days=day)

                    # Generate realistic trend values
                    base_trend = 50 + np.random.uniform(-30, 40)
                    weekly_pattern = np.sin(date.weekday / 7 * 2 * np.pi) * 15
                    noise = np.random.normal(0, 8)

                    trend_value = max(0, base_trend + weekly_pattern + noise)

                    data.append({
                        "date": date.strftime('%Y-%m-%d'),
                        "keyword": keyword,
                        "value": round(trend_value, 2),
                        "source": "Google Trends",
                        "category": category,
                        "source_type": "search_trends",
                        "engagement_rate": round(np.random.uniform(0.3, 0.9), 3),
                        "search_volume": round(np.random.uniform(1000, 10000), 0)
                    })

            await self._update_rate_limit('google_trends')
            logger.info(f"Generated {len(data)} Google Trends data points for {category}")
            return data

        except Exception as e:
            logger.error(f"Failed to fetch Google Trends data: {e}")
            return []

    async def _fetch_twitter_data(self, category: str, time_range: str) -> List[Dict[str, Any]]:
        """Fetch Twitter data"""
        try:
            logger.info(f"Fetching Twitter data for {category}")

            keywords = self._get_keywords_for_category(category)

            # Generate mock Twitter data (in production, use Twitter API v2)
            data = []
            base_date = datetime.now() - timedelta(days=7)  # Twitter API limits

            for keyword in keywords:
                # Generate tweets over the past week
                for day in range(7):
                    date = base_date + timedelta(days=day)

                    # Generate realistic Twitter metrics
                    tweet_count = np.random.randint(50, 500)
                    avg_likes = tweet_count * np.random.uniform(5, 25)
                    avg_retweets = avg_likes * np.random.uniform(0.1, 0.3)
                    avg_replies = avg_likes * np.random.uniform(0.05, 0.15)

                    sentiment_scores = np.random.normal(0.2, 0.3, 10)  # Slightly positive bias
                    avg_sentiment = np.clip(np.mean(sentiment_scores), -1, 1)

                    data.append({
                        "date": date.strftime('%Y-%m-%d'),
                        "keyword": keyword,
                        "tweet_count": tweet_count,
                        "avg_likes": int(avg_likes),
                        "avg_retweets": int(avg_retweets),
                        "avg_replies": int(avg_replies),
                        "sentiment_score": round(avg_sentiment, 3),
                        "source": "Twitter",
                        "category": category,
                        "source_type": "social_media",
                        "engagement_rate": round((avg_likes + avg_retweets) / (tweet_count * max(1, avg_likes + avg_retweets)), 3),
                        "reach": round(tweet_count * np.random.uniform(1000, 10000), 0)
                    })

            await self._update_rate_limit('twitter')
            logger.info(f"Generated {len(data)} Twitter data points for {category}")
            return data

        except Exception as e:
            logger.error(f"Failed to fetch Twitter data: {e}")
            return []

    async def _fetch_facebook_data(self, category: str, time_range: str) -> List[Dict[str, Any]]:
        """Fetch Facebook data"""
        try:
            logger.info(f"Fetching Facebook data for {category}")

            keywords = self._get_keywords_for_category(category)

            # Generate mock Facebook data
            data = []
            base_date = datetime.now() - timedelta(days=30)

            for keyword in keywords:
                for week in range(4):  # Weekly data
                    date = base_date + timedelta(weeks=week)

                    # Generate realistic Facebook metrics
                    post_count = np.random.randint(20, 200)
                    avg_reactions = post_count * np.random.uniform(10, 100)
                    avg_comments = avg_reactions * np.random.uniform(0.1, 0.5)
                    avg_shares = avg_reactions * np.random.uniform(0.02, 0.1)

                    # Facebook reactions breakdown
                    reactions = {
                        'like': int(avg_reactions * np.random.uniform(0.4, 0.6)),
                        'love': int(avg_reactions * np.random.uniform(0.1, 0.2)),
                        'wow': int(avg_reactions * np.random.uniform(0.05, 0.1)),
                        'haha': int(avg_reactions * np.random.uniform(0.05, 0.1)),
                        'sad': int(avg_reactions * np.random.uniform(0.02, 0.05)),
                        'angry': int(avg_reactions * np.random.uniform(0.01, 0.03))
                    }

                    total_reactions = sum(reactions.values())

                    data.append({
                        "date": date.strftime('%Y-%m-%d'),
                        "keyword": keyword,
                        "post_count": post_count,
                        "total_reactions": total_reactions,
                        "avg_comments": int(avg_comments),
                        "avg_shares": int(avg_shares),
                        "reactions_breakdown": reactions,
                        "source": "Facebook",
                        "category": category,
                        "source_type": "social_media",
                        "engagement_rate": round(total_reactions / max(1, post_count), 3),
                        "reach": round(post_count * np.random.uniform(500, 5000), 0)
                    })

            await self._update_rate_limit('facebook')
            logger.info(f"Generated {len(data)} Facebook data points for {category}")
            return data

        except Exception as e:
            logger.error(f"Failed to fetch Facebook data: {e}")
            return []

    async def _fetch_instagram_data(self, category: str, time_range: str) -> List[Dict[str, Any]]:
        """Fetch Instagram data"""
        try:
            logger.info(f"Fetching Instagram data for {category}")

            keywords = self._get_keywords_for_category(category)

            # Generate mock Instagram data
            data = []
            base_date = datetime.now() - timedelta(days=30)

            for keyword in keywords:
                for week in range(4):  # Weekly data
                    date = base_date + timedelta(weeks=week)

                    # Generate realistic Instagram metrics
                    post_count = np.random.randint(30, 300)
                    avg_likes = post_count * np.random.uniform(20, 200)
                    avg_comments = avg_likes * np.random.uniform(0.05, 0.2)
                    avg_saves = avg_likes * np.random.uniform(0.02, 0.08)

                    # Instagram-specific metrics
                    story_views = np.random.randint(1000, 10000)
                    reel_views = np.random.randint(500, 5000)
                    hashtag_usage = np.random.randint(50, 200)

                    data.append({
                        "date": date.strftime('%Y-%m-%d'),
                        "keyword": keyword,
                        "post_count": post_count,
                        "avg_likes": int(avg_likes),
                        "avg_comments": int(avg_comments),
                        "avg_saves": int(avg_saves),
                        "story_views": story_views,
                        "reel_views": reel_views,
                        "hashtag_usage": hashtag_usage,
                        "source": "Instagram",
                        "category": category,
                        "source_type": "social_media",
                        "engagement_rate": round((avg_likes + avg_comments) / max(1, post_count), 3),
                        "reach": round(post_count * np.random.uniform(800, 8000), 0),
                        "visual_content_score": round(np.random.uniform(0.6, 0.9), 3)
                    })

            await self._update_rate_limit('instagram')
            logger.info(f"Generated {len(data)} Instagram data points for {category}")
            return data

        except Exception as e:
            logger.error(f"Failed to fetch Instagram data: {e}")
            return []

    async def _fetch_tiktok_data(self, category: str, time_range: str) -> List[Dict[str, Any]]:
        """Fetch TikTok data"""
        try:
            logger.info(f"Fetching TikTok data for {category}")

            keywords = self._get_keywords_for_category(category)

            # Generate mock TikTok data
            data = []
            base_date = datetime.now() - timedelta(days=30)

            for keyword in keywords:
                for week in range(4):  # Weekly data
                    date = base_date + timedelta(weeks=week)

                    # Generate realistic TikTok metrics
                    video_count = np.random.randint(100, 1000)
                    avg_views = video_count * np.random.uniform(500, 5000)
                    avg_likes = avg_views * np.random.uniform(0.02, 0.1)
                    avg_shares = avg_views * np.random.uniform(0.005, 0.02)
                    avg_comments = avg_views * np.random.uniform(0.001, 0.01)

                    # TikTok-specific metrics
                    trending_score = np.random.uniform(0.3, 0.9)
                    sound_usage = np.random.randint(50, 500)
                    hashtag_count = np.random.randint(3, 10)

                    data.append({
                        "date": date.strftime('%Y-%m-%d'),
                        "keyword": keyword,
                        "video_count": video_count,
                        "avg_views": int(avg_views),
                        "avg_likes": int(avg_likes),
                        "avg_shares": int(avg_shares),
                        "avg_comments": int(avg_comments),
                        "trending_score": round(trending_score, 3),
                        "sound_usage": sound_usage,
                        "avg_hashtag_count": hashtag_count,
                        "source": "TikTok",
                        "category": category,
                        "source_type": "social_media",
                        "engagement_rate": round((avg_likes + avg_shares + avg_comments) / max(1, avg_views), 3),
                        "viral_potential": round(np.random.uniform(0.1, 0.8), 3)
                    })

            await self._update_rate_limit('tiktok')
            logger.info(f"Generated {len(data)} TikTok data points for {category}")
            return data

        except Exception as e:
            logger.error(f"Failed to fetch TikTok data: {e}")
            return []

    async def _fetch_weather_data(self, category: str, time_range: str) -> List[Dict[str, Any]]:
        """Fetch weather data"""
        try:
            logger.info(f"Fetching weather data for {category}")

            # Generate mock weather data for Malaysia
            cities = ['Kuala Lumpur', 'Penang', 'Johor Bahru', 'Ipoh', 'Shah Alam']
            data = []
            base_date = datetime.now() - timedelta(days=30)

            for city in cities:
                for day in range(30):
                    date = base_date + timedelta(days=day)

                    # Generate realistic weather data for Malaysia
                    base_temp = 28 + np.random.uniform(-3, 5)  # Typical Malaysia temperature
                    humidity = np.random.uniform(70, 95)  # High humidity
                    rainfall = np.random.exponential(5)  # Occasional heavy rain

                    seasonality = np.sin(date.timetuple().tm_yday / 365 * 2 * np.pi)
                    temp_variation = seasonality * 2

                    temperature = base_temp + temp_variation

                    data.append({
                        "date": date.strftime('%Y-%m-%d'),
                        "city": city,
                        "temperature": round(temperature, 1),
                        "humidity": round(humidity, 1),
                        "rainfall": round(rainfall, 1),
                        "weather_condition": self._get_weather_condition(rainfall),
                        "source": "Weather API",
                        "category": category,
                        "source_type": "weather",
                        "impact_score": self._calculate_weather_impact(rainfall, temperature)
                    })

            logger.info(f"Generated {len(data)} weather data points")
            return data

        except Exception as e:
            logger.error(f"Failed to fetch weather data: {e}")
            return []

    async def _fetch_social_media_data(self, category: str, time_range: str) -> List[Dict[str, Any]]:
        """Fetch aggregated social media data"""
        try:
            logger.info(f"Fetching aggregated social media data for {category}")

            # Fetch data from all social media platforms
            tasks = [
                self._fetch_twitter_data(category, time_range),
                self._fetch_facebook_data(category, time_range),
                self._fetch_instagram_data(category, time_range),
                self._fetch_tiktok_data(category, time_range)
            ]

            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Aggregate data
            aggregated_data = []
            date_groups = {}

            for result in results:
                if isinstance(result, list):
                    for item in result:
                        date = item['date']
                        if date not in date_groups:
                            date_groups[date] = []
                        date_groups[date].append(item)

            # Aggregate metrics by date
            for date, items in date_groups.items():
                total_engagement = sum(item.get('engagement_rate', 0) for item in items)
                avg_sentiment = np.mean([item.get('sentiment_score', 0) for item in items if 'sentiment_score' in item])
                total_reach = sum(item.get('reach', 0) for item in items)

                aggregated_data.append({
                    "date": date,
                    "category": category,
                    "total_engagement_rate": round(total_engagement / max(1, len(items)), 3),
                    "avg_sentiment_score": round(avg_sentiment, 3) if not np.isnan(avg_sentiment) else 0,
                    "total_reach": total_reach,
                    "platform_count": len(set(item['source'] for item in items)),
                    "source_type": "social_media_aggregated",
                    "metrics": {
                        "twitter": next((item for item in items if item['source'] == 'Twitter'), None),
                        "facebook": next((item for item in items if item['source'] == 'Facebook'), None),
                        "instagram": next((item for item in items if item['source'] == 'Instagram'), None),
                        "tiktok": next((item for item in items if item['source'] == 'TikTok'), None)
                    }
                })

            logger.info(f"Generated {len(aggregated_data)} aggregated social media data points for {category}")
            return aggregated_data

        except Exception as e:
            logger.error(f"Failed to fetch aggregated social media data: {e}")
            return []

    def _get_keywords_for_category(self, category: str) -> List[str]:
        """Get relevant keywords for a category"""
        keyword_map = {
            'Food': [
                'cafe malaysia', 'coffee shop', 'specialty coffee', 'local cafe',
                'restaurant malaysia', 'fine dining', 'local cuisine', 'food delivery',
                'street food malaysia', 'hawker centre', 'local food', 'food court',
                'organic food malaysia', 'healthy eating', 'vegetarian', 'plant-based',
                'food delivery malaysia', 'grabfood', 'foodpanda', 'online food'
            ],
            'Housing': [
                'kuala lumpur property', 'city centre apartment', 'urban living',
                'suburban housing', 'family friendly areas', 'outskirts property',
                'modern house design', 'minimalist home', 'contemporary architecture',
                'traditional malay house', 'heritage property', 'vintage design',
                'smart home malaysia', 'iot home', 'automated house', 'digital living'
            ]
        }

        return keyword_map.get(category, [])

    def _get_weather_condition(self, rainfall: float) -> str:
        """Determine weather condition from rainfall"""
        if rainfall < 1:
            return "Sunny"
        elif rainfall < 5:
            return "Partly Cloudy"
        elif rainfall < 15:
            return "Light Rain"
        else:
            return "Heavy Rain"

    def _calculate_weather_impact(self, rainfall: float, temperature: float) -> float:
        """Calculate weather impact score"""
        # Higher impact for extreme weather conditions
        impact = 0.1  # Base impact

        if rainfall > 15:  # Heavy rain
            impact += 0.6
        elif rainfall > 5:  # Light rain
            impact += 0.3

        if temperature > 32:  # Very hot
            impact += 0.3
        elif temperature < 22:  # Cool
            impact += 0.2

        return min(1.0, impact)

    async def _check_rate_limit(self, source_type: str) -> bool:
        """Check if rate limit allows API call"""
        if source_type not in self.rate_limits:
            return True

        rate_limit = self.rate_limits[source_type]

        # Reset if window has expired (1 hour window)
        if datetime.now() > rate_limit['reset_time']:
            rate_limit['calls'] = 0
            rate_limit['reset_time'] = datetime.now() + timedelta(hours=1)

        # Define limits per source (calls per hour)
        limits = {
            'google_trends': 100,
            'twitter': 300,
            'facebook': 200,
            'instagram': 200,
            'tiktok': 100
        }

        max_calls = limits.get(source_type, 100)

        return rate_limit['calls'] < max_calls

    async def _update_rate_limit(self, source_type: str):
        """Update rate limit after API call"""
        if source_type in self.rate_limits:
            self.rate_limits[source_type]['calls'] += 1

    async def close(self):
        """Close session and cleanup"""
        if self.session:
            await self.session.close()
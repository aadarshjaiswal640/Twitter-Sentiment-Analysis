import tweepy
import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import time
import re
from config import Config

logger = logging.getLogger(__name__)

class TwitterCollector:
    
    def __init__(self):
        self.twitter_available = bool(
            Config.TWITTER_CONSUMER_KEY and 
            Config.TWITTER_CONSUMER_SECRET and
            Config.TWITTER_ACCESS_TOKEN and
            Config.TWITTER_ACCESS_TOKEN_SECRET
        )
        
        if self.twitter_available:
            try:
                self.client = tweepy.Client(
                    consumer_key=Config.TWITTER_CONSUMER_KEY,
                    consumer_secret=Config.TWITTER_CONSUMER_SECRET,
                    access_token=Config.TWITTER_ACCESS_TOKEN,
                    access_token_secret=Config.TWITTER_ACCESS_TOKEN_SECRET,
                    wait_on_rate_limit=True
                )
                logger.info("Twitter API client initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize Twitter client: {e}")
                self.twitter_available = False
                self.client = None
        else:
            logger.warning("Twitter API credentials not configured")
            self.client = None
    
    def clean_tweet_text(self, text: str) -> str:
        text = re.sub(r'http\S+|www.\S+', '', text)
        
        text = re.sub(r'[^\w\s#$@\-.,!?]', '', text)
        
        text = ' '.join(text.split())
        
        return text.strip()
    
    def build_search_query(self, ticker: str) -> str:
        queries = [
            f'${ticker}',
            f'#{ticker}',
            ticker
        ]
        
        query = ' OR '.join(queries)
        query += ' -is:retweet lang:en'
        
        return query
    
    def collect_tweets_for_ticker(self, ticker: str, max_results: int = None) -> List[Dict]:
        if not self.twitter_available or not self.client:
            logger.warning(f"Twitter API not available - generating mock data for {ticker}")
            return self._generate_mock_tweets(ticker, max_results or Config.TWEETS_PER_SYMBOL)
        
        max_results = max_results or Config.TWEETS_PER_SYMBOL
        max_results = min(max_results, 100)
        
        try:
            query = self.build_search_query(ticker)
            
            start_time = datetime.utcnow() - timedelta(hours=Config.MAX_TWEET_AGE_HOURS)
            
            tweet_fields = ['created_at', 'public_metrics', 'author_id', 'lang']
            user_fields = ['username', 'verified', 'public_metrics']
            expansions = ['author_id']
            
            response = self.client.search_recent_tweets(
                query=query,
                max_results=max_results,
                start_time=start_time,
                tweet_fields=tweet_fields,
                user_fields=user_fields,
                expansions=expansions
            )
            
            if not response.data:
                logger.info(f"No tweets found for {ticker}")
                return []
            
            tweets = []
            users_dict = {}
            
            if response.includes and 'users' in response.includes:
                for user in response.includes['users']:
                    users_dict[user.id] = user
            
            for tweet in response.data:
                user = users_dict.get(tweet.author_id)
                
                if user:
                    follower_count = user.public_metrics.get('followers_count', 0)
                    if follower_count < Config.MIN_FOLLOWER_COUNT:
                        continue
                
                cleaned_text = self.clean_tweet_text(tweet.text)
                
                if len(cleaned_text) < 10:
                    continue
                
                tweet_data = {
                    'tweet_id': str(tweet.id),
                    'ticker': ticker,
                    'text': cleaned_text,
                    'created_at': tweet.created_at.isoformat() if tweet.created_at else datetime.utcnow().isoformat(),
                    'user_data': {
                        'username': user.username if user else 'unknown',
                        'verified': user.verified if user else False,
                        'followers': user.public_metrics.get('followers_count', 0) if user else 0
                    },
                    'engagement': {
                        'retweets': tweet.public_metrics.get('retweet_count', 0),
                        'likes': tweet.public_metrics.get('like_count', 0),
                        'replies': tweet.public_metrics.get('reply_count', 0)
                    },
                    'raw_data': {
                        'lang': tweet.lang if hasattr(tweet, 'lang') else 'en'
                    }
                }
                
                tweets.append(tweet_data)
            
            logger.info(f"Collected {len(tweets)} tweets for {ticker}")
            return tweets
            
        except tweepy.TweepyException as e:
            logger.error(f"Twitter API error for {ticker}: {e}")
            return self._generate_mock_tweets(ticker, 5)
        except Exception as e:
            logger.error(f"Unexpected error collecting tweets for {ticker}: {e}")
            return self._generate_mock_tweets(ticker, 5)
    
    def collect_tweets_for_all_tickers(self, tickers: List[str] = None) -> Dict[str, List[Dict]]:
        tickers = tickers or Config.DEFAULT_STOCK_SYMBOLS
        
        all_tweets = {}
        
        for ticker in tickers:
            logger.info(f"Collecting tweets for {ticker}")
            tweets = self.collect_tweets_for_ticker(ticker)
            all_tweets[ticker] = tweets
            
            time.sleep(2)
        
        total_tweets = sum(len(tweets) for tweets in all_tweets.values())
        logger.info(f"Collected total of {total_tweets} tweets across {len(tickers)} tickers")
        
        return all_tweets
    
    def _generate_mock_tweets(self, ticker: str, count: int = 5) -> List[Dict]:
        mock_texts = [
            f"${ticker} is looking bullish today! Great momentum 🚀",
            f"Thinking about buying more ${ticker} stock. Fundamentals are strong.",
            f"${ticker} just hit a new resistance level. Watching closely.",
            f"Not sure about ${ticker} in current market conditions.",
            f"${ticker} showing bearish signals. Might be time to sell.",
            f"Long term outlook for ${ticker} remains positive despite short term volatility.",
            f"#{ticker} earnings report exceeded expectations!",
            f"Analysts upgrading ${ticker} price target",
            f"Market sentiment on ${ticker} turning negative",
            f"${ticker} breaking out! Time to go long"
        ]
        
        import random
        
        mock_tweets = []
        for i in range(min(count, len(mock_texts))):
            tweet_id = f"mock_{ticker}_{i}_{int(time.time())}"
            days_ago = random.randint(0, 4)
            hours_offset = random.randint(0, 23)
            
            mock_tweets.append({
                'tweet_id': tweet_id,
                'ticker': ticker,
                'text': mock_texts[i],
                'created_at': (datetime.utcnow() - timedelta(days=days_ago, hours=hours_offset)).isoformat(),
                'user_data': {
                    'username': f'user_{i}',
                    'verified': i % 3 == 0,
                    'followers': 1000 + (i * 500)
                },
                'engagement': {
                    'retweets': i * 5,
                    'likes': i * 10,
                    'replies': i * 2
                },
                'raw_data': {
                    'lang': 'en',
                    'is_mock': True
                }
            })
        
        logger.info(f"Generated {len(mock_tweets)} mock tweets for {ticker}")
        return mock_tweets

twitter_collector = TwitterCollector()

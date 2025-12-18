import os
from dotenv import load_dotenv
import logging

load_dotenv()

class Config:
    
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
    
    TWITTER_CONSUMER_KEY = os.getenv('TWITTER_CONSUMER_KEY')
    TWITTER_CONSUMER_SECRET = os.getenv('TWITTER_CONSUMER_SECRET')
    TWITTER_ACCESS_TOKEN = os.getenv('TWITTER_ACCESS_TOKEN')
    TWITTER_ACCESS_TOKEN_SECRET = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
    
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', os.getenv('SESSION_SECRET', 'dev-secret-key'))
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    PORT = int(os.getenv('PORT', 5000))
    HOST = '0.0.0.0'
    
    KINESIS_STREAM_NAME = os.getenv('KINESIS_STREAM_NAME', 'stock-tweets-stream')
    DYNAMODB_TABLE_NAME = os.getenv('DYNAMODB_TABLE_NAME', 'TwitterSentimentAnalysis')
    S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME', 'twitter-sentiment-data')
    
    DEFAULT_STOCK_SYMBOLS = ['AAPL', 'TSLA', 'GOOGL', 'AMZN', 'MSFT', 'NVDA', 'META']
    
    COMPREHEND_WEIGHT = 0.6
    VADER_WEIGHT = 0.4
    CONFIDENCE_THRESHOLD = 0.5
    
    MIN_FOLLOWER_COUNT = 100
    TWEETS_PER_SYMBOL = 100
    MAX_TWEET_AGE_HOURS = 24
    
    TWITTER_RATE_LIMIT_REQUESTS = 300
    TWITTER_RATE_LIMIT_WINDOW = 900
    
    LOG_LEVEL = logging.INFO
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    @classmethod
    def validate(cls):
        warnings = []
        
        if not cls.AWS_ACCESS_KEY_ID:
            warnings.append("AWS_ACCESS_KEY_ID not set - AWS features will not work")
        if not cls.AWS_SECRET_ACCESS_KEY:
            warnings.append("AWS_SECRET_ACCESS_KEY not set - AWS features will not work")
        if not cls.TWITTER_CONSUMER_KEY:
            warnings.append("TWITTER_CONSUMER_KEY not set - Twitter features will not work")
        if not cls.TWITTER_CONSUMER_SECRET:
            warnings.append("TWITTER_CONSUMER_SECRET not set - Twitter features will not work")
        if not cls.TWITTER_ACCESS_TOKEN:
            warnings.append("TWITTER_ACCESS_TOKEN not set - Twitter features will not work")
        if not cls.TWITTER_ACCESS_TOKEN_SECRET:
            warnings.append("TWITTER_ACCESS_TOKEN_SECRET not set - Twitter features will not work")
        
        return warnings

logging.basicConfig(
    level=Config.LOG_LEVEL,
    format=Config.LOG_FORMAT
)

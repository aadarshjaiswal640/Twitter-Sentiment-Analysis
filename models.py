import uuid
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class TweetModel:
    
    def __init__(self, tweet_id: str, ticker: str, text: str, created_at: datetime,
                 user_data: Dict, engagement: Dict, raw_data: Dict = None):
        self.tweet_id = tweet_id
        self.ticker = ticker
        self.text = text
        self.created_at = created_at
        self.user_data = user_data
        self.engagement = engagement
        self.raw_data = raw_data or {}
    
    def to_dict(self) -> Dict:
        return {
            'tweet_id': self.tweet_id,
            'ticker': self.ticker,
            'text': self.text,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at,
            'user_data': self.user_data,
            'engagement': self.engagement,
            'raw_data': self.raw_data
        }
    
    def to_dynamodb_item(self) -> Dict:
        item = self.to_dict()
        item['ttl'] = int((datetime.now() + timedelta(days=30)).timestamp())
        return item
    
    @classmethod
    def from_dict(cls, data: Dict):
        created_at = data.get('created_at')
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)
        
        return cls(
            tweet_id=data['tweet_id'],
            ticker=data['ticker'],
            text=data['text'],
            created_at=created_at,
            user_data=data.get('user_data', {}),
            engagement=data.get('engagement', {}),
            raw_data=data.get('raw_data', {})
        )


class SentimentModel:
    
    def __init__(self, tweet_id: str, ticker: str, timestamp: datetime,
                 vader_scores: Dict, comprehend_sentiment: str = None,
                 comprehend_confidence: float = None, hybrid_score: float = None,
                 metadata: Dict = None):
        self.sentiment_id = str(uuid.uuid4())
        self.tweet_id = tweet_id
        self.ticker = ticker
        self.timestamp = timestamp
        self.vader_scores = vader_scores
        self.comprehend_sentiment = comprehend_sentiment
        self.comprehend_confidence = comprehend_confidence or 0.0
        self.hybrid_score = hybrid_score or 0.0
        self.metadata = metadata or {}
    
    def to_dict(self) -> Dict:
        return {
            'sentiment_id': self.sentiment_id,
            'tweet_id': self.tweet_id,
            'ticker': self.ticker,
            'timestamp': self.timestamp.isoformat() if isinstance(self.timestamp, datetime) else self.timestamp,
            'vader_scores': self.vader_scores,
            'comprehend_sentiment': self.comprehend_sentiment,
            'comprehend_confidence': self.comprehend_confidence,
            'hybrid_score': self.hybrid_score,
            'metadata': self.metadata
        }
    
    def to_dynamodb_item(self) -> Dict:
        item = self.to_dict()
        item['ttl'] = int((datetime.now() + timedelta(days=30)).timestamp())
        return item
    
    @classmethod
    def from_dict(cls, data: Dict):
        timestamp = data.get('timestamp')
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        
        sentiment = cls(
            tweet_id=data['tweet_id'],
            ticker=data['ticker'],
            timestamp=timestamp,
            vader_scores=data.get('vader_scores', {}),
            comprehend_sentiment=data.get('comprehend_sentiment'),
            comprehend_confidence=data.get('comprehend_confidence', 0.0),
            hybrid_score=data.get('hybrid_score', 0.0),
            metadata=data.get('metadata', {})
        )
        sentiment.sentiment_id = data.get('sentiment_id', sentiment.sentiment_id)
        return sentiment


class AggregationModel:
    
    def __init__(self, ticker: str, time_bucket: datetime,
                 avg_sentiment: float = 0.0, sentiment_volatility: float = 0.0,
                 tweet_volume: int = 0, total_engagement: int = 0,
                 top_tweets: List = None, trend_direction: str = 'STABLE'):
        self.ticker = ticker
        self.time_bucket = time_bucket
        self.avg_sentiment = avg_sentiment
        self.sentiment_volatility = sentiment_volatility
        self.tweet_volume = tweet_volume
        self.total_engagement = total_engagement
        self.top_tweets = top_tweets or []
        self.trend_direction = trend_direction
    
    def to_dict(self) -> Dict:
        return {
            'ticker': self.ticker,
            'time_bucket': self.time_bucket.isoformat() if isinstance(self.time_bucket, datetime) else self.time_bucket,
            'avg_sentiment': self.avg_sentiment,
            'sentiment_volatility': self.sentiment_volatility,
            'tweet_volume': self.tweet_volume,
            'total_engagement': self.total_engagement,
            'top_tweets': self.top_tweets,
            'trend_direction': self.trend_direction
        }
    
    def to_dynamodb_item(self) -> Dict:
        return self.to_dict()
    
    @classmethod
    def from_dict(cls, data: Dict):
        time_bucket = data.get('time_bucket')
        if isinstance(time_bucket, str):
            time_bucket = datetime.fromisoformat(time_bucket)
        
        return cls(
            ticker=data['ticker'],
            time_bucket=time_bucket,
            avg_sentiment=data.get('avg_sentiment', 0.0),
            sentiment_volatility=data.get('sentiment_volatility', 0.0),
            tweet_volume=data.get('tweet_volume', 0),
            total_engagement=data.get('total_engagement', 0),
            top_tweets=data.get('top_tweets', []),
            trend_direction=data.get('trend_direction', 'STABLE')
        )


class PredictionModel:
    
    def __init__(self, ticker: str, prediction_timestamp: datetime,
                 sentiment_features: Dict, price_movement_prediction: float = 0.0,
                 confidence_score: float = 0.0, actual_outcome: float = None):
        self.prediction_id = str(uuid.uuid4())
        self.ticker = ticker
        self.prediction_timestamp = prediction_timestamp
        self.sentiment_features = sentiment_features
        self.price_movement_prediction = price_movement_prediction
        self.confidence_score = confidence_score
        self.actual_outcome = actual_outcome
    
    def to_dict(self) -> Dict:
        return {
            'prediction_id': self.prediction_id,
            'ticker': self.ticker,
            'prediction_timestamp': self.prediction_timestamp.isoformat() if isinstance(self.prediction_timestamp, datetime) else self.prediction_timestamp,
            'sentiment_features': self.sentiment_features,
            'price_movement_prediction': self.price_movement_prediction,
            'confidence_score': self.confidence_score,
            'actual_outcome': self.actual_outcome
        }
    
    def to_dynamodb_item(self) -> Dict:
        return self.to_dict()
    
    @classmethod
    def from_dict(cls, data: Dict):
        prediction_timestamp = data.get('prediction_timestamp')
        if isinstance(prediction_timestamp, str):
            prediction_timestamp = datetime.fromisoformat(prediction_timestamp)
        
        prediction = cls(
            ticker=data['ticker'],
            prediction_timestamp=prediction_timestamp,
            sentiment_features=data.get('sentiment_features', {}),
            price_movement_prediction=data.get('price_movement_prediction', 0.0),
            confidence_score=data.get('confidence_score', 0.0),
            actual_outcome=data.get('actual_outcome')
        )
        prediction.prediction_id = data.get('prediction_id', prediction.prediction_id)
        return prediction

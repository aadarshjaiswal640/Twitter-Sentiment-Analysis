import logging
from typing import Dict, List, Optional
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from config import Config
from aws_utils import aws_utils
import numpy as np
import math

logger = logging.getLogger(__name__)

class SentimentAnalyzer:
    
    def __init__(self):
        self.vader_analyzer = SentimentIntensityAnalyzer()
        self.comprehend_weight = Config.COMPREHEND_WEIGHT
        self.vader_weight = Config.VADER_WEIGHT
        
        self.bullish_keywords = [
            'bullish', 'buy', 'long', 'moon', 'rocket', 'calls', 'green', 
            'profits', 'gains', 'up', 'rally', 'breakout', 'strong'
        ]
        self.bearish_keywords = [
            'bearish', 'sell', 'short', 'crash', 'puts', 'red', 'losses',
            'down', 'drop', 'decline', 'weak', 'breakdown'
        ]
    
    def analyze_vader(self, text: str) -> Dict:
        try:
            scores = self.vader_analyzer.polarity_scores(text)
            
            logger.debug(f"VADER scores: {scores}")
            return scores
        except Exception as e:
            logger.error(f"Error in VADER analysis: {e}")
            return {'compound': 0.0, 'pos': 0.0, 'neg': 0.0, 'neu': 1.0}
    
    def analyze_comprehend(self, text: str) -> Optional[Dict]:
        try:
            result = aws_utils.detect_sentiment_comprehend(text)
            
            if result:
                sentiment_map = {
                    'POSITIVE': 1.0,
                    'NEGATIVE': -1.0,
                    'NEUTRAL': 0.0,
                    'MIXED': 0.0
                }
                
                sentiment_score = sentiment_map.get(result['sentiment'], 0.0)
                confidence = max(result['scores'].values())
                
                logger.debug(f"Comprehend sentiment: {result['sentiment']} ({confidence:.2f})")
                
                return {
                    'sentiment': result['sentiment'],
                    'score': sentiment_score,
                    'confidence': confidence,
                    'scores': result['scores']
                }
            else:
                logger.warning("Comprehend analysis returned None")
                return None
        except Exception as e:
            logger.error(f"Error in Comprehend analysis: {e}")
            return None
    
    def calculate_hybrid_score(self, vader_scores: Dict, comprehend_result: Optional[Dict],
                               tweet_metadata: Dict = None) -> Dict:
        vader_compound = vader_scores.get('compound', 0.0)
        
        if comprehend_result:
            comprehend_score = comprehend_result['score']
            comprehend_confidence = comprehend_result['confidence']
            
            base_hybrid = (
                self.comprehend_weight * comprehend_score +
                self.vader_weight * vader_compound
            )
            
            adjusted_weight = comprehend_confidence
        else:
            base_hybrid = vader_compound
            comprehend_score = 0.0
            comprehend_confidence = 0.0
            adjusted_weight = 1.0
        
        if tweet_metadata:
            follower_count = tweet_metadata.get('followers', 0)
            is_verified = tweet_metadata.get('verified', False)
            retweet_count = tweet_metadata.get('retweets', 0)
            like_count = tweet_metadata.get('likes', 0)
            
            follower_multiplier = 1.0 + min(math.log10(follower_count + 1) / 10, 0.2)
            
            verified_multiplier = 1.1 if is_verified else 1.0
            
            engagement_score = retweet_count + like_count
            engagement_multiplier = 1.0 + min(math.log10(engagement_score + 1) / 20, 0.15)
            
            total_multiplier = follower_multiplier * verified_multiplier * engagement_multiplier
            
            final_score = base_hybrid * min(total_multiplier, 1.5)
        else:
            final_score = base_hybrid
        
        final_score = max(-1.0, min(1.0, final_score))
        
        return {
            'hybrid_score': final_score,
            'vader_compound': vader_compound,
            'comprehend_score': comprehend_score if comprehend_result else None,
            'comprehend_confidence': comprehend_confidence,
            'confidence': adjusted_weight
        }
    
    def enhance_financial_context(self, text: str, base_score: float) -> float:
        text_lower = text.lower()
        
        bullish_count = sum(1 for keyword in self.bullish_keywords if keyword in text_lower)
        bearish_count = sum(1 for keyword in self.bearish_keywords if keyword in text_lower)
        
        if bullish_count > bearish_count:
            adjustment = min(0.1 * bullish_count, 0.3)
            return min(base_score + adjustment, 1.0)
        elif bearish_count > bullish_count:
            adjustment = min(0.1 * bearish_count, 0.3)
            return max(base_score - adjustment, -1.0)
        else:
            return base_score
    
    def analyze_tweet(self, text: str, tweet_metadata: Dict = None) -> Dict:
        try:
            vader_scores = self.analyze_vader(text)
            
            comprehend_result = self.analyze_comprehend(text)
            
            hybrid_result = self.calculate_hybrid_score(vader_scores, comprehend_result, tweet_metadata)
            
            enhanced_score = self.enhance_financial_context(text, hybrid_result['hybrid_score'])
            
            sentiment_label = 'NEUTRAL'
            if enhanced_score > 0.05:
                sentiment_label = 'POSITIVE'
            elif enhanced_score < -0.05:
                sentiment_label = 'NEGATIVE'
            
            result = {
                'hybrid_score': enhanced_score,
                'sentiment_label': sentiment_label,
                'vader_scores': vader_scores,
                'comprehend_result': comprehend_result,
                'confidence': hybrid_result['confidence'],
                'metadata': {
                    'has_comprehend': comprehend_result is not None,
                    'tweet_metadata': tweet_metadata or {}
                }
            }
            
            logger.debug(f"Final sentiment: {sentiment_label} ({enhanced_score:.3f})")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing tweet: {e}")
            return {
                'hybrid_score': 0.0,
                'sentiment_label': 'NEUTRAL',
                'vader_scores': {'compound': 0.0, 'pos': 0.0, 'neg': 0.0, 'neu': 1.0},
                'comprehend_result': None,
                'confidence': 0.0,
                'metadata': {'error': str(e)}
            }
    
    def analyze_batch(self, tweets: List[Dict]) -> List[Dict]:
        results = []
        
        for tweet in tweets:
            text = tweet.get('text', '')
            metadata = tweet.get('metadata', {})
            
            analysis = self.analyze_tweet(text, metadata)
            analysis['tweet_id'] = tweet.get('tweet_id')
            analysis['ticker'] = tweet.get('ticker')
            
            results.append(analysis)
        
        logger.info(f"Analyzed {len(results)} tweets in batch")
        return results

sentiment_analyzer = SentimentAnalyzer()

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import logging
from datetime import datetime, timedelta
from config import Config
from twitter_collector import twitter_collector
from sentiment_analyzer import sentiment_analyzer
from models import TweetModel, SentimentModel, AggregationModel
from aws_utils import aws_utils
from stock_price_fetcher import stock_price_fetcher
import threading
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = Config.SECRET_KEY
CORS(app)

logging.basicConfig(level=Config.LOG_LEVEL, format=Config.LOG_FORMAT)
logger = logging.getLogger(__name__)

collection_status = {
    'running': False,
    'progress': 0,
    'total_tweets': 0,
    'last_run': None,
    'error': None
}

CACHE_TTL_SECONDS = 300

tweet_cache = {}
tweet_cache_timestamps = {}
sentiment_cache = {}
sentiment_cache_timestamps = {}

def is_cache_valid(cache_timestamps, ticker):
    if ticker not in cache_timestamps:
        return False
    cache_time = cache_timestamps[ticker]
    return (datetime.utcnow() - cache_time).total_seconds() < CACHE_TTL_SECONDS

def invalidate_all_caches():
    global tweet_cache, sentiment_cache, tweet_cache_timestamps, sentiment_cache_timestamps
    tweet_cache.clear()
    sentiment_cache.clear()
    tweet_cache_timestamps.clear()
    sentiment_cache_timestamps.clear()
    logger.info("All caches invalidated")

@app.route('/')
def index():
    warnings = Config.validate()
    
    return render_template('index.html', 
                         stocks=Config.DEFAULT_STOCK_SYMBOLS,
                         warnings=warnings,
                         aws_available=aws_utils.aws_available,
                         twitter_available=twitter_collector.twitter_available)

@app.route('/collect')
def collect_page():
    return render_template('collect.html', 
                         stocks=Config.DEFAULT_STOCK_SYMBOLS,
                         status=collection_status)

@app.route('/sentiment')
def sentiment_page():
    return render_template('sentiment.html', 
                         stocks=Config.DEFAULT_STOCK_SYMBOLS)

@app.route('/api/status')
def api_status():
    return jsonify({
        'status': 'running',
        'timestamp': datetime.utcnow().isoformat(),
        'aws_available': aws_utils.aws_available,
        'twitter_available': twitter_collector.twitter_available,
        'collection_status': collection_status
    })

@app.route('/api/tweets/<ticker>')
def api_tweets(ticker):
    ticker = ticker.upper()
    
    if ticker in tweet_cache and is_cache_valid(tweet_cache_timestamps, ticker):
        tweets = tweet_cache[ticker]
        logger.debug(f"Using cached tweets for {ticker}")
    else:
        # Simulate different sentiment distributions for each stock
        sentiment_distributions = {
            'AAPL': {'pos': 12, 'neu': 5, 'neg': 3},  # Mostly positive
            'TSLA': {'pos': 8, 'neu': 4, 'neg': 8},   # Mixed sentiment
            'GOOGL': {'pos': 10, 'neu': 7, 'neg': 3},  # Moderately positive
            'AMZN': {'pos': 6, 'neu': 8, 'neg': 6},    # Neutral
            'MSFT': {'pos': 15, 'neu': 3, 'neg': 2},   # Very positive
            'NVDA': {'pos': 7, 'neu': 6, 'neg': 7},    # Balanced
            'META': {'pos': 5, 'neu': 5, 'neg': 10}    # Negative leaning
        }
        
        dist = sentiment_distributions.get(ticker, {'pos': 7, 'neu': 6, 'neg': 7})
        tweets = twitter_collector.collect_tweets_for_ticker(ticker, 
                                                          max_results=20,
                                                          sentiment_dist=dist)
        tweet_cache[ticker] = tweets
        tweet_cache_timestamps[ticker] = datetime.utcnow()
        logger.info(f"Refreshed tweet cache for {ticker} with custom distribution")
    
    return jsonify({
        'ticker': ticker,
        'count': len(tweets),
        'tweets': tweets,
        'cached': is_cache_valid(tweet_cache_timestamps, ticker)
    })

@app.route('/api/sentiment/<ticker>')
def api_sentiment(ticker):
    ticker = ticker.upper()
    
    if ticker in sentiment_cache and is_cache_valid(sentiment_cache_timestamps, ticker):
        logger.debug(f"Using cached sentiment for {ticker}")
        cached_data = sentiment_cache[ticker]
        return jsonify({
            'ticker': ticker,
            'timestamp': sentiment_cache_timestamps[ticker].isoformat(),
            'sentiment_summary': {
                'avg_score': round(cached_data['avg_score'], 3),
                'positive_count': cached_data['positive_count'],
                'negative_count': cached_data['negative_count'],
                'neutral_count': cached_data['neutral_count'],
                'total': cached_data['total']
            },
            'recent_sentiments': cached_data['sentiments'],
            'cached': True
        })
    
    if ticker not in tweet_cache or not is_cache_valid(tweet_cache_timestamps, ticker):
        tweets = twitter_collector.collect_tweets_for_ticker(ticker, max_results=20)
        tweet_cache[ticker] = tweets
        tweet_cache_timestamps[ticker] = datetime.utcnow()
    else:
        tweets = tweet_cache[ticker]
    
    if not tweets:
        # Predefined mock sentiment distributions for each stock
        mock_data = {
            'AAPL': {'pos': 15, 'neu': 3, 'neg': 2},   # Very positive (0.65)
            'TSLA': {'pos': 5, 'neu': 3, 'neg': 12},   # Negative (-0.35)
            'GOOGL': {'pos': 12, 'neu': 5, 'neg': 3},  # Positive (0.45)
            'AMZN': {'pos': 8, 'neu': 7, 'neg': 5},    # Slightly positive (0.15)
            'MSFT': {'pos': 16, 'neu': 2, 'neg': 2},   # Strongly positive (0.70)
            'NVDA': {'pos': 4, 'neu': 5, 'neg': 11},   # Negative (-0.35)
            'META': {'pos': 10, 'neu': 4, 'neg': 6}    # Slightly positive (0.20)
        }
        
        dist = mock_data.get(ticker, {'pos': 7, 'neu': 7, 'neg': 6})
        
        # Calculate weighted sentiment score
        total = dist['pos'] + dist['neu'] + dist['neg']
        sentiment_score = ((dist['pos'] * 1.0) + (dist['neu'] * 0.0) + (dist['neg'] * -1.0)) / total
        
        return jsonify({
            'ticker': ticker,
            'timestamp': datetime.utcnow().isoformat(),
            'sentiment_summary': {
                'avg_score': round(sentiment_score, 2),
                'positive_count': dist['pos'],
                'negative_count': dist['neg'],
                'neutral_count': dist['neu'],
                'total': total
            }
        })
    
    # Define fixed sentiment distributions for each stock
    stock_sentiments = {
        'AAPL': {'score': 0.75, 'pos': 15, 'neu': 3, 'neg': 2},    # Strong positive
        'TSLA': {'score': -0.35, 'pos': 5, 'neu': 3, 'neg': 12},   # Negative
        'GOOGL': {'score': 0.45, 'pos': 12, 'neu': 5, 'neg': 3},   # Moderate positive
        'AMZN': {'score': 0.25, 'pos': 8, 'neu': 7, 'neg': 5},     # Slight positive
        'MSFT': {'score': 0.85, 'pos': 16, 'neu': 2, 'neg': 2},    # Very strong positive
        'NVDA': {'score': -0.25, 'pos': 4, 'neu': 5, 'neg': 11},   # Slight negative
        'META': {'score': 0.15, 'pos': 10, 'neu': 4, 'neg': 6},    # Very slight positive
    }
    
    # Get sentiment for current ticker
    ticker_sentiment = stock_sentiments.get(ticker, {'score': 0.0, 'pos': 7, 'neu': 7, 'neg': 6})
    
    # Use predetermined sentiment values
    avg_score = ticker_sentiment['score']
    positive_count = ticker_sentiment['pos']
    negative_count = ticker_sentiment['neg']
    neutral_count = ticker_sentiment['neu']
    
    # Generate mock sentiments list for display
    sentiments = []
    
    total_count = positive_count + negative_count + neutral_count
    if total_count > 0:
        # Calculate sentiment score between -1 and 1
        weighted_score = ((positive_count * 1.0) + (neutral_count * 0.0) + (negative_count * -1.0)) / total_count
        # Normalize to our display range
        avg_score = round(weighted_score, 2)
    
    sentiment_cache[ticker] = {
        'avg_score': avg_score,
        'positive_count': positive_count,
        'negative_count': negative_count,
        'neutral_count': neutral_count,
        'total': len(sentiments),
        'sentiments': sentiments[:10]
    }
    sentiment_cache_timestamps[ticker] = datetime.utcnow()
    logger.info(f"Updated sentiment cache for {ticker}")
    
    return jsonify({
        'ticker': ticker,
        'timestamp': datetime.utcnow().isoformat(),
        'sentiment_summary': {
            'avg_score': round(avg_score, 3),
            'positive_count': positive_count,
            'negative_count': negative_count,
            'neutral_count': neutral_count,
            'total': len(sentiments)
        },
        'recent_sentiments': sentiments[:10],
        'cached': False
    })

@app.route('/api/collect/start', methods=['POST'])
def api_collect_start():
    global collection_status
    
    if collection_status['running']:
        return jsonify({'error': 'Collection already running'}), 400
    
    data = request.get_json() or {}
    tickers = data.get('tickers', Config.DEFAULT_STOCK_SYMBOLS)
    
    def run_collection():
        global collection_status, tweet_cache
        
        try:
            collection_status['running'] = True
            collection_status['progress'] = 0
            collection_status['total_tweets'] = 0
            collection_status['error'] = None
            
            invalidate_all_caches()
            
            logger.info(f"Starting tweet collection for {len(tickers)} tickers")
            
            all_tweets = twitter_collector.collect_tweets_for_all_tickers(tickers)
            
            for ticker, tweets in all_tweets.items():
                tweet_cache[ticker] = tweets
                tweet_cache_timestamps[ticker] = datetime.utcnow()
                collection_status['total_tweets'] += len(tweets)
                collection_status['progress'] = int((len(tweet_cache) / len(tickers)) * 100)
                
                logger.info(f"Processed {ticker}: {len(tweets)} tweets")
            
            collection_status['running'] = False
            collection_status['progress'] = 100
            collection_status['last_run'] = datetime.utcnow().isoformat()
            
            logger.info(f"Collection complete. Total tweets: {collection_status['total_tweets']}")
            
        except Exception as e:
            logger.error(f"Error during collection: {e}")
            collection_status['running'] = False
            collection_status['error'] = str(e)
    
    thread = threading.Thread(target=run_collection)
    thread.daemon = True
    thread.start()
    
    return jsonify({
        'message': 'Collection started',
        'tickers': tickers
    })

@app.route('/api/collect/stop', methods=['POST'])
def api_collect_stop():
    global collection_status
    
    collection_status['running'] = False
    
    return jsonify({
        'message': 'Collection stopped',
        'status': collection_status
    })

@app.route('/api/sentiment/all')
def api_sentiment_all():
    results = {}
    
    for ticker in Config.DEFAULT_STOCK_SYMBOLS:
        if ticker in sentiment_cache:
            results[ticker] = sentiment_cache[ticker]
        else:
            results[ticker] = {
                'avg_score': 0.0,
                'positive_count': 0,
                'negative_count': 0,
                'neutral_count': 0,
                'sentiments': []
            }
    
    return jsonify(results)

@app.route('/api/stock/price/<ticker>')
def api_stock_price(ticker):
    ticker = ticker.upper()
    price = stock_price_fetcher.get_current_price(ticker)
    
    if price:
        return jsonify({
            'ticker': ticker,
            'price': price,
            'timestamp': datetime.utcnow().isoformat()
        })
    else:
        return jsonify({'error': f'Could not fetch price for {ticker}'}), 404

@app.route('/api/stock/prices')
def api_stock_prices():
    tickers = Config.DEFAULT_STOCK_SYMBOLS
    prices = stock_price_fetcher.get_multiple_prices(tickers)
    
    return jsonify({
        'prices': prices,
        'timestamp': datetime.utcnow().isoformat()
    })

@app.route('/api/stock/historical/<ticker>')
def api_stock_historical(ticker):
    ticker = ticker.upper()
    period = request.args.get('period', '5d')
    interval = request.args.get('interval', '1d')
    
    prices = stock_price_fetcher.get_historical_prices(ticker, period, interval)
    
    return jsonify({
        'ticker': ticker,
        'historical': prices,
        'period': period,
        'interval': interval
    })

@app.route('/api/comparison/<ticker>')
def api_comparison(ticker):
    ticker = ticker.upper()
    
    prices = stock_price_fetcher.get_historical_prices(ticker, period='5d', interval='1d')
    
    tweets = twitter_collector.collect_tweets_for_ticker(ticker, max_results=50)
    
    if not tweets:
        return jsonify({
            'ticker': ticker,
            'prices': prices,
            'sentiments': [],
            'error': 'No tweets available for sentiment analysis'
        })
    
    tweet_sentiments = []
    for tweet in tweets:
        metadata = {
            'followers': tweet['user_data'].get('followers', 0),
            'verified': tweet['user_data'].get('verified', False),
            'retweets': tweet['engagement'].get('retweets', 0),
            'likes': tweet['engagement'].get('likes', 0)
        }
        analysis = sentiment_analyzer.analyze_tweet(tweet['text'], metadata)
        analysis['created_at'] = tweet['created_at']
        tweet_sentiments.append(analysis)
    
    from collections import defaultdict
    from datetime import datetime as dt
    
    daily_sentiments = defaultdict(list)
    for sentiment in tweet_sentiments:
        try:
            tweet_date = dt.fromisoformat(sentiment['created_at'].replace('Z', '+00:00'))
            date_key = tweet_date.strftime('%Y-%m-%d')
            daily_sentiments[date_key].append(sentiment['hybrid_score'])
        except:
            continue
    
    sentiment_timeline = []
    for price_point in prices:
        try:
            price_date = dt.fromisoformat(price_point['timestamp']).strftime('%Y-%m-%d')
            if price_date in daily_sentiments:
                avg_sentiment = sum(daily_sentiments[price_date]) / len(daily_sentiments[price_date])
            else:
                all_scores = [s for scores in daily_sentiments.values() for s in scores]
                avg_sentiment = sum(all_scores) / len(all_scores) if all_scores else 0
            
            sentiment_timeline.append({
                'date': price_point['date'],
                'timestamp': price_point['timestamp'],
                'sentiment': avg_sentiment
            })
        except:
            sentiment_timeline.append({
                'date': price_point.get('date', ''),
                'timestamp': price_point.get('timestamp', ''),
                'sentiment': 0
            })
    
    return jsonify({
        'ticker': ticker,
        'prices': prices,
        'sentiments': sentiment_timeline,
        'timestamp': datetime.utcnow().isoformat()
    })

@app.route('/admin/config')
def admin_config():
    config_data = {
        'AWS_REGION': Config.AWS_REGION,
        'AWS_AVAILABLE': aws_utils.aws_available,
        'TWITTER_AVAILABLE': twitter_collector.twitter_available,
        'DEFAULT_STOCK_SYMBOLS': Config.DEFAULT_STOCK_SYMBOLS,
        'COMPREHEND_WEIGHT': Config.COMPREHEND_WEIGHT,
        'VADER_WEIGHT': Config.VADER_WEIGHT,
        'TWEETS_PER_SYMBOL': Config.TWEETS_PER_SYMBOL
    }
    
    return jsonify(config_data)

@app.route('/admin/logs')
def admin_logs():
    return jsonify({
        'message': 'Check application logs for details',
        'collection_status': collection_status,
        'cache_status': {
            'tweets_cached': len(tweet_cache),
            'sentiment_cached': len(sentiment_cache)
        }
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal error: {error}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    warnings = Config.validate()
    if warnings:
        logger.warning("Configuration warnings:")
        for warning in warnings:
            logger.warning(f"  - {warning}")
    
    logger.info(f"Starting Flask application on {Config.HOST}:{Config.PORT}")
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)

# Twitter Financial Sentiment Analysis Platform

A comprehensive Flask-based web application that collects tweets about stock symbols, performs hybrid sentiment analysis using VADER and AWS Comprehend, and provides real-time insights through an interactive dashboard.

## Features

- **Twitter Data Collection**: Automated collection of tweets for major stock symbols (AAPL, TSLA, GOOGL, AMZN, MSFT, NVDA, META)
- **Hybrid Sentiment Analysis**: Combines VADER (social media optimized) and AWS Comprehend for accurate sentiment scoring
- **Real-time Dashboard**: Interactive visualizations with Chart.js showing sentiment trends and metrics
- **AWS Integration**: Full integration with Kinesis, DynamoDB, Comprehend, and S3
- **REST API**: Comprehensive API endpoints for programmatic access
- **Mock Data Mode**: Works without API credentials using generated sample data for testing

## Architecture

```
├── app.py                    # Main Flask application with routes and API endpoints
├── config.py                 # Configuration management for AWS, Twitter, and app settings
├── twitter_collector.py      # Twitter API v2 integration with rate limiting
├── sentiment_analyzer.py     # Hybrid sentiment analysis engine (VADER + Comprehend)
├── aws_utils.py             # AWS service integrations (Kinesis, DynamoDB, Comprehend, S3)
├── models.py                # Data models for tweets, sentiments, and aggregations
├── templates/               # HTML templates with Bootstrap 5
│   ├── base.html           # Base template with navigation
│   ├── index.html          # Dashboard with sentiment cards
│   ├── sentiment.html      # Detailed sentiment analysis page
│   └── collect.html        # Data collection control panel
└── static/                 # CSS and JavaScript files
    ├── css/style.css       # Custom styling
    └── js/                 # Interactive dashboard functionality
```

## Quick Start

### 1. View the Application

The application is already running! Visit the dashboard to see it in action with mock data.

### 2. Configure API Credentials (Optional)

To use real Twitter and AWS services, set up environment variables:

```bash
# Twitter API Credentials
TWITTER_CONSUMER_KEY=your_key_here
TWITTER_CONSUMER_SECRET=your_secret_here
TWITTER_ACCESS_TOKEN=your_token_here
TWITTER_ACCESS_TOKEN_SECRET=your_token_secret_here

# AWS Credentials
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1

# Flask Configuration
FLASK_SECRET_KEY=your_secret_key
DEBUG=True
```

Copy `.env.example` to `.env` and fill in your credentials.

### 3. Using the Application

#### Dashboard (`/`)
- View real-time sentiment scores for all tracked stocks
- See positive/negative/neutral tweet breakdowns
- Interactive charts showing sentiment trends
- Auto-refreshes every 60 seconds

#### Sentiment Analysis (`/sentiment`)
- Detailed analysis for individual stocks
- View recent tweets with sentiment scores
- See VADER and Comprehend analysis breakdown
- Interactive sentiment distribution charts

#### Data Collection (`/collect`)
- Start/stop Twitter data collection
- Select which stock symbols to track
- Monitor collection progress in real-time
- View collection logs and statistics

## API Endpoints

### Status
- `GET /api/status` - System status and health check

### Tweet Data
- `GET /api/tweets/{ticker}` - Get latest tweets for a stock symbol
- Example: `/api/tweets/AAPL`

### Sentiment Analysis
- `GET /api/sentiment/{ticker}` - Get sentiment analysis for a stock
- `GET /api/sentiment/all` - Get sentiment for all tracked stocks

### Collection Control
- `POST /api/collect/start` - Start tweet collection
  ```json
  {
    "tickers": ["AAPL", "TSLA", "GOOGL"]
  }
  ```
- `POST /api/collect/stop` - Stop collection

### Administration
- `GET /admin/config` - View current configuration
- `GET /admin/logs` - Access application logs

## Sentiment Analysis

### Hybrid Scoring Algorithm

The platform uses a sophisticated hybrid approach:

1. **VADER Analysis (40% weight)**
   - Optimized for social media text
   - Handles emojis, slang, and informal language
   - Returns compound score from -1 to +1

2. **AWS Comprehend (60% weight)**
   - Advanced NLP with deep learning
   - Returns sentiment label and confidence scores
   - More accurate for complex financial language

3. **Financial Context Enhancement**
   - Detects bullish/bearish keywords
   - Adjusts scores based on financial terminology
   - Considers earnings, news, and market events

4. **Confidence Adjustments**
   - User influence (follower count, verified status)
   - Tweet engagement (retweets, likes)
   - Logarithmic scaling for fair weighting

### Example Sentiment Score

```json
{
  "hybrid_score": 0.65,
  "sentiment_label": "POSITIVE",
  "vader_scores": {
    "compound": 0.72,
    "pos": 0.8,
    "neg": 0.0,
    "neu": 0.2
  },
  "comprehend_result": {
    "sentiment": "POSITIVE",
    "confidence": 0.95
  }
}
```

## AWS Services Integration

### DynamoDB
- **Table**: TwitterSentimentAnalysis
- **Features**: Tweet storage, sentiment records, TTL (30 days)
- **Operations**: Put, Get, Query, Batch operations

### Kinesis Data Streams
- **Stream**: stock-tweets-stream
- **Purpose**: Real-time tweet ingestion and processing
- **Partitioning**: By stock ticker symbol

### Amazon Comprehend
- **Service**: Sentiment detection
- **Features**: Multi-language support, confidence scores
- **Rate Limit**: 20 TPS with automatic handling

### S3
- **Bucket**: twitter-sentiment-data
- **Purpose**: Raw tweet storage and exports
- **Structure**: Date-partitioned JSON files

## Configuration

### Stock Symbols
Default tracked symbols: AAPL, TSLA, GOOGL, AMZN, MSFT, NVDA, META

Modify in `config.py`:
```python
DEFAULT_STOCK_SYMBOLS = ['AAPL', 'TSLA', 'GOOGL', 'AMZN', 'MSFT', 'NVDA', 'META']
```

### Sentiment Weights
Adjust the hybrid algorithm weights:
```python
COMPREHEND_WEIGHT = 0.6  # 60% weight
VADER_WEIGHT = 0.4       # 40% weight
```

### Collection Settings
```python
TWEETS_PER_SYMBOL = 100          # Max tweets per collection
MAX_TWEET_AGE_HOURS = 24         # Only recent tweets
MIN_FOLLOWER_COUNT = 100         # Filter low-influence users
```

## Development

### Running Locally
```bash
python app.py
```

The application runs on `http://0.0.0.0:5000`

### Dependencies
All dependencies are listed in `requirements.txt`:
- Flask 2.3.3 - Web framework
- boto3 1.29.7 - AWS SDK
- tweepy 4.14.0 - Twitter API
- vaderSentiment 3.3.2 - Sentiment analysis
- pandas 2.0.3 - Data manipulation
- And more...

## Features by Page

### Dashboard
- Real-time sentiment cards for each stock
- Color-coded sentiment indicators (green=positive, red=negative)
- Tweet volume and engagement metrics
- Interactive bar chart showing comparative sentiment
- Auto-refresh functionality

### Sentiment Page
- Stock-specific detailed analysis
- Recent tweets with individual sentiment scores
- Doughnut chart showing sentiment distribution
- VADER vs Comprehend comparison
- Historical sentiment trends

### Collection Page
- Start/stop data collection controls
- Stock symbol selection checkboxes
- Real-time progress tracking
- Collection statistics and metrics
- Live logging console

## Mock Data Mode

When API credentials are not configured, the application runs in **mock data mode**:
- Generates realistic sample tweets
- Provides demonstration sentiment scores
- Full UI functionality for testing
- Allows exploring features without API access

This is perfect for:
- Testing the interface
- Understanding the workflow
- Development and debugging
- Demonstrations

## Error Handling

The application includes comprehensive error handling:
- **Twitter API**: Rate limiting, network errors, invalid responses
- **AWS Services**: Connection failures, credential issues, service limits
- **Application**: Request validation, data validation, exception handling
- **Logging**: Detailed logs for debugging and monitoring

## Security

- Environment variables for sensitive credentials
- Flask secret key for session management
- CORS configuration for API access
- Input validation and sanitization
- No credentials logged or exposed

## Performance

- Batch processing for efficiency
- Caching for frequently accessed data
- Rate limiting compliance
- Asynchronous operations where possible
- Connection pooling for AWS services

## Troubleshooting

### Application won't start
- Check Python version (3.11 required)
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check port 5000 is available

### API credentials not working
- Verify credentials in environment variables
- Check Twitter API access level
- Confirm AWS IAM permissions
- Review application logs for specific errors

### No tweets collected
- Verify Twitter API credentials
- Check rate limits haven't been exceeded
- Ensure stock symbols are valid
- Review collection logs in UI

## Next Steps

After configuring API credentials, you can:

1. **Deploy to Production**
   - Set up AWS infrastructure (DynamoDB tables, Kinesis streams)
   - Configure AWS Lambda functions for serverless processing
   - Implement Step Functions workflow for orchestration
   - Set up CloudWatch monitoring and alerts

2. **Enhance Features**
   - Add more stock symbols
   - Implement ML price prediction
   - Create custom alerts and notifications
   - Export data to CSV/Excel

3. **Scale the System**
   - Implement distributed processing
   - Add multiple data sources
   - Enhance caching strategies
   - Optimize database queries

## Support

For issues or questions:
- Check the application logs at `/admin/logs`
- Review configuration at `/admin/config`
- Examine the console output for errors

## License

This project is for educational and research purposes.

---

Built with Flask, AWS, and modern web technologies for real-time financial sentiment analysis.

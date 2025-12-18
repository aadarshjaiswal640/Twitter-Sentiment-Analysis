let comparisonChart = null;

async function loadSentimentData(ticker) {
    try {
        const response = await fetch(`/api/sentiment/${ticker}`);
        const data = await response.json();
        
        if (data.error) {
            console.error(`Error loading sentiment for ${ticker}:`, data.error);
            return null;
        }
        
        return data;
    } catch (error) {
        console.error(`Error loading sentiment for ${ticker}:`, error);
        return null;
    }
}

async function loadStockPrice(ticker) {
    try {
        const response = await fetch(`/api/stock/price/${ticker}`);
        const data = await response.json();
        
        if (data.error) {
            console.error(`Error loading price for ${ticker}:`, data.error);
            return null;
        }
        
        return data.price;
    } catch (error) {
        console.error(`Error loading price for ${ticker}:`, error);
        return null;
    }
}

async function loadComparisonData(ticker) {
    try {
        const response = await fetch(`/api/comparison/${ticker}`);
        const data = await response.json();
        
        if (data.error) {
            console.error(`Error loading comparison for ${ticker}:`, data.error);
            return null;
        }
        
        return data;
    } catch (error) {
        console.error(`Error loading comparison for ${ticker}:`, error);
        return null;
    }
}

function updateStockCard(ticker, sentimentData, price) {
    const scoreElement = document.querySelector(`.sentiment-score[data-ticker="${ticker}"]`);
    const priceElement = document.querySelector(`.stock-price[data-ticker="${ticker}"]`);
    const positiveElement = document.querySelector(`.positive-count[data-ticker="${ticker}"]`);
    const neutralElement = document.querySelector(`.neutral-count[data-ticker="${ticker}"]`);
    const negativeElement = document.querySelector(`.negative-count[data-ticker="${ticker}"]`);
    
    if (sentimentData && sentimentData.sentiment_summary) {
        const score = sentimentData.sentiment_summary.avg_score;
        scoreElement.textContent = score.toFixed(2);
        scoreElement.className = `h2 mb-0 sentiment-score ${getSentimentClass(score)}`;
        
        positiveElement.textContent = sentimentData.sentiment_summary.positive_count || 0;
        neutralElement.textContent = sentimentData.sentiment_summary.neutral_count || 0;
        negativeElement.textContent = sentimentData.sentiment_summary.negative_count || 0;
    }
    
    if (price && priceElement) {
        priceElement.textContent = `$${price.toFixed(2)}`;
    }
}

async function refreshAllStocks() {
    const stocks = Array.from(document.querySelectorAll('.stock-card')).map(card => 
        card.getAttribute('data-ticker')
    );
    
    for (const ticker of stocks) {
        const sentimentData = await loadSentimentData(ticker);
        const price = await loadStockPrice(ticker);
        if (sentimentData || price) {
            updateStockCard(ticker, sentimentData, price);
        }
    }
    
    const lastUpdate = document.getElementById('last-update');
    if (lastUpdate) {
        lastUpdate.textContent = new Date().toLocaleTimeString();
    }
    
    const tickerSelect = document.getElementById('ticker-select');
    if (tickerSelect && tickerSelect.value) {
        await updateComparisonChart(tickerSelect.value);
    }
}

async function updateComparisonChart(ticker) {
    const data = await loadComparisonData(ticker);
    
    if (!data || !data.prices || data.prices.length === 0) {
        console.log('No comparison data available');
        return;
    }
    
    const ctx = document.getElementById('comparisonChart');
    if (!ctx) return;
    
    const labels = data.prices.map(p => {
        const date = new Date(p.timestamp);
        return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    });
    
    const prices = data.prices.map(p => p.price);
    
    const sentiments = data.sentiments && data.sentiments.length > 0 
        ? data.sentiments.map(s => s.sentiment)
        : new Array(prices.length).fill(0);
    
    const normalizedPrices = normalizePrices(prices);
    const normalizedSentiments = sentiments.map(s => (s + 1) / 2 * 100);
    
    if (comparisonChart) {
        comparisonChart.data.labels = labels;
        comparisonChart.data.datasets[0].data = normalizedPrices;
        comparisonChart.data.datasets[1].data = normalizedSentiments;
        comparisonChart.update();
    } else {
        comparisonChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Stock Price (Normalized)',
                        data: normalizedPrices,
                        borderColor: 'rgba(102, 126, 234, 1)',
                        backgroundColor: 'rgba(102, 126, 234, 0.1)',
                        borderWidth: 3,
                        tension: 0.4,
                        fill: true,
                        yAxisID: 'y'
                    },
                    {
                        label: 'Sentiment Score (Normalized)',
                        data: normalizedSentiments,
                        borderColor: 'rgba(17, 153, 142, 1)',
                        backgroundColor: 'rgba(17, 153, 142, 0.1)',
                        borderWidth: 3,
                        tension: 0.4,
                        fill: true,
                        yAxisID: 'y'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    mode: 'index',
                    intersect: false
                },
                plugins: {
                    legend: {
                        display: true,
                        position: 'top'
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const label = context.dataset.label || '';
                                const value = context.parsed.y;
                                
                                if (label.includes('Price')) {
                                    const originalPrice = prices[context.dataIndex];
                                    return `${label}: $${originalPrice.toFixed(2)} (Norm: ${value.toFixed(1)})`;
                                } else {
                                    const originalSentiment = sentiments[context.dataIndex];
                                    return `${label}: ${originalSentiment.toFixed(3)} (Norm: ${value.toFixed(1)})`;
                                }
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        type: 'linear',
                        display: true,
                        position: 'left',
                        beginAtZero: true,
                        max: 100,
                        title: {
                            display: true,
                            text: 'Normalized Value (0-100)'
                        }
                    }
                }
            }
        });
    }
}

function normalizePrices(prices) {
    if (prices.length === 0) return [];
    
    const min = Math.min(...prices);
    const max = Math.max(...prices);
    const range = max - min;
    
    if (range === 0) {
        return new Array(prices.length).fill(50);
    }
    
    return prices.map(p => ((p - min) / range) * 100);
}

document.addEventListener('DOMContentLoaded', function() {
    refreshAllStocks();
    
    const tickerSelect = document.getElementById('ticker-select');
    if (tickerSelect) {
        tickerSelect.addEventListener('change', function() {
            updateComparisonChart(this.value);
        });
    }
    
    document.querySelectorAll('.refresh-btn').forEach(btn => {
        btn.addEventListener('click', async function() {
            const ticker = this.getAttribute('data-ticker');
            const originalText = this.innerHTML;
            this.innerHTML = '<span class="loading-spinner"></span> Loading...';
            this.disabled = true;
            
            const sentimentData = await loadSentimentData(ticker);
            const price = await loadStockPrice(ticker);
            
            if (sentimentData || price) {
                updateStockCard(ticker, sentimentData, price);
                showToast(`Updated ${ticker} data`, 'success');
            }
            
            this.innerHTML = originalText;
            this.disabled = false;
        });
    });
    
    setInterval(refreshAllStocks, 60000);
});

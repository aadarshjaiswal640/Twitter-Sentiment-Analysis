let distributionChart = null;

async function loadTickerSentiment(ticker) {
    try {
        const response = await fetch(`/api/sentiment/${ticker}`);
        const data = await response.json();
        
        if (data.error) {
            showToast(`Error: ${data.error}`, 'danger');
            return null;
        }
        
        return data;
    } catch (error) {
        console.error('Error loading sentiment:', error);
        showToast('Failed to load sentiment data', 'danger');
        return null;
    }
}

function updateSentimentSummary(data) {
    if (!data || !data.sentiment_summary) return;
    
    const summary = data.sentiment_summary;
    const total = summary.total || 1;
    
    const positivePct = Math.round((summary.positive_count / total) * 100);
    const neutralPct = Math.round((summary.neutral_count / total) * 100);
    const negativePct = Math.round((summary.negative_count / total) * 100);
    
    document.getElementById('positive-pct').textContent = `${positivePct}%`;
    document.getElementById('neutral-pct').textContent = `${neutralPct}%`;
    document.getElementById('negative-pct').textContent = `${negativePct}%`;
    
    updateDistributionChart({
        positive: summary.positive_count,
        neutral: summary.neutral_count,
        negative: summary.negative_count
    });
}

function updateDistributionChart(counts) {
    const ctx = document.getElementById('sentimentDistChart');
    if (!ctx) return;
    
    const chartData = {
        labels: ['Positive', 'Neutral', 'Negative'],
        datasets: [{
            data: [counts.positive, counts.neutral, counts.negative],
            backgroundColor: [
                'rgba(40, 167, 69, 0.7)',
                'rgba(108, 117, 125, 0.7)',
                'rgba(220, 53, 69, 0.7)'
            ],
            borderColor: [
                'rgba(40, 167, 69, 1)',
                'rgba(108, 117, 125, 1)',
                'rgba(220, 53, 69, 1)'
            ],
            borderWidth: 2
        }]
    };
    
    if (distributionChart) {
        distributionChart.data = chartData;
        distributionChart.update();
    } else {
        distributionChart = new Chart(ctx, {
            type: 'doughnut',
            data: chartData,
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }
}

function displayTweets(sentiments) {
    const container = document.getElementById('tweets-container');
    
    if (!sentiments || sentiments.length === 0) {
        container.innerHTML = '<p class="text-muted text-center">No tweets found</p>';
        return;
    }
    
    let html = '';
    sentiments.forEach(sentiment => {
        const sentimentClass = getSentimentClass(sentiment.hybrid_score);
        const colorClass = getSentimentColor(sentiment.hybrid_score);
        
        html += `
            <div class="tweet-item ${sentimentClass}">
                <div class="d-flex justify-content-between align-items-start mb-2">
                    <div>
                        <strong class="${colorClass}">
                            ${sentiment.sentiment_label}
                        </strong>
                        <span class="badge bg-secondary ms-2">
                            Score: ${sentiment.hybrid_score.toFixed(3)}
                        </span>
                    </div>
                    <small class="text-muted">${formatDate(sentiment.created_at)}</small>
                </div>
                <p class="mb-1">${sentiment.text}</p>
                <div class="small text-muted">
                    <span class="me-3">
                        <i class="bi bi-bar-chart"></i> VADER: ${sentiment.vader_scores.compound.toFixed(2)}
                    </span>
                    ${sentiment.comprehend_result ? 
                        `<span><i class="bi bi-cloud"></i> Comprehend: ${sentiment.comprehend_result.sentiment}</span>` : 
                        '<span class="text-warning"><i class="bi bi-exclamation-triangle"></i> No Comprehend data</span>'
                    }
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

document.addEventListener('DOMContentLoaded', function() {
    const tickerSelect = document.getElementById('ticker-select');
    const refreshButton = document.getElementById('refresh-tweets');
    
    async function loadCurrentTicker() {
        const ticker = tickerSelect.value;
        refreshButton.disabled = true;
        refreshButton.innerHTML = '<span class="loading-spinner"></span> Loading...';
        
        const data = await loadTickerSentiment(ticker);
        if (data) {
            updateSentimentSummary(data);
            displayTweets(data.recent_sentiments);
            showToast(`Loaded sentiment for ${ticker}`, 'success');
        }
        
        refreshButton.disabled = false;
        refreshButton.innerHTML = '<i class="bi bi-arrow-clockwise"></i> Refresh';
    }
    
    tickerSelect.addEventListener('change', loadCurrentTicker);
    refreshButton.addEventListener('click', loadCurrentTicker);
    
    loadCurrentTicker();
});

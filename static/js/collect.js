let statusCheckInterval = null;

function addLogEntry(message, type = 'info') {
    const log = document.getElementById('collection-log');
    const timestamp = new Date().toLocaleTimeString();
    
    let color = 'white';
    if (type === 'error') color = '#ff6b6b';
    else if (type === 'success') color = '#51cf66';
    else if (type === 'warning') color = '#ffd43b';
    
    const entry = document.createElement('div');
    entry.style.color = color;
    entry.textContent = `[${timestamp}] ${message}`;
    
    log.appendChild(entry);
    log.scrollTop = log.scrollHeight;
}

async function startCollection() {
    const checkedTickers = Array.from(document.querySelectorAll('.ticker-checkbox:checked'))
        .map(cb => cb.value);
    
    if (checkedTickers.length === 0) {
        showToast('Please select at least one ticker', 'warning');
        return;
    }
    
    try {
        addLogEntry(`Starting collection for: ${checkedTickers.join(', ')}`, 'info');
        
        const response = await fetch('/api/collect/start', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                tickers: checkedTickers
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            addLogEntry('Collection started successfully', 'success');
            showToast('Collection started', 'success');
            
            document.getElementById('start-collection').disabled = true;
            document.getElementById('stop-collection').disabled = false;
            document.getElementById('collection-status').className = 'badge bg-primary';
            document.getElementById('collection-status').textContent = 'Running';
            
            statusCheckInterval = setInterval(checkCollectionStatus, 2000);
        } else {
            addLogEntry(`Error: ${data.error || 'Unknown error'}`, 'error');
            showToast(data.error || 'Failed to start collection', 'danger');
        }
    } catch (error) {
        addLogEntry(`Error: ${error.message}`, 'error');
        showToast('Failed to start collection', 'danger');
    }
}

async function stopCollection() {
    try {
        const response = await fetch('/api/collect/stop', {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            addLogEntry('Collection stopped', 'warning');
            showToast('Collection stopped', 'info');
            
            document.getElementById('start-collection').disabled = false;
            document.getElementById('stop-collection').disabled = true;
            document.getElementById('collection-status').className = 'badge bg-secondary';
            document.getElementById('collection-status').textContent = 'Stopped';
            
            if (statusCheckInterval) {
                clearInterval(statusCheckInterval);
                statusCheckInterval = null;
            }
        }
    } catch (error) {
        addLogEntry(`Error stopping collection: ${error.message}`, 'error');
        showToast('Failed to stop collection', 'danger');
    }
}

async function checkCollectionStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        if (data.collection_status) {
            const status = data.collection_status;
            
            const progressBar = document.getElementById('progress-bar');
            progressBar.style.width = `${status.progress}%`;
            progressBar.textContent = `${status.progress}%`;
            
            document.getElementById('tweets-collected').textContent = status.total_tweets;
            
            if (status.last_run) {
                document.getElementById('last-run').textContent = formatDate(status.last_run);
            }
            
            if (!status.running && statusCheckInterval) {
                clearInterval(statusCheckInterval);
                statusCheckInterval = null;
                
                document.getElementById('start-collection').disabled = false;
                document.getElementById('stop-collection').disabled = true;
                document.getElementById('collection-status').className = 'badge bg-success';
                document.getElementById('collection-status').textContent = 'Completed';
                
                addLogEntry(`Collection completed. Total tweets: ${status.total_tweets}`, 'success');
                showToast('Collection completed successfully', 'success');
            }
            
            if (status.error) {
                addLogEntry(`Error: ${status.error}`, 'error');
                
                if (statusCheckInterval) {
                    clearInterval(statusCheckInterval);
                    statusCheckInterval = null;
                }
                
                document.getElementById('collection-status').className = 'badge bg-danger';
                document.getElementById('collection-status').textContent = 'Error';
            }
        }
    } catch (error) {
        console.error('Error checking status:', error);
    }
}

document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('start-collection').addEventListener('click', startCollection);
    document.getElementById('stop-collection').addEventListener('click', stopCollection);
    
    addLogEntry('Collection interface ready', 'success');
});

async function checkStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        const indicator = document.getElementById('status-indicator');
        if (data.status === 'running') {
            indicator.innerHTML = '<i class="bi bi-circle-fill text-success"></i> Online';
        } else {
            indicator.innerHTML = '<i class="bi bi-circle-fill text-danger"></i> Offline';
        }
        
        return data;
    } catch (error) {
        console.error('Error checking status:', error);
        const indicator = document.getElementById('status-indicator');
        indicator.innerHTML = '<i class="bi bi-circle-fill text-danger"></i> Offline';
        return null;
    }
}

function formatDate(dateString) {
    if (!dateString || dateString === 'Never') return 'Never';
    const date = new Date(dateString);
    return date.toLocaleString();
}

function getSentimentColor(score) {
    if (score > 0.05) return 'text-success';
    if (score < -0.05) return 'text-danger';
    return 'text-muted';
}

function getSentimentClass(score) {
    if (score > 0.05) return 'positive';
    if (score < -0.05) return 'negative';
    return 'neutral';
}

function showToast(message, type = 'info') {
    const toastHtml = `
        <div class="toast align-items-center text-white bg-${type} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    ${message}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    const toastContainer = document.querySelector('.toast-container') || createToastContainer();
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    const toastElement = toastContainer.lastElementChild;
    const toast = new bootstrap.Toast(toastElement);
    toast.show();
    
    toastElement.addEventListener('hidden.bs.toast', () => {
        toastElement.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    document.body.appendChild(container);
    return container;
}

setInterval(checkStatus, 30000);
checkStatus();

document.addEventListener('DOMContentLoaded', function() {
    checkStatus();
});

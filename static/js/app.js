// Global state
let isConnected = false;

// Toggle price field based on order type
function togglePriceField() {
    const orderType = document.getElementById('orderType').value;
    const priceGroup = document.getElementById('priceGroup');
    
    if (orderType === 'LIMIT') {
        priceGroup.style.display = 'block';
    } else {
        priceGroup.style.display = 'none';
    }
}

// Show status message
function showStatus(elementId, message, type) {
    const element = document.getElementById(elementId);
    element.textContent = message;
    element.className = 'status-message ' + type;
    element.style.display = 'block';
    
    // Auto-hide after 5 seconds for success messages
    if (type === 'success') {
        setTimeout(() => {
            element.style.display = 'none';
        }, 5000);
    }
}

// Test API connection
async function testConnection() {
    const apiKey = document.getElementById('apiKey').value.trim();
    const apiSecret = document.getElementById('apiSecret').value.trim();
    
    if (!apiKey || !apiSecret) {
        showStatus('connectionStatus', 'Please enter both API key and secret', 'error');
        return;
    }
    
    showStatus('connectionStatus', 'Connecting...', 'info');
    
    try {
        const response = await fetch('/api/test-connection', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                api_key: apiKey,
                api_secret: apiSecret
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showStatus('connectionStatus', ' Connected successfully!', 'success');
            isConnected = true;
            
            // Show trading and account panels
            document.getElementById('accountPanel').style.display = 'block';
            document.getElementById('tradingPanel').style.display = 'block';
            document.getElementById('historyPanel').style.display = 'block';
            
            // Load account info
            loadAccountInfo();
            loadOrderHistory();
            
            // Update balance display
            if (data.balance && data.balance !== 'N/A') {
                document.getElementById('totalBalance').textContent = data.balance + ' USDT';
                document.getElementById('availableBalance').textContent = data.balance + ' USDT';
            }
        } else {
            showStatus('connectionStatus', ' Connection failed: ' + data.error, 'error');
            isConnected = false;
        }
    } catch (error) {
        showStatus('connectionStatus', ' Connection error: ' + error.message, 'error');
        isConnected = false;
    }
}

// Get current price for symbol
async function getCurrentPrice() {
    if (!isConnected) {
        showStatus('orderStatus', 'Please connect to API first', 'error');
        return;
    }
    
    const symbol = document.getElementById('symbol').value.trim().toUpperCase();
    
    if (!symbol) {
        showStatus('orderStatus', 'Please enter a symbol', 'error');
        return;
    }
    
    const priceDisplay = document.getElementById('currentPrice');
    priceDisplay.textContent = 'Loading...';
    priceDisplay.className = 'price-display show';
    
    try {
        const response = await fetch('/api/get-price', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ symbol })
        });
        
        const data = await response.json();
        
        if (data.success) {
            priceDisplay.textContent = `Current Price: ${parseFloat(data.price).toFixed(2)} USDT`;
            
            // Auto-fill price for limit orders
            if (document.getElementById('orderType').value === 'LIMIT') {
                document.getElementById('price').value = parseFloat(data.price).toFixed(2);
            }
        } else {
            priceDisplay.textContent = 'Error: ' + data.error;
        }
    } catch (error) {
        priceDisplay.textContent = 'Error: ' + error.message;
    }
}

// Place order
async function placeOrder() {
    if (!isConnected) {
        showStatus('orderStatus', 'Please connect to API first', 'error');
        return;
    }
    
    const symbol = document.getElementById('symbol').value.trim().toUpperCase();
    const side = document.getElementById('side').value;
    const orderType = document.getElementById('orderType').value;
    const quantity = document.getElementById('quantity').value;
    const price = document.getElementById('price').value;
    
    // Validation
    if (!symbol || !quantity || parseFloat(quantity) <= 0) {
        showStatus('orderStatus', 'Please fill in all required fields', 'error');
        return;
    }
    
    if (orderType === 'LIMIT' && (!price || parseFloat(price) <= 0)) {
        showStatus('orderStatus', 'Please enter a valid price for LIMIT order', 'error');
        return;
    }
    
    // Confirmation
    const confirmMsg = `Place ${orderType} ${side} order for ${quantity} ${symbol}${orderType === 'LIMIT' ? ' at ' + price : ''}?`;
    if (!confirm(confirmMsg)) {
        return;
    }
    
    showStatus('orderStatus', 'Placing order...', 'info');
    
    try {
        const response = await fetch('/api/place-order', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                symbol,
                side,
                order_type: orderType,
                quantity,
                price: orderType === 'LIMIT' ? price : null
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showStatus('orderStatus', ' Order placed successfully! Order ID: ' + data.order.orderId, 'success');
            
            // Reload order history and account info
            loadOrderHistory();
            loadAccountInfo();
            
            // Reset form
            document.getElementById('quantity').value = '';
            if (orderType === 'LIMIT') {
                document.getElementById('price').value = '';
            }
        } else {
            showStatus('orderStatus', ' Order failed: ' + data.error, 'error');
        }
    } catch (error) {
        showStatus('orderStatus', ' Order error: ' + error.message, 'error');
    }
}

// Load order history
async function loadOrderHistory() {
    try {
        const response = await fetch('/api/order-history');
        const data = await response.json();
        
        const historyContainer = document.getElementById('orderHistory');
        
        if (data.success && data.orders.length > 0) {
            historyContainer.innerHTML = data.orders.map(order => `
                <div class="order-item ${order.side.toLowerCase()}">
                    <div class="order-header">
                        <span>
                            <span class="status-badge ${order.side.toLowerCase()}">${order.side}</span>
                            ${order.symbol}
                        </span>
                        <span class="status-badge ${order.status.toLowerCase()}">${order.status}</span>
                    </div>
                    <div class="order-details">
                        <div class="order-detail">
                            <span class="order-detail-label">Order ID:</span>
                            <span>${order.order_id}</span>
                        </div>
                        <div class="order-detail">
                            <span class="order-detail-label">Time:</span>
                            <span>${order.timestamp}</span>
                        </div>
                        <div class="order-detail">
                            <span class="order-detail-label">Type:</span>
                            <span>${order.type}</span>
                        </div>
                        <div class="order-detail">
                            <span class="order-detail-label">Quantity:</span>
                            <span>${order.quantity}</span>
                        </div>
                        <div class="order-detail">
                            <span class="order-detail-label">Price:</span>
                            <span>${order.price}</span>
                        </div>
                        <div class="order-detail">
                            <span class="order-detail-label">Executed:</span>
                            <span>${order.executed_qty}</span>
                        </div>
                    </div>
                </div>
            `).join('');
        } else {
            historyContainer.innerHTML = '<p class="no-orders">No orders yet</p>';
        }
    } catch (error) {
        console.error('Failed to load order history:', error);
    }
}

// Load account information
async function loadAccountInfo() {
    try {
        const response = await fetch('/api/account-info');
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('totalBalance').textContent = 
                data.total_balance !== 'N/A' ? parseFloat(data.total_balance).toFixed(2) + ' USDT' : 'N/A';
            document.getElementById('availableBalance').textContent = 
                data.available_balance !== 'N/A' ? parseFloat(data.available_balance).toFixed(2) + ' USDT' : 'N/A';
        }
    } catch (error) {
        console.error('Failed to load account info:', error);
    }
}

// Auto-refresh order history every 30 seconds
setInterval(() => {
    if (isConnected) {
        loadOrderHistory();
    }
}, 30000);

// Enter key support
document.addEventListener('DOMContentLoaded', function() {
    document.getElementById('apiKey').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') testConnection();
    });
    
    document.getElementById('apiSecret').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') testConnection();
    });
});
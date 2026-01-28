# Binance Futures Testnet Trading Bot

A Python-based trading bot for Binance Futures Testnet (USDT-M) with both CLI and Web UI interfaces. This bot allows you to place market and limit orders on the Binance Futures Testnet with proper logging, error handling, and input validation.

## Features

### Core Features
-  Place **Market** and **Limit** orders
-  Support for **BUY** and **SELL** sides
-  Clean, reusable code structure
-  Comprehensive logging to file
-  Robust error handling
-  Input validation
-  CLI interface with argparse
-  **Web UI** for easy trading

### Additional Features
- Account balance display
- Real-time price fetching
- Order history tracking
- Connection status monitoring
- Beautiful, responsive UI

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package initialization
│   ├── client.py            # Binance Futures API client
│   ├── orders.py            # Order placement logic
│   ├── validators.py        # Input validation
│   └── logging_config.py    # Logging configuration
├── templates/
│   └── index.html           # Web UI template
├── static/
│   ├── css/
│   │   └── style.css        # UI styles
│   └── js/
│       └── app.js           # Frontend JavaScript
├── logs/                    # Log files (auto-generated)
├── cli.py                   # CLI entry point
├── web_ui.py                # Web UI server
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## Setup

### 1. Prerequisites
- Python 3.8 or higher
- Binance Futures Testnet account
- API credentials

### 2. Get API Credentials

1. Visit [Binance Futures Testnet](https://testnet.binancefuture.com)
2. Register/login with your account
3. Generate API Key and Secret
4. Save your credentials securely

### 3. Install Dependencies

```bash
cd trading_bot
pip install -r requirements.txt
```

### 4. Configure API Credentials

You can provide credentials in two ways:

**Option 1: Environment Variables (Recommended)**
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"
```

**Option 2: Command Line Arguments**
```bash
--api-key your_api_key_here --api-secret your_api_secret_here
```

## Usage

### CLI Interface

#### Basic Commands

**Test Connection:**
```bash
python cli.py --test-connection --api-key YOUR_KEY --api-secret YOUR_SECRET
```

**Place Market Order (BUY):**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Place Market Order (SELL):**
```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

**Place Limit Order (BUY):**
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 45000
```

**Place Limit Order (SELL):**
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3000
```

#### CLI Options

| Option | Required | Description |
|--------|----------|-------------|
| `--symbol` | Yes | Trading pair (e.g., BTCUSDT, ETHUSDT) |
| `--side` | Yes | Order side: BUY or SELL |
| `--type` | Yes | Order type: MARKET or LIMIT |
| `--quantity` | Yes | Order quantity |
| `--price` | Conditional | Required for LIMIT orders |
| `--api-key` | Optional | API key (or use env var) |
| `--api-secret` | Optional | API secret (or use env var) |
| `--time-in-force` | Optional | GTC, IOC, or FOK (default: GTC) |
| `--test-connection` | Optional | Test API connection and exit |

### Web UI Interface

#### Starting the Web Server

```bash
python web_ui.py
```

The server will start on `http://localhost:5000`

#### Using the Web UI

1. **Connect to API**
   - Enter your API Key and Secret
   - Click "Connect"
   - Wait for confirmation

2. **View Account Info**
   - Check your balance
   - View available funds
   - Refresh anytime

3. **Place Orders**
   - Enter trading symbol (e.g., BTCUSDT)
   - Click price icon to get current market price
   - Select side (BUY/SELL)
   - Choose order type (MARKET/LIMIT)
   - Enter quantity
   - For LIMIT orders, enter price
   - Click "Place Order"
   - Confirm the order

4. **Monitor Orders**
   - View order history
   - See order status
   - Track executed quantities
   - Auto-refresh every 30 seconds

## API Endpoints (Web UI)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main page |
| `/api/test-connection` | POST | Test API connection |
| `/api/get-price` | POST | Get current price for symbol |
| `/api/place-order` | POST | Place a new order |
| `/api/order-history` | GET | Get order history |
| `/api/account-info` | GET | Get account information |

## Logging

All operations are logged to files in the `logs/` directory:
- File format: `trading_bot_YYYYMMDD_HHMMSS.log`
- Contains: API requests, responses, errors, and status updates
- Retention: Manual cleanup required

### Log Levels
- **INFO**: Normal operations, order placements
- **DEBUG**: Detailed parameter validation, API calls
- **ERROR**: Failed operations, validation errors, API errors

## Error Handling

The bot handles the following error scenarios:
-  Invalid API credentials
-  Missing required parameters
-  Invalid symbol format
-  Invalid quantity or price
-  Network connection failures
-  API rate limits
-  Insufficient balance
-  Invalid order parameters

## Validation Rules

### Symbol
- 6-12 alphanumeric characters
- Uppercase (e.g., BTCUSDT, ETHUSDT)

### Quantity
- Must be positive number
- Must be > 0

### Price (for LIMIT orders)
- Must be positive number
- Must be > 0
- Required only for LIMIT orders

### Order Type
- MARKET: Executes immediately at best available price
- LIMIT: Executes at specified price or better

## Examples

### Example 1: Quick Market Buy
```bash
export BINANCE_API_KEY="your_key"
export BINANCE_API_SECRET="your_secret"
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Example 2: Limit Sell Order
```bash
python cli.py \
  --symbol ETHUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.01 \
  --price 3500 \
  --api-key "your_key" \
  --api-secret "your_secret"
```

### Example 3: Using Web UI
```bash
# Start the server
python web_ui.py

# Open browser
# Navigate to http://localhost:5000
# Enter credentials and start trading!
```

## Troubleshooting

### Connection Issues
```
Error: Connection failed
```
**Solution:** Check your internet connection and API credentials

### Invalid API Key
```
Error: API credentials not found
```
**Solution:** Set environment variables or use --api-key/--api-secret flags

### Order Placement Failed
```
Error: Order failed: Invalid symbol
```
**Solution:** Verify symbol format (e.g., BTCUSDT, not BTC-USDT)

### Price Required Error
```
Error: Price is required for LIMIT orders
```
**Solution:** Add --price flag for LIMIT orders

### Insufficient Balance
```
Error: Account has insufficient balance
```
**Solution:** Add funds to your testnet account

## Security Best Practices

1. **Never commit API credentials** to version control
2. **Use environment variables** for production
3. **Testnet only**: This is for testing purposes
4. **Rotate keys regularly**
5. **Keep logs secure** (they may contain sensitive data)
6. **Use HTTPS** for web UI in production

## Development

### Running Tests
```bash
# Test connection
python cli.py --test-connection

# Test with small order
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Extending Functionality

The modular structure makes it easy to add features:
- `bot/client.py`: Add new API methods
- `bot/orders.py`: Add order management features
- `bot/validators.py`: Add validation rules
- `web_ui.py`: Add new API endpoints
- `templates/index.html`: Update UI

## API Reference

### Binance Futures Testnet
- **Base URL**: https://testnet.binancefuture.com
- **Documentation**: https://binance-docs.github.io/apidocs/futures/en/

### Available Endpoints (Used)
- `/fapi/v1/ping` - Test connectivity
- `/fapi/v1/time` - Get server time
- `/fapi/v1/exchangeInfo` - Exchange information
- `/fapi/v1/ticker/price` - Get symbol price
- `/fapi/v2/account` - Account information
- `/fapi/v1/order` - Place/query/cancel orders



## Support

For issues and questions:
1. Check the logs in `logs/` directory
2. Verify API credentials are correct
3. Ensure you're using Binance Futures Testnet
4. Check your internet connection

## Version History

### v1.0.0 (Current)
-  CLI interface with argparse
-  Web UI with Fastapi
-  Market and Limit orders
-  BUY and SELL support
-  Comprehensive logging
-  Input validation
-  Error handling
-  Order history
-  Account information display




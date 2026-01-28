import argparse
import sys
import logging
from bot import BinanceFuturesClient, OrderManager, setup_logging

logger = logging.getLogger(__name__)


def print_banner():
    """Print application banner"""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║        Binance Futures Testnet Trading Bot                ║
    ║                    Version 1.0.0                          ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def main():

    print_banner()
    
    # Set up logging
    log_file = setup_logging()
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Binance Futures Testnet Trading Bot - Place orders on Binance Futures Testnet',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Place a market buy order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  
  # Place a limit sell order
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 45000
  
  # Use environment variables for API credentials
  export BINANCE_API_KEY="your_api_key"
  export BINANCE_API_SECRET="your_api_secret"
  python cli.py --symbol ETHUSDT --side BUY --type MARKET --quantity 0.01
        """
    )
    
    parser.add_argument(
        '--symbol',
        required=True,
        type=str,
        help='Trading pair symbol (e.g., BTCUSDT, ETHUSDT)'
    )
    
    parser.add_argument(
        '--side',
        required=True,
        type=str,
        choices=['BUY', 'SELL', 'buy', 'sell'],
        help='Order side: BUY or SELL'
    )
    
    parser.add_argument(
        '--type',
        required=True,
        type=str,
        choices=['MARKET', 'LIMIT', 'market', 'limit'],
        dest='order_type',
        help='Order type: MARKET or LIMIT'
    )
    
    parser.add_argument(
        '--quantity',
        required=True,
        type=float,
        help='Order quantity (amount to buy/sell)'
    )
    
    parser.add_argument(
        '--price',
        type=float,
        help='Limit price (required for LIMIT orders)'
    )
    
    parser.add_argument(
        '--api-key',
        type=str,
        help='Binance API Key (or set BINANCE_API_KEY env var)'
    )
    
    parser.add_argument(
        '--api-secret',
        type=str,
        help='Binance API Secret (or set BINANCE_API_SECRET env var)'
    )
    
    parser.add_argument(
        '--time-in-force',
        type=str,
        default='GTC',
        choices=['GTC', 'IOC', 'FOK'],
        help='Time in force for LIMIT orders (default: GTC)'
    )
    
    parser.add_argument(
        '--test-connection',
        action='store_true',
        help='Test API connection and exit'
    )
    
    args = parser.parse_args()
    
    # Initialize client
    try:
        print(" Initializing Binance Futures client...")
        client = BinanceFuturesClient(
            api_key=args.api_key,
            api_secret=args.api_secret
        )
        print(" Client initialized successfully\n")
        
        # Test connection if requested
        if args.test_connection:
            print("🔍 Testing connection...")
            client.test_connectivity()
            server_time = client.get_server_time()
            print(f" Connection successful!")
            print(f" Server time: {server_time.get('serverTime')}\n")
            sys.exit(0)
        
    except ValueError as e:
        logger.error(f"Failed to initialize client: {e}")
        print(f"\n Error: {e}")
        print("\n Tip: Set your API credentials using:")
        print("   --api-key and --api-secret flags, or")
        print("   BINANCE_API_KEY and BINANCE_API_SECRET environment variables\n")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error during initialization: {e}")
        print(f"\n Unexpected error: {e}\n")
        sys.exit(1)
    
    # Initialize order manager
    order_manager = OrderManager(client)
    
    # Normalize inputs
    side = args.side.upper()
    order_type = args.order_type.upper()
    
    # Print order summary
    print("="*60)
    print(" ORDER REQUEST SUMMARY")
    print("="*60)
    print(f"Symbol:        {args.symbol}")
    print(f"Side:          {side}")
    print(f"Order Type:    {order_type}")
    print(f"Quantity:      {args.quantity}")
    if order_type == 'LIMIT':
        print(f"Price:         {args.price}")
        print(f"Time in Force: {args.time_in_force}")
    print("="*60 + "\n")
    
    # Confirm order
    try:
        confirmation = input(" Proceed with order? (yes/no): ").strip().lower()
        if confirmation not in ['yes', 'y']:
            print("\n Order cancelled by user\n")
            logger.info("Order cancelled by user")
            sys.exit(0)
    except KeyboardInterrupt:
        print("\n\n Order cancelled by user\n")
        logger.info("Order cancelled by user (KeyboardInterrupt)")
        sys.exit(0)
    
    # Place the order
    print("\n Placing order...\n")
    
    try:
        response = order_manager.place_order(
            symbol=args.symbol,
            side=side,
            order_type=order_type,
            quantity=args.quantity,
            price=args.price,
            time_in_force=args.time_in_force
        )
        
        # Print formatted response
        print(OrderManager.format_order_response(response))
        
        # Log file location
        print(f" Detailed logs saved to: {log_file}\n")
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        print(f"\n Validation Error: {e}\n")
        sys.exit(1)
        
    except Exception as e:
        logger.error(f"Failed to place order: {e}")
        print(f"\n Failed to place order: {e}")
        print(f" Check logs for details: {log_file}\n")
        sys.exit(1)


if __name__ == '__main__':
    main()
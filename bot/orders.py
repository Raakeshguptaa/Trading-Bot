"""
Order placement and management logic

"""

import logging
from typing import Dict
from .client import BinanceFuturesClient
from .validators import validate_order_params

logger = logging.getLogger(__name__)


class OrderManager:
    
    def __init__(self, client: BinanceFuturesClient):
        
        self.client = client
        logger.info("OrderManager initialized")
    
    def place_order(self, symbol: str, side: str, order_type: str, 
                   quantity: float, price: float = None, 
                   time_in_force: str = 'GTC') -> Dict:
      
        
        # Validate all parameters
        validated = validate_order_params(symbol, side, order_type, quantity, price)
        
        # Build order parameters
        params = {
            'symbol': validated['symbol'],
            'side': validated['side'],
            'type': validated['order_type'],
            'quantity': validated['quantity']
        }
        
        # Add price and time in force for LIMIT orders
        if validated['order_type'] == 'LIMIT':
            params['price'] = validated['price']
            params['timeInForce'] = time_in_force
        
        logger.info(f"Placing {order_type} {side} order for {quantity} {symbol}")
        logger.debug(f"Order parameters: {params}")
        
        try:
            # Make API request
            response = self.client._make_request(
                'POST',
                '/fapi/v1/order',
                params=params,
                signed=True
            )
            
            logger.info(f"Order placed successfully. Order ID: {response.get('orderId')}")
            return response
            
        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            raise
    
    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict:
       
        logger.info(f"Placing MARKET {side} order")
        return self.place_order(symbol, side, 'MARKET', quantity)
    
    def place_limit_order(self, symbol: str, side: str, quantity: float, 
                         price: float, time_in_force: str = 'GTC') -> Dict:
        
        logger.info(f"Placing LIMIT {side} order at price {price}")
        return self.place_order(symbol, side, 'LIMIT', quantity, price, time_in_force)
    
    def get_order(self, symbol: str, order_id: int) -> Dict:
        
        logger.info(f"Getting order {order_id} for {symbol}")
        
        params = {
            'symbol': symbol,
            'orderId': order_id
        }
        
        return self.client._make_request(
            'GET',
            '/fapi/v1/order',
            params=params,
            signed=True
        )
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict:
        
        logger.info(f"Cancelling order {order_id} for {symbol}")
        
        params = {
            'symbol': symbol,
            'orderId': order_id
        }
        
        return self.client._make_request(
            'DELETE',
            '/fapi/v1/order',
            params=params,
            signed=True
        )
    
    def get_open_orders(self, symbol: str = None) -> Dict:
       
        logger.info(f"Getting open orders for {symbol if symbol else 'all symbols'}")
        
        params = {}
        if symbol:
            params['symbol'] = symbol
        
        return self.client._make_request(
            'GET',
            '/fapi/v1/openOrders',
            params=params,
            signed=True
        )
    
    @staticmethod
    def format_order_response(response: Dict) -> str:
    
        output = []
        output.append("\n" + "="*60)
        output.append("📊 ORDER RESPONSE DETAILS")
        output.append("="*60)
        
        # Key fields to display
        fields = [
            ('Order ID', 'orderId'),
            ('Client Order ID', 'clientOrderId'),
            ('Symbol', 'symbol'),
            ('Side', 'side'),
            ('Type', 'type'),
            ('Status', 'status'),
            ('Quantity', 'origQty'),
            ('Executed Quantity', 'executedQty'),
            ('Price', 'price'),
            ('Average Price', 'avgPrice'),
            ('Time in Force', 'timeInForce'),
            ('Update Time', 'updateTime'),
        ]
        
        for label, key in fields:
            value = response.get(key, 'N/A')
            if value != 'N/A' and value != '' and value != '0':
                output.append(f"{label:.<20} {value}")
        
        output.append("="*60)
        
        # Success message
        status = response.get('status', 'UNKNOWN')
        if status in ['NEW', 'PARTIALLY_FILLED', 'FILLED']:
            output.append("✅ Order placed successfully!")
        else:
            output.append(f"⚠️  Order status: {status}")
        
        output.append("")
        
        return "\n".join(output)
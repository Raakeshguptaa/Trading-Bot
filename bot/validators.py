"""
Input validation utilities for trading bot

"""

import re
import logging

logger = logging.getLogger(__name__)


def validate_symbol(symbol: str) -> str:
   
    if not symbol:
        raise ValueError("Symbol cannot be empty")
    
    symbol = symbol.upper().strip()
    
    # Basic validation: alphanumeric, 6-12 characters
    if not re.match(r'^[A-Z0-9]{6,12}$', symbol):
        raise ValueError(
            f"Invalid symbol format: {symbol}. "
            "Symbol should be 6-12 alphanumeric characters (e.g., BTCUSDT)"
        )
    
    logger.debug(f"Validated symbol: {symbol}")
    return symbol


def validate_side(side: str) -> str:
   
    if not side:
        raise ValueError("Side cannot be empty")
    
    side = side.upper().strip()
    
    if side not in ['BUY', 'SELL']:
        raise ValueError(f"Invalid side: {side}. Must be BUY or SELL")
    
    logger.debug(f"Validated side: {side}")
    return side


def validate_order_type(order_type: str) -> str:
   
    if not order_type:
        raise ValueError("Order type cannot be empty")
    
    order_type = order_type.upper().strip()
    
    if order_type not in ['MARKET', 'LIMIT']:
        raise ValueError(f"Invalid order type: {order_type}. Must be MARKET or LIMIT")
    
    logger.debug(f"Validated order type: {order_type}")
    return order_type


def validate_quantity(quantity: float) -> float:
   
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid quantity: {quantity}. Must be a positive number")
    
    if quantity <= 0:
        raise ValueError(f"Invalid quantity: {quantity}. Must be greater than 0")
    
    logger.debug(f"Validated quantity: {quantity}")
    return quantity


def validate_price(price: float, order_type: str) -> float:
   
    if order_type == 'LIMIT':
        if price is None:
            raise ValueError("Price is required for LIMIT orders")
        
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid price: {price}. Must be a positive number")
        
        if price <= 0:
            raise ValueError(f"Invalid price: {price}. Must be greater than 0")
        
        logger.debug(f"Validated price: {price}")
    
    return price


def validate_order_params(symbol: str, side: str, order_type: str, 
                         quantity: float, price: float = None) -> dict:
    
    validated = {
        'symbol': validate_symbol(symbol),
        'side': validate_side(side),
        'order_type': validate_order_type(order_type),
        'quantity': validate_quantity(quantity),
    }
    
    if order_type.upper() == 'LIMIT':
        validated['price'] = validate_price(price, order_type)
    
    logger.info(f"All parameters validated successfully: {validated}")
    return validated
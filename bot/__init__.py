"""
Bot Packages

"""

from .client import BinanceFuturesClient
from .orders import OrderManager
from .validators import validate_order_params
from .logging_config import setup_logging

__version__ = '1.0.0'
__all__ = ['BinanceFuturesClient', 'OrderManager', 'validate_order_params', 'setup_logging']
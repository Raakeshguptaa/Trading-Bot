"""
Binance Futures API client wrapper

"""

import os
import time
import hmac
import hashlib
import logging
import requests
from typing import Dict, Optional
from urllib.parse import urlencode

logger = logging.getLogger(__name__)


class BinanceFuturesClient:

    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: Optional[str] = None, api_secret: Optional[str] = None):
       
        self.api_key = api_key or os.getenv('BINANCE_API_KEY')
        self.api_secret = api_secret or os.getenv('BINANCE_API_SECRET')
        
        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API credentials not found. Please provide them via parameters "
                "or set BINANCE_API_KEY and BINANCE_API_SECRET environment variables."
            )
        
        self.session = requests.Session()
        self.session.headers.update({
            'X-MBX-APIKEY': self.api_key,
            'Content-Type': 'application/json'
        })
        
        logger.info("Binance Futures client initialized successfully")
    
    def _generate_signature(self, params: Dict) -> str:
        
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _make_request(self, method: str, endpoint: str, params: Optional[Dict] = None,
                     signed: bool = False) -> Dict:
        
        url = f"{self.BASE_URL}{endpoint}"
        params = params or {}
        
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            params['signature'] = self._generate_signature(params)
        
        logger.info(f"Making {method} request to {endpoint}")
        logger.debug(f"Request params: {params}")
        
        try:
            if method.upper() == 'GET':
                response = self.session.get(url, params=params, timeout=10)
            elif method.upper() == 'POST':
                response = self.session.post(url, params=params, timeout=10)
            elif method.upper() == 'DELETE':
                response = self.session.delete(url, params=params, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            data = response.json()
            
            logger.info(f"Request successful: {response.status_code}")
            logger.debug(f"Response data: {data}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP error occurred: {e}"
            try:
                error_data = e.response.json()
                error_msg += f" - {error_data}"
                logger.error(f"API error response: {error_data}")
            except:
                logger.error(f"HTTP error: {e.response.text}")
            
            logger.error(error_msg)
            raise
            
        except requests.exceptions.ConnectionError as e:
            error_msg = f"Connection error: {e}"
            logger.error(error_msg)
            raise
            
        except requests.exceptions.Timeout as e:
            error_msg = f"Request timeout: {e}"
            logger.error(error_msg)
            raise
            
        except Exception as e:
            error_msg = f"Unexpected error: {e}"
            logger.error(error_msg)
            raise
    
    def test_connectivity(self) -> Dict:
       
        logger.info("Testing API connectivity")
        return self._make_request('GET', '/fapi/v1/ping')
    
    def get_server_time(self) -> Dict:
       
        logger.info("Getting server time")
        return self._make_request('GET', '/fapi/v1/time')
    
    def get_exchange_info(self) -> Dict:
        
        logger.info("Getting exchange info")
        return self._make_request('GET', '/fapi/v1/exchangeInfo')
    
    def get_account_info(self) -> Dict:
       
        logger.info("Getting account info")
        return self._make_request('GET', '/fapi/v2/account', signed=True)
    
    def get_ticker_price(self, symbol: str) -> Dict:
        
        logger.info(f"Getting ticker price for {symbol}")
        return self._make_request('GET', '/fapi/v1/ticker/price', {'symbol': symbol})
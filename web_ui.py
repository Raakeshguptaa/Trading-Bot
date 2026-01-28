#FASTAPI CODE


import logging
import os
from datetime import datetime
from typing import Optional
from pathlib import Path
from fastapi.staticfiles import StaticFiles

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from bot import BinanceFuturesClient, OrderManager, setup_logging


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Binance Futures Trading Bot")




app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)


templates = Jinja2Templates(directory=BASE_DIR / "templates")


setup_logging()
logger = logging.getLogger(__name__)


order_history = []


SESSION = {}



class ApiCredentials(BaseModel):
    api_key: str
    api_secret: str


class PriceRequest(BaseModel):
    symbol: str


class OrderRequest(BaseModel):
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None



@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
   
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )


@app.post("/api/test-connection")
async def test_connection(data: ApiCredentials):
    
    try:
        api_key = data.api_key
        api_secret = data.api_secret

        if not api_key or not api_secret:
            raise HTTPException(status_code=400, detail="API key and secret are required")

        # Store credentials
        SESSION["api_key"] = api_key
        SESSION["api_secret"] = api_secret

        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        client.test_connectivity()
        server_time = client.get_server_time()

        try:
            account_info = client.get_account_info()
            balance = account_info.get("availableBalance", "N/A")
        except Exception:
            balance = "N/A"

        logger.info("Connection test successful")

        return {
            "success": True,
            "message": "Connection successful",
            "server_time": server_time.get("serverTime"),
            "balance": balance
        }

    except Exception as e:
        logger.error(f"Connection test failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/get-price")
async def get_price(data: PriceRequest):
    
    try:
        symbol = data.symbol.upper()

        if not symbol:
            raise HTTPException(status_code=400, detail="Symbol is required")

        api_key = SESSION.get("api_key")
        api_secret = SESSION.get("api_secret")

        if not api_key or not api_secret:
            raise HTTPException(status_code=401, detail="Please connect to API first")

        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        price_data = client.get_ticker_price(symbol)

        return {
            "success": True,
            "symbol": symbol,
            "price": price_data.get("price")
        }

    except Exception as e:
        logger.error(f"Failed to get price: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/place-order")
async def place_order(data: OrderRequest):

    try:
        api_key = SESSION.get("api_key")
        api_secret = SESSION.get("api_secret")

        if not api_key or not api_secret:
            raise HTTPException(status_code=401, detail="Please connect to API first")

        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        order_manager = OrderManager(client)

        response = order_manager.place_order(
            symbol=data.symbol.upper(),
            side=data.side.upper(),
            order_type=data.order_type.upper(),
            quantity=data.quantity,
            price=data.price
        )

        order_record = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "order_id": response.get("orderId"),
            "symbol": response.get("symbol"),
            "side": response.get("side"),
            "type": response.get("type"),
            "quantity": response.get("origQty"),
            "price": response.get("price", "MARKET"),
            "status": response.get("status"),
            "executed_qty": response.get("executedQty", "0"),
            "avg_price": response.get("avgPrice", "N/A"),
        }

        order_history.insert(0, order_record)

        if len(order_history) > 50:
            order_history.pop()

        logger.info(f"Order placed successfully: {response.get('orderId')}")

        return {
            "success": True,
            "message": "Order placed successfully",
            "order": response
        }

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        logger.error(f"Failed to place order: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/order-history")
async def get_order_history():

    return {
        "success": True,
        "orders": order_history
    }


@app.get("/api/account-info")
async def get_account_info():
    
    try:
        api_key = SESSION.get("api_key")
        api_secret = SESSION.get("api_secret")

        if not api_key or not api_secret:
            raise HTTPException(status_code=401, detail="Please connect to API first")

        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        account_info = client.get_account_info()

        assets = [
            {
                "asset": a.get("asset"),
                "balance": a.get("walletBalance"),
                "available": a.get("availableBalance"),
            }
            for a in account_info.get("assets", [])
            if float(a.get("walletBalance", 0)) > 0
        ]

        positions = [
            {
                "symbol": p.get("symbol"),
                "amount": p.get("positionAmt"),
                "entry_price": p.get("entryPrice"),
                "unrealized_profit": p.get("unrealizedProfit"),
            }
            for p in account_info.get("positions", [])
            if float(p.get("positionAmt", 0)) != 0
        ]

        return {
            "success": True,
            "total_balance": account_info.get("totalWalletBalance", "N/A"),
            "available_balance": account_info.get("availableBalance", "N/A"),
            "assets": assets,
            "positions": positions
        }

    except Exception as e:
        logger.error(f"Failed to get account info: {e}")
        raise HTTPException(status_code=400, detail=str(e))

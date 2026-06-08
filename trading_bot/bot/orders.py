import logging
from typing import Optional

from binance.enums import (
    SIDE_BUY,
    SIDE_SELL,
    ORDER_TYPE_MARKET,
    ORDER_TYPE_LIMIT,
    ORDER_TYPE_STOP,
    TIME_IN_FORCE_GTC,
)

from .client import BinanceFuturesClient
from .validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
    ValidationError,
)

logger = logging.getLogger("trading_bot.orders")

SIDE_MAP = {"BUY": SIDE_BUY, "SELL": SIDE_SELL}
TYPE_MAP = {"MARKET": ORDER_TYPE_MARKET, "LIMIT": ORDER_TYPE_LIMIT, "STOP": ORDER_TYPE_STOP}


class OrderManager:
    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None,
    ) -> dict:
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_order_type(order_type)
        qty = validate_quantity(quantity)

        params = {
            "symbol": symbol,
            "side": SIDE_MAP[side],
            "quantity": qty,
        }

        if order_type == "MARKET":
            params["type"] = TYPE_MAP["MARKET"]
        elif order_type == "LIMIT":
            px = validate_price(price, order_type)
            params["type"] = TYPE_MAP["LIMIT"]
            params["price"] = px
            params["timeInForce"] = TIME_IN_FORCE_GTC
        elif order_type == "STOP":
            px = validate_price(price, order_type)
            sp = validate_stop_price(stop_price)
            params["type"] = TYPE_MAP["STOP"]
            params["price"] = px
            params["stopPrice"] = sp
            params["timeInForce"] = TIME_IN_FORCE_GTC

        logger.info(
            "Placing order: symbol=%s side=%s type=%s quantity=%s",
            symbol, side, order_type, qty,
        )

        response = self.client.place_order(**params)

        order_id = response.get("orderId")
        status = response.get("status")
        executed_qty = response.get("executedQty", "0")
        avg_price = response.get("avgPrice", "0")

        logger.info(
            "Order result: orderId=%s status=%s executedQty=%s avgPrice=%s",
            order_id, status, executed_qty, avg_price,
        )

        return {
            "orderId": order_id,
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": qty,
            "price": price,
            "stopPrice": stop_price,
            "status": status,
            "executedQty": executed_qty,
            "avgPrice": avg_price,
            "raw": response,
        }

import logging
import time

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger("trading_bot.client")


class BinanceFuturesClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self._client = Client(api_key, api_secret, testnet=True)
        self._client.FUTURES_URL = "https://testnet.binancefuture.com/fapi"

        self._sync_time()

    def _sync_time(self):
        try:
            server_time = self._client.get_server_time()
            local_time = int(time.time() * 1000)
            self._client.timestamp_offset = server_time["serverTime"] - local_time
            logger.info("Time synchronized with Binance server.")
        except Exception as e:
            logger.warning("Could not sync time: %s", e)

    @property
    def raw_client(self) -> Client:
        return self._client

    def get_exchange_info(self) -> dict:
        return self._client.futures_exchange_info()

    def place_order(self, **params) -> dict:
        logger.info("API request: futures_create_order %s", params)
        try:
            resp = self._client.futures_create_order(**params)
            logger.info("API response: %s", resp)
            return resp
        except BinanceAPIException as e:
            logger.error("Binance API error: %s message=%s", e, e.message)
            raise ConnectionError(f"Binance API error: {e.message}")
        except BinanceRequestException as e:
            logger.error("Binance request error: %s", e)
            raise ConnectionError(f"Request error: {e}")
        except Exception as e:
            logger.exception("Unexpected API error")
            raise ConnectionError(str(e))

    def cancel_order(self, symbol: str, order_id: int) -> dict:
        return self._client.futures_cancel_order(symbol=symbol, orderId=order_id)

    def get_order(self, symbol: str, order_id: int) -> dict:
        return self._client.futures_get_order(symbol=symbol, orderId=order_id)

    def get_account_info(self) -> dict:
        return self._client.futures_account()

    def get_account_balance(self) -> list:
        return self._client.futures_account_balance()

    def get_symbol_ticker(self, symbol: str) -> dict:
        return self._client.futures_symbol_ticker(symbol=symbol)

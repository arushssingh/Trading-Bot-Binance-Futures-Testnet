import argparse
import logging
import os
import sys

from trading_bot import BinanceFuturesClient, OrderManager, setup_logging, ValidationError

logger = logging.getLogger("trading_bot.cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place orders on Binance Futures Testnet (USDT-M).",
    )
    parser.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_TESTNET_API_KEY", ""),
        help="Binance Testnet API key (or BINANCE_TESTNET_API_KEY env var).",
    )
    parser.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_TESTNET_API_SECRET", ""),
        help="Binance Testnet API secret (or BINANCE_TESTNET_API_SECRET env var).",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument(
        "--side", required=True, choices=["BUY", "SELL"], help="Order side",
    )
    parser.add_argument(
        "--type", required=True, dest="order_type",
        choices=["MARKET", "LIMIT", "STOP"], help="Order type",
    )
    parser.add_argument("--quantity", required=True, help="Quantity to trade")
    parser.add_argument("--price", default=None, help="Price (required for LIMIT/STOP)")
    parser.add_argument("--stop-price", default=None, help="Stop price (required for STOP)")
    parser.add_argument(
        "--log-level", default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level",
    )
    return parser


def print_summary(params: dict) -> None:
    print("\n" + "=" * 50)
    print("ORDER REQUEST SUMMARY")
    print("=" * 50)
    for key in ("symbol", "side", "order_type", "quantity", "price", "stop_price"):
        val = params.get(key)
        if val:
            print(f"  {key.replace('_', ' ').title():12s} {val}")
    print("=" * 50)


def print_response(result: dict) -> None:
    print("\n" + "=" * 50)
    print("ORDER RESPONSE DETAILS")
    print("=" * 50)
    print(f"  Order ID:      {result['orderId']}")
    print(f"  Status:        {result['status']}")
    print(f"  Executed Qty:  {result['executedQty']}")
    print(f"  Avg Price:     {result['avgPrice']}")
    print("=" * 50)

    if result["status"] in ("NEW", "FILLED", "PARTIALLY_FILLED"):
        print("\nOK: Order placed successfully")
    else:
        print(f"\n! Order status: {result['status']}")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    setup_logging(args.log_level)

    if not args.api_key or not args.api_secret:
        logger.error(
            "API key and secret must be provided via --api-key/--api-secret "
            "or BINANCE_TESTNET_API_KEY / BINANCE_TESTNET_API_SECRET env vars."
        )
        sys.exit(1)

    client = BinanceFuturesClient(api_key=args.api_key, api_secret=args.api_secret)
    manager = OrderManager(client)

    print_summary(vars(args))

    try:
        result = manager.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as e:
        logger.error("Validation error: %s", e)
        sys.exit(1)
    except ConnectionError as e:
        logger.error("API error: %s", e)
        sys.exit(1)
    except Exception as e:
        logger.exception("Unexpected error: %s", e)
        sys.exit(1)

    print_response(result)


if __name__ == "__main__":
    main()

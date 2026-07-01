import argparse
import sys

from bot.client import CoinGeckoClient, SYMBOL_MAP
from bot.logging_config import setup_logging
from bot.orders import place_limit_order, place_market_order, place_stop_limit_order
from bot.validators import validate_order_params

logger = setup_logging()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Paper Trading Bot — powered by CoinGecko live prices (no API key needed)",
    )
    parser.add_argument(
        "--symbol", required=True,
        help=f"Trading pair symbol. Supported: {', '.join(SYMBOL_MAP.keys())}",
    )
    parser.add_argument("--side", required=True, choices=["BUY", "SELL"], help="Order side")
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP"],
        help="Order type",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", default=None, help="Limit price (required for LIMIT and STOP orders)")
    parser.add_argument("--stop-price", dest="stop_price", default=None, help="Stop trigger price (required for STOP orders)")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    try:
        symbol, side, order_type, quantity, price, stop_price = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValueError as e:
        logger.error("Validation error: %s", e)
        print(f"Validation error: {e}")
        sys.exit(1)

    client = CoinGeckoClient()

    try:
        if order_type == "MARKET":
            place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            place_limit_order(client, symbol, side, quantity, price)
        elif order_type == "STOP":
            place_stop_limit_order(client, symbol, side, quantity, price, stop_price)
    except Exception:
        sys.exit(1)


if __name__ == "__main__":
    main()

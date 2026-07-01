import uuid
import time

from .client import CoinGeckoClient
from .logging_config import setup_logging

logger = setup_logging()


def _make_order_id() -> str:
    return str(uuid.uuid4()).replace("-", "")[:16].upper()


def _print_order_summary(symbol, side, order_type, quantity, price=None, stop_price=None):
    print("\n--- Order Request Summary ---")
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : ${price:,.4f}")
    if stop_price:
        print(f"  Stop Price : ${stop_price:,.4f}")
    print("-----------------------------")


def _print_order_response(response: dict):
    print("\n--- Order Response ---")
    print(f"  Order ID     : {response.get('orderId')}")
    print(f"  Status       : {response.get('status')}")
    print(f"  Executed Qty : {response.get('executedQty')}")
    print(f"  Avg Price    : ${response.get('avgPrice'):,.4f}")
    print(f"  Total Value  : ${response.get('totalValue'):,.2f}")
    print("----------------------\n")


def _simulate_order(symbol, side, order_type, quantity, exec_price, status="FILLED") -> dict:
    """Build a simulated order response using real live price."""
    order_id = _make_order_id()
    total_value = round(quantity * exec_price, 2)
    response = {
        "orderId": order_id,
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "status": status,
        "executedQty": quantity,
        "avgPrice": round(exec_price, 4),
        "totalValue": total_value,
        "timestamp": int(time.time() * 1000),
    }
    logger.debug("Simulated order response: %s", response)
    return response


def place_market_order(client: CoinGeckoClient, symbol: str, side: str, quantity: float) -> dict:
    _print_order_summary(symbol, side, "MARKET", quantity)
    logger.info("Placing MARKET order | symbol=%s side=%s qty=%s", symbol, side, quantity)
    try:
        live_price = client.get_price(symbol)
        print(f"  Live Market Price: ${live_price:,.4f}")
        response = _simulate_order(symbol, side, "MARKET", quantity, live_price)
        _print_order_response(response)
        logger.info(
            "MARKET order filled | orderId=%s price=$%s totalValue=$%s",
            response["orderId"], response["avgPrice"], response["totalValue"],
        )
        print("Order placed successfully.")
        return response
    except Exception as e:
        logger.error("Failed to place MARKET order: %s", e)
        print(f"Order failed: {e}")
        raise


def place_limit_order(client: CoinGeckoClient, symbol: str, side: str, quantity: float, price: float) -> dict:
    _print_order_summary(symbol, side, "LIMIT", quantity, price=price)
    logger.info("Placing LIMIT order | symbol=%s side=%s qty=%s price=%s", symbol, side, quantity, price)
    try:
        live_price = client.get_price(symbol)
        print(f"  Live Market Price: ${live_price:,.4f}")

        # Simulate: LIMIT BUY fills if limit price >= live price; SELL fills if limit price <= live price
        if side == "BUY" and price >= live_price:
            status = "FILLED"
        elif side == "SELL" and price <= live_price:
            status = "FILLED"
        else:
            status = "NEW"  # order is open, waiting for price to reach limit

        exec_price = price if status == "FILLED" else price
        response = _simulate_order(symbol, side, "LIMIT", quantity, exec_price, status=status)
        _print_order_response(response)

        if status == "FILLED":
            logger.info(
                "LIMIT order filled | orderId=%s price=$%s totalValue=$%s",
                response["orderId"], response["avgPrice"], response["totalValue"],
            )
            print("Order placed and FILLED.")
        else:
            logger.info(
                "LIMIT order queued (waiting for price) | orderId=%s limitPrice=$%s livePrice=$%s",
                response["orderId"], price, live_price,
            )
            print(f"Order placed. Status: NEW (live price ${live_price:,.4f} has not reached limit ${price:,.4f} yet).")
        return response
    except Exception as e:
        logger.error("Failed to place LIMIT order: %s", e)
        print(f"Order failed: {e}")
        raise


def place_stop_limit_order(
    client: CoinGeckoClient, symbol: str, side: str, quantity: float, price: float, stop_price: float
) -> dict:
    _print_order_summary(symbol, side, "STOP-LIMIT", quantity, price=price, stop_price=stop_price)
    logger.info(
        "Placing STOP-LIMIT order | symbol=%s side=%s qty=%s price=%s stopPrice=%s",
        symbol, side, quantity, price, stop_price,
    )
    try:
        live_price = client.get_price(symbol)
        print(f"  Live Market Price: ${live_price:,.4f}")

        # Stop-limit triggers when live price crosses stop_price
        if side == "BUY" and live_price >= stop_price:
            status = "FILLED"
        elif side == "SELL" and live_price <= stop_price:
            status = "FILLED"
        else:
            status = "NEW"

        response = _simulate_order(symbol, side, "STOP", quantity, price, status=status)
        _print_order_response(response)

        if status == "FILLED":
            logger.info(
                "STOP-LIMIT order triggered and filled | orderId=%s stopPrice=$%s execPrice=$%s",
                response["orderId"], stop_price, price,
            )
            print("Stop-Limit order triggered and FILLED.")
        else:
            logger.info(
                "STOP-LIMIT order queued | orderId=%s stopPrice=$%s livePrice=$%s",
                response["orderId"], stop_price, live_price,
            )
            print(f"Order placed. Status: NEW (stop price ${stop_price:,.4f} not yet triggered, live=${live_price:,.4f}).")
        return response
    except Exception as e:
        logger.error("Failed to place STOP-LIMIT order: %s", e)
        print(f"Order failed: {e}")
        raise

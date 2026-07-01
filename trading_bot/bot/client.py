import requests

from .logging_config import setup_logging

# CoinGecko free public API — no key required
BASE_URL = "https://api.coingecko.com/api/v3"

# Map common trading symbols to CoinGecko coin IDs
SYMBOL_MAP = {
    "BTCUSDT": "bitcoin",
    "ETHUSDT": "ethereum",
    "BNBUSDT": "binancecoin",
    "SOLUSDT": "solana",
    "XRPUSDT": "ripple",
    "ADAUSDT": "cardano",
    "DOGEUSDT": "dogecoin",
    "DOTUSDT": "polkadot",
    "MATICUSDT": "matic-network",
    "LTCUSDT": "litecoin",
}

logger = setup_logging()


class CoinGeckoClient:
    """Fetches live prices from CoinGecko (no API key needed)."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def get_price(self, symbol: str) -> float:
        """Return current USD price for the given symbol (e.g. BTCUSDT)."""
        coin_id = SYMBOL_MAP.get(symbol.upper())
        if not coin_id:
            raise ValueError(
                f"Symbol '{symbol}' not supported. Supported: {', '.join(SYMBOL_MAP.keys())}"
            )
        url = f"{BASE_URL}/simple/price"
        params = {"ids": coin_id, "vs_currencies": "usd"}
        logger.debug("GET %s | params: %s", url, params)
        try:
            response = self.session.get(url, params=params, timeout=10)
            logger.debug("Response [%s]: %s", response.status_code, response.text)
            response.raise_for_status()
            data = response.json()
            price = data[coin_id]["usd"]
            logger.info("Live price fetched | symbol=%s price=$%s", symbol, price)
            return float(price)
        except requests.exceptions.HTTPError as e:
            logger.error("HTTP error fetching price: %s", e)
            raise
        except requests.exceptions.ConnectionError as e:
            logger.error("Network connection error: %s", e)
            raise
        except requests.exceptions.Timeout:
            logger.error("Request timed out for %s", url)
            raise
        except (KeyError, ValueError) as e:
            logger.error("Unexpected response format: %s", e)
            raise ValueError(f"Could not parse price from CoinGecko response: {e}")

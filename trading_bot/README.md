# Paper Trading Bot — Powered by CoinGecko Live Prices

A Python CLI paper trading bot that fetches **real live cryptocurrency prices** from the
[CoinGecko public API](https://www.coingecko.com/en/api) (completely free, **no API key required**)
and simulates order execution locally.

---

## How It Works

- Fetches the current live USD price for the requested symbol from CoinGecko
- Simulates MARKET / LIMIT / STOP-LIMIT order execution using that real price
- Logs all activity to `trading_bot.log`
- No account, no API key, no signup needed

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # CoinGecko API client (no key needed)
│   ├── orders.py          # Order simulation logic with live prices
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Logging setup
├── cli.py                 # CLI entry point
├── README.md
└── requirements.txt
```

---

## Supported Symbols

| Symbol     | Coin          |
|------------|---------------|
| BTCUSDT    | Bitcoin       |
| ETHUSDT    | Ethereum      |
| BNBUSDT    | BNB           |
| SOLUSDT    | Solana        |
| XRPUSDT    | XRP           |
| ADAUSDT    | Cardano       |
| DOGEUSDT   | Dogecoin      |
| DOTUSDT    | Polkadot      |
| MATICUSDT  | Polygon       |
| LTCUSDT    | Litecoin      |

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. No API key needed!

Just run the CLI directly — no environment variables required.

---

## How to Run

Run from inside the `trading_bot/` directory:

```bash
cd trading_bot
```

### Place a MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Example output:**
```
--- Order Request Summary ---
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
-----------------------------
  Live Market Price: $67,432.0000

--- Order Response ---
  Order ID     : A3F1C9D2E8B04712
  Status       : FILLED
  Executed Qty : 0.001
  Avg Price    : $67,432.0000
  Total Value  : $67.43
----------------------

Order placed successfully.
```

### Place a LIMIT order

```bash
python cli.py --symbol ETHUSDT --side BUY --type LIMIT --quantity 0.5 --price 3000
```

### Place a STOP-LIMIT order (Bonus)

```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP --quantity 0.001 --price 60000 --stop-price 61000
```

---

## CLI Arguments

| Argument       | Required     | Description                                          |
|----------------|--------------|------------------------------------------------------|
| `--symbol`     | Yes          | Trading pair, e.g. `BTCUSDT`                         |
| `--side`       | Yes          | `BUY` or `SELL`                                      |
| `--type`       | Yes          | `MARKET`, `LIMIT`, or `STOP`                         |
| `--quantity`   | Yes          | Order quantity (positive number)                     |
| `--price`      | Conditional  | Required for `LIMIT` and `STOP` orders               |
| `--stop-price` | Conditional  | Required for `STOP` orders                           |

---

## Order Simulation Logic

| Order Type  | Fills When                                              |
|-------------|----------------------------------------------------------|
| MARKET      | Always fills at current live price                       |
| LIMIT BUY   | Fills if limit price >= live price, else stays NEW       |
| LIMIT SELL  | Fills if limit price <= live price, else stays NEW       |
| STOP BUY    | Triggers if live price >= stop price, else stays NEW     |
| STOP SELL   | Triggers if live price <= stop price, else stays NEW     |

---

## Logging

All activity is logged to **`trading_bot.log`** in the working directory.

- Console: INFO level and above
- Log file: DEBUG level (full request/response details)

---

## Assumptions

- Prices are fetched in USD from CoinGecko's free public API.
- Orders are simulated locally (paper trading) — no real money involved.
- Order IDs are randomly generated UUIDs for tracking purposes.

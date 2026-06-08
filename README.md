# Binance Futures Testnet Trading Bot

A simplified Python trading bot for Binance Futures Testnet (USDT-M) with structured code, CLI interface, logging, and error handling.

## Features

- Place **Market**, **Limit**, and **Stop-Limit** orders
- CLI interface with argparse (symbol, side, type, quantity, price)
- Input validation with clear error messages
- Logging of API requests, responses, and errors to `logs/trading_bot.log`
- Structured code: separate client/API layer and command/CLI layer
- Exception handling for invalid input, API errors, and network failures

## Prerequisites

- Python 3.7+
- Binance Futures Testnet account and API credentials (https://testnet.binancefuture.com)

## Setup

1. Clone the repository and install dependencies:

```bash
pip install -r requirements.txt
```

2. Set up your API credentials:

**Option A: Using .env file (Recommended)**

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your API credentials
nano .env
```

Then add your credentials:
```
BINANCE_TESTNET_API_KEY=your_api_key_here
BINANCE_TESTNET_API_SECRET=your_api_secret_here
```

**Option B: Using environment variables directly**

```bash
export BINANCE_TESTNET_API_KEY="your_api_key_here"
export BINANCE_TESTNET_API_SECRET="your_api_secret_here"
```

**Option C: Pass via command line (least secure)**

```bash
python cli.py --api-key "your_key" --api-secret "your_secret" [other args]
```

**Note:** `.env` file is in `.gitignore` to prevent accidental credential commits.

## Usage

### Place a MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a LIMIT order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000
```

### Place a STOP order (bonus)

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP --quantity 0.001 --price 71000 --stop-price 70500
```

### Enable debug logging

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-level DEBUG
```

## Output

Each order prints:
- **Order Request Summary** — symbol, side, type, quantity, price
- **Order Response Details** — orderId, status, executedQty, avgPrice
- **Success/failure message**

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance client wrapper (API layer)
    orders.py          # Order placement logic
    validators.py      # Input validation
    logging_config.py  # Logging setup
  __init__.py
cli.py                 # CLI entry point
README.md
requirements.txt
```

## Logs

All API requests, responses, and errors are logged to `logs/trading_bot.log`. Console shows WARNING+; log file captures DEBUG+.

## Assumptions

- Binance Futures Testnet USDT-M pairs only (e.g. BTCUSDT)
- Quantity and price must conform to the symbol's step size / tick size
- System clock is synchronized (auto time offset sync included)

## Bonus

- **Stop-Limit orders** supported as a third order type

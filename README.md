# trading_bot (Binance Futures Testnet CLI)

Production-quality Python 3.x CLI app to place **MARKET** and **LIMIT** orders on **Binance USDT-M Futures Testnet**.

## Features

- Places **MARKET** and **LIMIT** orders
- Supports **BUY** and **SELL**
- Uses **Binance Futures Testnet** base URL: `https://testnet.binancefuture.com`
- Uses environment variables for credentials (no hardcoding)
- Logs request payloads, responses, and stack traces to `logs/trading_bot.log`

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
    exceptions.py
  cli.py
  README.md
  requirements.txt
```

## Setup

### 1) Create and activate a virtual environment

Windows (PowerShell):

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```
pip install -r trading_bot/requirements.txt
```

### 3) Set environment variables

PowerShell:

```
$env:BINANCE_API_KEY="your_testnet_key"
$env:BINANCE_API_SECRET="your_testnet_secret"
```

You must generate Testnet API keys from Binance Futures Testnet UI and enable Futures permissions.

## How to Run

Run from your repo root (the folder that contains `trading_bot/`).

### Example MARKET

```
python trading_bot/cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Example LIMIT

```
python trading_bot/cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
```

## Output

The CLI prints:

- Order request summary
- Order response details:
  - `orderId`
  - `status`
  - `executedQty`
  - `avgPrice` (if available)
- Success or failure message

## Logs

Logs are written to:

- `logs/trading_bot.log`

They include:

- API request payload
- API response
- Errors with stack traces

## Assumptions

- You have a funded Futures Testnet account.
- The symbol exists on USDT-M futures testnet (e.g., `BTCUSDT`).


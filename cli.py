"""CLI entry point for placing orders on Binance Futures Testnet (USDT-M)."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
import sys
from typing import Any, Dict, Optional

# NOTE: imports from the `trading_bot` package are intentionally done inside `main()`.
# When this file is executed as a script (`python trading_bot/cli.py`), Python may not
# have the repo root on `sys.path` yet.

_LOG = logging.getLogger(__name__)

_THIS_DIR = Path(__file__).resolve().parent


def _ensure_repo_root_on_syspath() -> None:
    """Ensure imports work when running `python trading_bot/cli.py` or `python cli.py`.

    The project is a package named `trading_bot`. When executed as a script,
    Python may not include the repository root on `sys.path`, causing
    `ModuleNotFoundError: No module named 'trading_bot'`.
    """

    repo_root = _THIS_DIR.parent
    repo_root_str = str(repo_root)
    if repo_root_str not in sys.path:
        sys.path.insert(0, repo_root_str)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Place orders on Binance Futures Testnet (USDT-M)")
    parser.add_argument("--symbol", required=True, help="Trading symbol e.g., BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    parser.add_argument("--type", required=True, choices=["MARKET", "LIMIT", "market", "limit"], help="Order type")
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", type=float, help="Order price (required for LIMIT)")
    return parser


def _print_summary(req: "OrderRequest") -> None:
    print("Order request summary:")
    print(f"  symbol      : {req.symbol}")
    print(f"  side        : {req.side}")
    print(f"  type        : {req.order_type}")
    print(f"  quantity    : {req.quantity}")
    print(f"  price       : {req.price if req.price is not None else '-'}")


def _print_response(resp: Dict[str, Any]) -> None:
    print("Order response details:")
    print(f"  orderId     : {resp.get('orderId')}")
    print(f"  status      : {resp.get('status')}")
    print(f"  executedQty : {resp.get('executedQty')}")

    # Binance may include avgPrice for some responses (or can be derived).
    avg_price = resp.get("avgPrice")
    if avg_price is None:
        avg_price = resp.get("averagePrice")
    print(f"  avgPrice    : {avg_price if avg_price is not None else '-'}")


def main(argv: Optional[list[str]] = None) -> int:
    _ensure_repo_root_on_syspath()

    from trading_bot.bot.exceptions import BinanceAPIError, ConfigError, NetworkError, ValidationError
    from trading_bot.bot.logging_config import configure_logging
    from trading_bot.bot.client import BinanceFuturesTestnetClient
    from trading_bot.bot.orders import OrderRequest, place_order
    from trading_bot.bot.validators import (
        validate_order_type,
        validate_price,
        validate_quantity,
        validate_side,
        validate_symbol,
    )
    from dotenv import load_dotenv

    configure_logging()

    # Prefer a repo-local .env. Your IDE currently has: trading_bot/bot/.env
    dotenv_path = _THIS_DIR / "bot" / ".env"
    if not dotenv_path.exists():
        dotenv_path = _THIS_DIR / ".env"
    load_dotenv(dotenv_path=dotenv_path, override=False)
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)

        req = OrderRequest(symbol=symbol, side=side, order_type=order_type, quantity=quantity, price=price)
        _print_summary(req)

        client = BinanceFuturesTestnetClient()
        resp = place_order(client, req)

        _print_response(resp)
        print("SUCCESS: Order placed successfully")
        return 0

    except ValidationError as e:
        _LOG.warning("validation_error: %s", e)
        print(f"FAILED: {e}")
        return 2
    except ConfigError as e:
        _LOG.error("config_error: %s", e, exc_info=True)
        print(f"FAILED: {e}")
        return 3
    except (NetworkError, BinanceAPIError) as e:
        _LOG.error("api_error: %s", e, exc_info=True)
        print(f"FAILED: {e}")
        return 4
    except Exception as e:
        _LOG.error("unexpected_error: %s", e, exc_info=True)
        print(f"FAILED: Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

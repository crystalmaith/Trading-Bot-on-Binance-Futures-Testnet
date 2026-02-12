"""Validation utilities for CLI inputs."""

from __future__ import annotations

from typing import Optional

from .exceptions import ValidationError


def validate_symbol(symbol: str) -> str:
    """Validate Binance symbol (simple validation)."""
    if not symbol or not symbol.isalnum():
        raise ValidationError("--symbol must be a non-empty alphanumeric string (e.g., BTCUSDT)")
    return symbol.upper()


def validate_side(side: str) -> str:
    side_u = side.upper()
    if side_u not in {"BUY", "SELL"}:
        raise ValidationError("--side must be BUY or SELL")
    return side_u


def validate_order_type(order_type: str) -> str:
    t = order_type.upper()
    if t not in {"MARKET", "LIMIT"}:
        raise ValidationError("--type must be MARKET or LIMIT")
    return t


def validate_quantity(quantity: float) -> float:
    try:
        q = float(quantity)
    except (TypeError, ValueError) as e:
        raise ValidationError("--quantity must be a number") from e

    if q <= 0:
        raise ValidationError("--quantity must be > 0")
    return q


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("--price is required when --type is LIMIT")
        try:
            p = float(price)
        except (TypeError, ValueError) as e:
            raise ValidationError("--price must be a number") from e
        if p <= 0:
            raise ValidationError("--price must be > 0")
        return p

    # MARKET
    if price is not None:
        raise ValidationError("--price must NOT be provided when --type is MARKET")
    return None

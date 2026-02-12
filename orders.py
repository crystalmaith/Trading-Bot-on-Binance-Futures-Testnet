"""Order placement logic."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Dict, Optional

from .client import BinanceFuturesTestnetClient


_LOG = logging.getLogger(__name__)


@dataclass(frozen=True)
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None


def place_order(client: BinanceFuturesTestnetClient, req: OrderRequest) -> Dict[str, Any]:
    """Place an order via the REST client."""

    _LOG.info(
        "order_request symbol=%s side=%s type=%s quantity=%s price=%s",
        req.symbol,
        req.side,
        req.order_type,
        req.quantity,
        req.price,
    )

    resp = client.create_order(
        symbol=req.symbol,
        side=req.side,
        order_type=req.order_type,
        quantity=req.quantity,
        price=req.price,
    )

    _LOG.info("order_response %s", resp)
    return resp

"""Binance USDT-M Futures Testnet REST client wrapper."""

from __future__ import annotations

import hashlib
import hmac
import logging
import os
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .exceptions import BinanceAPIError, ConfigError, NetworkError


_LOG = logging.getLogger(__name__)


@dataclass(frozen=True)
class BinanceCredentials:
    api_key: str
    api_secret: str


class BinanceFuturesTestnetClient:
    """Minimal REST client for Binance USDT-M Futures Testnet."""

    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(
        self,
        credentials: Optional[BinanceCredentials] = None,
        timeout_s: float = 10.0,
    ) -> None:
        if credentials is None:
            api_key = os.getenv("BINANCE_API_KEY")
            api_secret = os.getenv("BINANCE_API_SECRET")
            if not api_key or not api_secret:
                raise ConfigError(
                    "Missing BINANCE_API_KEY / BINANCE_API_SECRET environment variables."
                )
            credentials = BinanceCredentials(api_key=api_key, api_secret=api_secret)

        self._cred = credentials
        self._timeout_s = timeout_s
        self._session = requests.Session()
        self._session.headers.update({"X-MBX-APIKEY": self._cred.api_key})

    def _sign(self, params: Dict[str, Any]) -> str:
        query = urlencode(params, doseq=True)
        sig = hmac.new(
            self._cred.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return sig

    def _request(
        self,
        method: str,
        path: str,
        *,
        signed: bool,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{self.BASE_URL}{path}"
        params = dict(params or {})

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._sign(params)

        _LOG.info("api_request method=%s url=%s payload=%s", method, url, params)

        try:
            resp = self._session.request(
                method=method,
                url=url,
                params=params if method.upper() == "GET" else None,
                data=params if method.upper() != "GET" else None,
                timeout=self._timeout_s,
            )
        except requests.RequestException as e:
            _LOG.exception("network_error")
            raise NetworkError(f"Network failure: {e}") from e

        text = resp.text
        try:
            data = resp.json() if text else {}
        except ValueError:
            data = {"raw": text}

        _LOG.info("api_response http_status=%s body=%s", resp.status_code, data)

        if resp.status_code >= 400:
            msg = None
            code = None
            if isinstance(data, dict):
                msg = data.get("msg")
                code = data.get("code")
            raise BinanceAPIError(
                message=msg or f"Binance API error (HTTP {resp.status_code})",
                code=code,
                http_status=resp.status_code,
            )

        if isinstance(data, dict) and "code" in data and data.get("code") not in (0, None):
            raise BinanceAPIError(
                message=str(data.get("msg") or "Binance API error"),
                code=int(data.get("code")),
                http_status=resp.status_code,
            )

        if not isinstance(data, dict):
            raise BinanceAPIError("Unexpected response type from Binance")

        return data

    def create_order(
        self,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        if order_type == "LIMIT":
            if price is None:
                raise ValueError("price is required for LIMIT")
            params["price"] = price
            params["timeInForce"] = time_in_force

        return self._request("POST", "/fapi/v1/order", signed=True, params=params)

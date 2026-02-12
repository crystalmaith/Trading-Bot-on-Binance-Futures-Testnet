"""
Custom exceptions for the trading bot.
"""


class TradingBotError(Exception):
    """Base exception for all trading bot related errors."""
    pass


class ConfigurationError(TradingBotError):
    """Raised when there is a configuration error."""
    pass


class ValidationError(TradingBotError):
    """Raised when input validation fails."""
    pass


class OrderError(TradingBotError):
    """Raised when there is an error with order placement or management."""
    pass


class APIError(TradingBotError):
    """Raised when there is an error communicating with the exchange API."""
    def __init__(self, message: str, status_code: int = None, response=None):
        self.status_code = status_code
        self.response = response
        super().__init__(message)


class AuthenticationError(APIError):
    """Raised when there is an authentication error with the exchange API."""
    pass


class RateLimitError(APIError):
    """Raised when the rate limit is exceeded."""
    pass

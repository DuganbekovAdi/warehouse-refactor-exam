class OrderError(ValueError):
    """Base exception for invalid orders."""


class UnknownProductError(OrderError):
    """Raised when an order references an unknown product."""


class InsufficientStockError(OrderError):
    """Raised when the requested quantity exceeds available inventory."""

from dataclasses import dataclass
from decimal import Decimal

from warehouse.errors import OrderError


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    unit_price: Decimal

    def __post_init__(self) -> None:
        if not self.sku.strip() or not self.name.strip():
            raise OrderError("Product SKU and name must not be empty")
        if not isinstance(self.unit_price, Decimal):
            raise OrderError("Product price must be a Decimal")
        if not self.unit_price.is_finite() or self.unit_price < 0:
            raise OrderError("Product price must be finite and non-negative")


@dataclass(frozen=True)
class CartLine:
    sku: str
    quantity: int

    def __post_init__(self) -> None:
        if not self.sku.strip():
            raise OrderError("Product SKU must not be empty")
        if (
            isinstance(self.quantity, bool)
            or not isinstance(self.quantity, int)
            or self.quantity <= 0
        ):
            raise OrderError("Quantity must be a positive integer")


@dataclass(frozen=True)
class OrderItem:
    sku: str
    name: str
    quantity: int
    unit_price: Decimal
    line_total: Decimal


@dataclass(frozen=True)
class Order:
    order_id: str
    customer_type: str
    payment_method: str
    items: tuple[OrderItem, ...]
    subtotal: Decimal
    discount_rate: Decimal
    discount_amount: Decimal
    shipping: Decimal
    payment_fee: Decimal
    tax: Decimal
    total: Decimal

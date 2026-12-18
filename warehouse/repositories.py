import json
from pathlib import Path
from typing import Protocol

from warehouse.errors import InsufficientStockError, UnknownProductError
from warehouse.models import Order, Product


class InventoryRepository(Protocol):
    def get_product(self, sku: str) -> Product: ...

    def get_stock(self, sku: str) -> int: ...

    def reduce_stock(self, sku: str, quantity: int) -> None: ...


class OrderRepository(Protocol):
    def save(self, order: Order) -> None: ...


class InMemoryInventory:
    def __init__(self, products: dict[str, Product], stock: dict[str, int]) -> None:
        self._products = dict(products)
        self._stock = dict(stock)
        if set(self._products) != set(self._stock):
            raise ValueError("Every product must have an inventory entry")
        if any(
            isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0
            for quantity in self._stock.values()
        ):
            raise ValueError("Stock must be a non-negative integer")

    def get_product(self, sku: str) -> Product:
        try:
            return self._products[sku]
        except KeyError as error:
            raise UnknownProductError(f"Unknown product: {sku}") from error

    def get_stock(self, sku: str) -> int:
        self.get_product(sku)
        return self._stock[sku]

    def reduce_stock(self, sku: str, quantity: int) -> None:
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be a positive integer")
        available = self.get_stock(sku)
        if quantity > available:
            raise InsufficientStockError(
                f"Requested {quantity} of {sku}, but only {available} available"
            )
        self._stock[sku] = available - quantity


class InMemoryOrderRepository:
    def __init__(self) -> None:
        self.orders: list[Order] = []

    def save(self, order: Order) -> None:
        self.orders.append(order)


class JsonOrderRepository:
    def __init__(self, path: Path) -> None:
        self._path = path

    def save(self, order: Order) -> None:
        if self._path.exists():
            with self._path.open(encoding="utf-8") as file:
                orders = json.load(file)
        else:
            orders = []

        orders.append(
            {
                "order_id": order.order_id,
                "customer_type": order.customer_type,
                "payment_method": order.payment_method,
                "items": [
                    {
                        "sku": item.sku,
                        "name": item.name,
                        "quantity": item.quantity,
                        "unit_price": str(item.unit_price),
                        "line_total": str(item.line_total),
                    }
                    for item in order.items
                ],
                "subtotal": str(order.subtotal),
                "discount_rate": str(order.discount_rate),
                "discount_amount": str(order.discount_amount),
                "shipping": str(order.shipping),
                "payment_fee": str(order.payment_fee),
                "tax": str(order.tax),
                "total": str(order.total),
            }
        )
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("w", encoding="utf-8") as file:
            json.dump(orders, file, ensure_ascii=False, indent=2)

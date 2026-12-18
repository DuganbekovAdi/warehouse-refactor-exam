import json
from decimal import Decimal
from pathlib import Path

import pytest

from warehouse.errors import OrderError
from warehouse.models import CartLine, Product
from warehouse.repositories import (
    InMemoryInventory,
    InMemoryOrderRepository,
    JsonOrderRepository,
)
from warehouse.service import OrderService


def test_json_repository_persists_multiple_orders(tmp_path: Path) -> None:
    path = tmp_path / "data" / "orders.json"
    repository = JsonOrderRepository(path)
    inventory = InMemoryInventory(
        {"widget": Product("widget", "Widget", Decimal("10"))}, {"widget": 2}
    )
    service = OrderService(inventory, repository)

    service.create_order((CartLine("widget", 1),))
    service.create_order((CartLine("widget", 1),))

    saved_orders = json.loads(path.read_text(encoding="utf-8"))
    assert len(saved_orders) == 2
    assert saved_orders[0]["items"][0]["sku"] == "widget"
    assert saved_orders[0]["total"] == "612.00"


def test_in_memory_repository_starts_empty() -> None:
    repository = InMemoryOrderRepository()

    assert repository.orders == []


@pytest.mark.parametrize("price", [Decimal("NaN"), Decimal("Infinity")])
def test_product_rejects_non_finite_price(price: Decimal) -> None:
    with pytest.raises(OrderError, match="finite"):
        Product("widget", "Widget", price)


@pytest.mark.parametrize("quantity", [0, -1, 1.5, True])
def test_inventory_rejects_invalid_stock_reduction(
    quantity: int,
) -> None:
    inventory = InMemoryInventory(
        {"widget": Product("widget", "Widget", Decimal("10"))}, {"widget": 2}
    )

    with pytest.raises(ValueError, match="positive integer"):
        inventory.reduce_stock("widget", quantity)

    assert inventory.get_stock("widget") == 2

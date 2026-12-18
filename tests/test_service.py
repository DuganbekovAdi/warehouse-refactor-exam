from decimal import Decimal

import pytest

from warehouse.errors import InsufficientStockError, OrderError, UnknownProductError
from warehouse.models import CartLine, Product
from warehouse.repositories import InMemoryInventory, InMemoryOrderRepository
from warehouse.service import OrderService


@pytest.fixture
def inventory() -> InMemoryInventory:
    products = {
        "widget": Product("widget", "Widget", Decimal("1000")),
        "gadget": Product("gadget", "Gadget", Decimal("20000")),
    }
    return InMemoryInventory(products, {"widget": 10, "gadget": 5})


@pytest.fixture
def service(
    inventory: InMemoryInventory,
) -> tuple[OrderService, InMemoryOrderRepository]:
    orders = InMemoryOrderRepository()
    return OrderService(inventory, orders), orders


def test_regular_order_calculates_shipping_and_tax(
    service: tuple[OrderService, InMemoryOrderRepository],
) -> None:
    order_service, _ = service

    order = order_service.create_order((CartLine("widget", 1),))

    assert order.subtotal == Decimal("1000.00")
    assert order.shipping == Decimal("500")
    assert order.tax == Decimal("300.00")
    assert order.total == Decimal("1800.00")


def test_customer_and_volume_discounts_are_combined(
    service: tuple[OrderService, InMemoryOrderRepository],
) -> None:
    order_service, _ = service

    order = order_service.create_order((CartLine("gadget", 2),), customer_type="member")

    assert order.discount_rate == Decimal("0.07")
    assert order.discount_amount == Decimal("2800.00")
    assert order.shipping == Decimal("0")


def test_invoice_fee_is_included_in_taxable_total(
    service: tuple[OrderService, InMemoryOrderRepository],
) -> None:
    order_service, _ = service

    order = order_service.create_order(
        (CartLine("widget", 1),), payment_method="invoice"
    )

    assert order.payment_fee == Decimal("100")
    assert order.tax == Decimal("320.00")
    assert order.total == Decimal("1920.00")


def test_exact_stock_boundary_succeeds_and_decrements_inventory(
    inventory: InMemoryInventory,
) -> None:
    order_service = OrderService(inventory, InMemoryOrderRepository())

    order_service.create_order((CartLine("widget", 10),))

    assert inventory.get_stock("widget") == 0


def test_duplicate_cart_lines_are_aggregated_before_stock_check(
    inventory: InMemoryInventory,
) -> None:
    order_service = OrderService(inventory, InMemoryOrderRepository())

    with pytest.raises(InsufficientStockError):
        order_service.create_order((CartLine("widget", 6), CartLine("widget", 5)))

    assert inventory.get_stock("widget") == 10


def test_empty_cart_is_rejected(
    service: tuple[OrderService, InMemoryOrderRepository],
) -> None:
    order_service, orders = service

    with pytest.raises(OrderError, match="at least one item"):
        order_service.create_order(())

    assert orders.orders == []


def test_unknown_product_is_rejected(
    service: tuple[OrderService, InMemoryOrderRepository],
) -> None:
    order_service, _ = service

    with pytest.raises(UnknownProductError, match="missing"):
        order_service.create_order((CartLine("missing", 1),))


@pytest.mark.parametrize("quantity", [0, -1, 1.5, True])
def test_invalid_quantity_is_rejected(quantity: int) -> None:
    with pytest.raises(OrderError, match="positive integer"):
        CartLine("widget", quantity)


@pytest.mark.parametrize(
    ("customer_type", "payment_method"),
    [("unknown", "card"), ("regular", "crypto")],
)
def test_unsupported_customer_or_payment_is_rejected(
    service: tuple[OrderService, InMemoryOrderRepository],
    customer_type: str,
    payment_method: str,
) -> None:
    order_service, _ = service

    with pytest.raises(OrderError, match="Unknown"):
        order_service.create_order(
            (CartLine("widget", 1),),
            customer_type=customer_type,
            payment_method=payment_method,
        )


def test_successful_order_is_saved(
    service: tuple[OrderService, InMemoryOrderRepository],
) -> None:
    order_service, orders = service

    order = order_service.create_order((CartLine("widget", 1),))

    assert orders.orders == [order]
    assert order.order_id

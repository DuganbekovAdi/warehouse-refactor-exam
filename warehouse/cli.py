from decimal import Decimal, InvalidOperation
from pathlib import Path

from warehouse.errors import OrderError
from warehouse.models import CartLine, Product
from warehouse.repositories import InMemoryInventory, JsonOrderRepository
from warehouse.service import OrderService

PRODUCTS = {
    "keyboard": Product("keyboard", "Keyboard", Decimal("2500")),
    "mouse": Product("mouse", "Mouse", Decimal("900")),
    "monitor": Product("monitor", "Monitor", Decimal("18000")),
}
INITIAL_STOCK = {"keyboard": 12, "mouse": 25, "monitor": 4}


def build_service() -> OrderService:
    inventory = InMemoryInventory(PRODUCTS, INITIAL_STOCK)
    return OrderService(inventory, JsonOrderRepository(Path("orders.json")))


def main() -> None:
    service = build_service()
    print("Available products:")
    for product in PRODUCTS.values():
        print(f"{product.sku}: {product.name} - {product.unit_price}")

    cart: list[CartLine] = []
    while (sku := input("Product SKU (or done): ").strip()) != "done":
        quantity_text = input("Quantity: ").strip()
        try:
            cart.append(CartLine(sku=sku, quantity=int(quantity_text)))
        except (ValueError, InvalidOperation) as error:
            print(f"Invalid item: {error}")
            continue

    customer_type = input("Customer type (regular/member/vip/wholesale): ").strip()
    method = input("Payment method (card/cash/invoice): ").strip()
    try:
        order = service.create_order(
            tuple(cart), customer_type=customer_type, payment_method=method
        )
    except OrderError as error:
        print(f"Order failed: {error}")
        return

    print(f"Order {order.order_id} saved. Total: {order.total}")

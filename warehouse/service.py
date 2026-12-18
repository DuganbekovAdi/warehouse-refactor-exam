from decimal import Decimal
from uuid import uuid4

from warehouse.errors import InsufficientStockError, OrderError
from warehouse.models import CartLine, Order, OrderItem
from warehouse.pricing import (
    TAX_RATE,
    discount_rate,
    money,
    payment_fee,
    shipping_cost,
)
from warehouse.repositories import InventoryRepository, OrderRepository


class OrderService:
    def __init__(
        self,
        inventory: InventoryRepository,
        order_repository: OrderRepository,
    ) -> None:
        self._inventory = inventory
        self._order_repository = order_repository

    def create_order(
        self,
        cart: tuple[CartLine, ...],
        customer_type: str = "regular",
        payment_method: str = "card",
    ) -> Order:
        if not cart:
            raise OrderError("Cart must contain at least one item")

        quantities: dict[str, int] = {}
        for line in cart:
            quantities[line.sku] = quantities.get(line.sku, 0) + line.quantity

        items: list[OrderItem] = []
        subtotal = Decimal("0")
        for sku, quantity in quantities.items():
            product = self._inventory.get_product(sku)
            available = self._inventory.get_stock(sku)
            if quantity > available:
                raise InsufficientStockError(
                    f"Requested {quantity} of {sku}, but only {available} available"
                )
            line_total = money(product.unit_price * quantity)
            subtotal += line_total
            items.append(
                OrderItem(
                    sku=sku,
                    name=product.name,
                    quantity=quantity,
                    unit_price=product.unit_price,
                    line_total=line_total,
                )
            )

        subtotal = money(subtotal)
        rate = discount_rate(customer_type, subtotal)
        discount_amount = money(subtotal * rate)
        discounted_subtotal = subtotal - discount_amount
        shipping = shipping_cost(discounted_subtotal)
        fee = payment_fee(payment_method)
        tax = money((discounted_subtotal + shipping + fee) * TAX_RATE)
        total = money(discounted_subtotal + shipping + fee + tax)

        order = Order(
            order_id=str(uuid4()),
            customer_type=customer_type,
            payment_method=payment_method,
            items=tuple(items),
            subtotal=subtotal,
            discount_rate=rate,
            discount_amount=discount_amount,
            shipping=shipping,
            payment_fee=fee,
            tax=tax,
            total=total,
        )

        self._order_repository.save(order)
        for sku, quantity in quantities.items():
            self._inventory.reduce_stock(sku, quantity)
        return order

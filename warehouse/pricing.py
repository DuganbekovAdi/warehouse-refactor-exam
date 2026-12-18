from decimal import ROUND_HALF_UP, Decimal

from warehouse.errors import OrderError

MONEY_PRECISION = Decimal("0.01")
TAX_RATE = Decimal("0.20")
LOW_SHIPPING_THRESHOLD = Decimal("10000")
STANDARD_SHIPPING_THRESHOLD = Decimal("25000")
LOW_SHIPPING_FEE = Decimal("500")
STANDARD_SHIPPING_FEE = Decimal("250")
CUSTOMER_DISCOUNTS = {
    "regular": Decimal("0"),
    "member": Decimal("0.05"),
    "vip": Decimal("0.10"),
    "wholesale": Decimal("0.15"),
}
PAYMENT_FEES = {
    "card": Decimal("0"),
    "cash": Decimal("0"),
    "invoice": Decimal("100"),
}
VOLUME_DISCOUNTS = (
    (Decimal("50000"), Decimal("0.05")),
    (Decimal("20000"), Decimal("0.02")),
    (Decimal("10000"), Decimal("0.01")),
)


def money(amount: Decimal) -> Decimal:
    return amount.quantize(MONEY_PRECISION, rounding=ROUND_HALF_UP)


def discount_rate(customer_type: str, subtotal: Decimal) -> Decimal:
    try:
        customer_discount = CUSTOMER_DISCOUNTS[customer_type]
    except KeyError as error:
        raise OrderError(f"Unknown customer type: {customer_type}") from error

    volume_discount = next(
        (rate for threshold, rate in VOLUME_DISCOUNTS if subtotal > threshold),
        Decimal("0"),
    )
    return customer_discount + volume_discount


def payment_fee(payment_method: str) -> Decimal:
    try:
        return PAYMENT_FEES[payment_method]
    except KeyError as error:
        raise OrderError(f"Unknown payment method: {payment_method}") from error


def shipping_cost(discounted_subtotal: Decimal) -> Decimal:
    if discounted_subtotal < LOW_SHIPPING_THRESHOLD:
        return LOW_SHIPPING_FEE
    if discounted_subtotal < STANDARD_SHIPPING_THRESHOLD:
        return STANDARD_SHIPPING_FEE
    return Decimal("0")

"""Unrefactored v1 baseline, retained for before/after comparison."""

import json
import os
import random
import sys
import time


PRODUCTS = {
    "keyboard": {"name": "Keyboard", "price": 2500, "stock": 12},
    "mouse": {"name": "Mouse", "price": 900, "stock": 25},
    "monitor": {"name": "Monitor", "price": 18000, "stock": 4},
}
ORDERS_FILE = "orders.json"


def process_orders(cart=[], customer="regular", payment="card", save=True):
    print("=== Warehouse order service ===")
    total = 0
    items = []
    stock_updates = {}

    if customer == "regular":
        discount = 0
    elif customer == "member":
        discount = 0.05
    elif customer == "vip":
        discount = 0.1
    elif customer == "wholesale":
        discount = 0.15
    else:
        discount = 0

    if payment == "card":
        payment_fee = 0
    elif payment == "cash":
        payment_fee = 0
    elif payment == "invoice":
        payment_fee = 100
    else:
        payment_fee = 300

    if len(cart) == 0:
        print("Cart is empty")
        return None

    for row in cart:
        if isinstance(row, str):
            product_id = row
            quantity = 1
        elif isinstance(row, dict):
            product_id = row.get("product")
            quantity = row.get("quantity", 1)
        else:
            print("Bad cart row")
            continue

        if product_id not in PRODUCTS:
            print("Product not found: " + str(product_id))
            continue

        product = PRODUCTS[product_id]
        if quantity <= 0:
            print("Bad quantity")
            continue
        if product["stock"] < quantity:
            print("Not enough stock for " + product["name"])
            continue

        unit_price = product["price"]
        row_total = unit_price * quantity
        total = total + row_total
        items.append(
            {
                "product": product_id,
                "name": product["name"],
                "quantity": quantity,
                "unit_price": unit_price,
                "total": row_total,
            }
        )
        stock_updates[product_id] = quantity

    if len(items) == 0:
        print("No valid items")
        return None

    if total > 50000:
        discount = discount + 0.05
    elif total > 20000:
        discount = discount + 0.02
    elif total > 10000:
        discount = discount + 0.01
    elif total > 5000:
        discount = discount + 0

    discount_amount = total * discount
    discounted_total = total - discount_amount

    if discounted_total < 10000:
        shipping = 500
    elif discounted_total < 25000:
        shipping = 250
    else:
        shipping = 0

    if payment == "card":
        fee = discounted_total * payment_fee
    elif payment == "cash":
        fee = discounted_total * payment_fee
    elif payment == "invoice":
        fee = payment_fee
    else:
        fee = payment_fee

    tax = (discounted_total + shipping + fee) * 0.2
    final_total = discounted_total + shipping + fee + tax

    if save:
        if os.path.exists(ORDERS_FILE):
            try:
                file = open(ORDERS_FILE, "r")
                orders = json.load(file)
                file.close()
            except:
                orders = []
        else:
            orders = []

        order = {
            "id": str(int(time.time())) + str(random.randint(10, 99)),
            "customer": customer,
            "items": items,
            "subtotal": total,
            "discount": discount_amount,
            "shipping": shipping,
            "fee": fee,
            "tax": tax,
            "total": final_total,
        }
        orders.append(order)
        file = open(ORDERS_FILE, "w")
        json.dump(orders, file, indent=2)
        file.close()

        for product_id, quantity in stock_updates.items():
            PRODUCTS[product_id]["stock"] = PRODUCTS[product_id]["stock"] - quantity

        print("Order saved: " + order["id"])
        print("Total: " + str(round(final_total, 2)))
        return order

    return {
        "customer": customer,
        "items": items,
        "subtotal": total,
        "discount": discount_amount,
        "shipping": shipping,
        "fee": fee,
        "tax": tax,
        "total": final_total,
    }


def main():
    print("Available products:")
    for product_id in PRODUCTS:
        print(
            product_id
            + " - "
            + PRODUCTS[product_id]["name"]
            + " - "
            + str(PRODUCTS[product_id]["price"])
            + " (stock "
            + str(PRODUCTS[product_id]["stock"])
            + ")"
        )

    cart = []
    while True:
        product_id = input("Product (or done): ").strip()
        if product_id == "done":
            break
        if product_id not in PRODUCTS:
            print("Unknown product")
            continue
        quantity = input("Quantity: ").strip()
        try:
            quantity = int(quantity)
        except:
            print("Quantity must be a number")
            continue
        cart.append({"product": product_id, "quantity": quantity})

    print("Customer: regular, member, vip, wholesale")
    customer = input("Customer type: ").strip()
    payment = input("Payment: card, cash, invoice: ").strip()
    result = process_orders(cart, customer, payment)
    if result:
        print("Thanks for your order")


if __name__ == "__main__":
    main()

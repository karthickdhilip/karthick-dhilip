from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

OUTPUT_DIR = Path("data/synthetic")
RANDOM_SEED = 42
CUSTOMER_COUNT = 500
PRODUCT_COUNT = 100
ORDER_COUNT = 3000

FIRST_NAMES = [
    "Aarav",
    "Diya",
    "Karthik",
    "Meera",
    "Arjun",
    "Ananya",
    "Vikram",
    "Isha",
    "Rahul",
    "Priya",
]
LAST_NAMES = ["Sharma", "Iyer", "Patel", "Nair", "Reddy", "Das", "Rao", "Kapoor", "Mehta", "Khan"]
REGIONS = ["North", "South", "East", "West", "Central"]
SEGMENTS = ["Retail", "SMB", "Enterprise"]
CATEGORIES = ["Electronics", "Office Supplies", "Furniture", "Grocery", "Apparel"]
STATUSES = ["created", "processing", "shipped", "completed", "pending", "cancelled"]
PAYMENT_METHODS = ["card", "upi", "net_banking", "wallet"]


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def generate_customers() -> list[dict[str, object]]:
    customers = []
    for customer_id in range(1, CUSTOMER_COUNT + 1):
        customers.append(
            {
                "customer_id": customer_id,
                "customer_name": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
                "region": random.choice(REGIONS),
                "segment": random.choice(SEGMENTS),
                "signup_date": (
                    date.today() - timedelta(days=random.randint(90, 1500))
                ).isoformat(),
            }
        )
    return customers


def generate_products() -> list[dict[str, object]]:
    products = []
    for product_id in range(1, PRODUCT_COUNT + 1):
        category = random.choice(CATEGORIES)
        products.append(
            {
                "product_id": product_id,
                "product_name": f"{category} Item {product_id:03d}",
                "category": category,
                "unit_price": round(random.uniform(10, 1500), 2),
            }
        )
    return products


def generate_orders(customers: list[dict[str, object]]) -> list[dict[str, object]]:
    orders = []
    today = date.today()
    required_dates = [today, today - timedelta(days=1), today - timedelta(days=7)]
    for order_id in range(1, ORDER_COUNT + 1):
        customer = random.choice(customers)
        if order_id <= len(required_dates) * 15:
            order_date = required_dates[(order_id - 1) % len(required_dates)]
        else:
            order_date = today - timedelta(days=random.randint(0, 180))
        orders.append(
            {
                "order_id": order_id,
                "customer_id": customer["customer_id"],
                "order_date": order_date.isoformat(),
                "status": random.choices(STATUSES, weights=[15, 18, 20, 32, 10, 5], k=1)[0],
            }
        )
    return orders


def generate_order_items(
    orders: list[dict[str, object]], products: list[dict[str, object]]
) -> list[dict[str, object]]:
    order_items = []
    order_item_id = 1
    product_lookup = {product["product_id"]: product for product in products}
    for order in orders:
        for _ in range(random.randint(1, 4)):
            product_id = random.randint(1, PRODUCT_COUNT)
            product = product_lookup[product_id]
            quantity = random.randint(1, 8)
            unit_price = float(product["unit_price"])
            discount = round(random.choice([0, 0, 0, 0.05, 0.1, 0.15]), 2)
            line_amount = round(quantity * unit_price * (1 - discount), 2)
            order_items.append(
                {
                    "order_item_id": order_item_id,
                    "order_id": order["order_id"],
                    "product_id": product_id,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "discount": discount,
                    "line_amount": line_amount,
                }
            )
            order_item_id += 1
    return order_items


def generate_payments(
    orders: list[dict[str, object]], order_items: list[dict[str, object]]
) -> list[dict[str, object]]:
    totals: dict[int, float] = {}
    for item in order_items:
        order_id = int(item["order_id"])
        totals[order_id] = round(totals.get(order_id, 0.0) + float(item["line_amount"]), 2)

    payments = []
    for payment_id, order in enumerate(orders, start=1):
        status = "paid" if order["status"] in {"shipped", "completed"} else "unpaid"
        if order["status"] == "cancelled":
            status = "refunded"
        payments.append(
            {
                "payment_id": payment_id,
                "order_id": order["order_id"],
                "payment_method": random.choice(PAYMENT_METHODS),
                "payment_status": status,
                "amount": totals[int(order["order_id"])],
            }
        )
    return payments


def main() -> None:
    random.seed(RANDOM_SEED)
    customers = generate_customers()
    products = generate_products()
    orders = generate_orders(customers)
    order_items = generate_order_items(orders, products)
    payments = generate_payments(orders, order_items)

    write_csv(OUTPUT_DIR / "customers.csv", customers)
    write_csv(OUTPUT_DIR / "products.csv", products)
    write_csv(OUTPUT_DIR / "orders.csv", orders)
    write_csv(OUTPUT_DIR / "order_items.csv", order_items)
    write_csv(OUTPUT_DIR / "payments.csv", payments)
    print(f"Generated synthetic data in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()

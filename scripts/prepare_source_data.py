"""Create small, relational Olist CSV fixtures for the local lab."""

import csv
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


BASE_URL = "https://raw.githubusercontent.com/spdrio/Brazilian-E-Commerce-Public-Dataset-by-Olist/master/files"
FILES = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "products": "olist_products_dataset.csv",
}
OUTPUT = Path(__file__).parents[1] / "data" / "source_a"


def read_csv(name: str, directory: Path) -> list[dict[str, str]]:
    source_directory = os.environ.get("OLIST_SOURCE_DIR")
    source_file = "olist_customers.csv" if name == "customers" else FILES[name]
    destination = Path(source_directory) / source_file if source_directory else directory / FILES[name]
    if not source_directory:
        subprocess.run(["curl", "-fsSL", f"{BASE_URL}/{FILES[name]}", "-o", str(destination)], check=True)
    with destination.open(encoding="utf-8") as source:
        return list(csv.DictReader(source))


def write_csv(name: str, rows: list[dict[str, str]], fields: list[str]) -> None:
    with (OUTPUT / name).open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    shutil.rmtree(OUTPUT, ignore_errors=True)
    OUTPUT.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as temporary_directory:
        temporary = Path(temporary_directory)
        customers = read_csv("customers", temporary)[:3000]
        customer_ids = {row["customer_id"] for row in customers}
        orders = [row for row in read_csv("orders", temporary) if row["customer_id"] in customer_ids and row["order_status"] == "delivered"][:3000]
        order_ids = {row["order_id"] for row in orders}
        items = [row for row in read_csv("items", temporary) if row["order_id"] in order_ids][:4000]
        product_ids = {row["product_id"] for row in items}
        products = [row for row in read_csv("products", temporary) if row["product_id"] in product_ids][:2000]
    product_ids = {row["product_id"] for row in products}
    items = [row for row in items if row["product_id"] in product_ids]
    orders_by_id = {row["order_id"]: row for row in orders}

    write_csv("customers.csv", customers, ["customer_id", "customer_unique_id", "customer_city", "customer_state"])
    write_csv("products.csv", products, ["product_id", "product_category_name", "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"])
    order_rows = [
        {
            "order_id": item["order_id"],
            "customer_id": orders_by_id[item["order_id"]]["customer_id"],
            "product_id": item["product_id"],
            "order_timestamp": orders_by_id[item["order_id"]]["order_purchase_timestamp"],
            "quantity": "1",
            "unit_price": item["price"],
            "freight_value": item["freight_value"],
        }
        for item in items
    ]
    write_csv("orders.csv", order_rows, list(order_rows[0]))
    print(f"Wrote {len(customers)} customers, {len(products)} products, and {len(order_rows)} order lines to {OUTPUT}")


if __name__ == "__main__":
    main()

"""Product validation, stock deliveries, and CSV imports."""

import csv
import re


def import_products_csv(inventory, filename):
    with open(filename, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required_columns = {"product_id", "name", "price", "stock"}
        if not required_columns.issubset(reader.fieldnames or []):
            print("CSV must contain product_id, name, price, and stock columns.")
            return
        for product in reader:
            product_id = product.get("product_id") or ""
            product_name = product.get("name") or ""
            try:
                product_price = int(product.get("price") or "")
                product_stock = int(product.get("stock") or "")
            except ValueError:
                print(product_id, "Price and stock must be whole numbers.")
                continue
            add_message = add_product(
                inventory, product_id, product_name, product_price, product_stock
            )
            print(product_id, add_message)


def receive_delivery(selected_product, delivery_quantity):
    if delivery_quantity <= 0:
        return "Quantity must be greater than Zero."
    selected_product["stock"] += delivery_quantity
    return "delivery received"


def add_product(inventory, product_id, name, price, stock):
    product_id = product_id.strip().upper()
    name = name.strip()
    if not product_id:
        return "Product Id cannot be empty"
    if re.fullmatch(r"P[0-9]{3}", product_id) is None:
        return "Product ID must be P followed by three digits, for example P001."
    if not name:
        return "Product name cannot be empty"
    if product_id in inventory:
        return "Product Id already exists"
    if price <= 0:
        return "Price must be greater than zero"
    if stock < 0:
        return "Stock cannot be negative"
    inventory[product_id] = {
        "product_id": product_id, "name": name, "price": price, "stock": stock
    }
    return "Product added"

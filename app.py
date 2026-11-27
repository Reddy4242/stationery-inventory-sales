"""Flask pages and JSON endpoints for the stationery shop demo."""

import os

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from pymongo.errors import PyMongoError
from requests.exceptions import RequestException
from werkzeug.security import check_password_hash

from catalogue import get_catalogue_products
from database import connect_database, load_products, load_sales, save_products, save_sales
from inventory import add_product, receive_delivery
from reports import get_low_stock_products, get_sales_summary
from sales import sell_product

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ["SECRET_KEY"],
    OWNER_USERNAME=os.environ["OWNER_USERNAME"],
    OWNER_PASSWORD_HASH=os.environ["OWNER_PASSWORD_HASH"],
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)
database = connect_database()


@app.before_request
def require_owner_login():
    """Allow login and stylesheets; require a session for shop data."""
    if request.endpoint in ("login", "static"):
        return None
    if session.get("owner_logged_in") is not True:
        if request.path.startswith("/api/"):
            return jsonify({"error": "Login required"}), 401
        return redirect(url_for("login"))
    return None


@app.route("/")
def home():
    sales = load_sales(database)
    inventory = load_products(database)
    return render_template(
        "home.html",
        sales_summary=get_sales_summary(sales),
        low_stock_products=get_low_stock_products(inventory, 5),
    )


@app.route("/products")
def products():
    return render_template("products.html", inventory=load_products(database))


@app.route("/products/add", methods=["GET", "POST"])
def add_product_to_page():
    if request.method == "POST":
        product_id = request.form.get("product_id", "").strip().upper()
        name = request.form.get("name", "")
        try:
            price = int(request.form.get("price", ""))
            stock = int(request.form.get("stock", ""))
        except ValueError:
            return render_template(
                "add_product.html", message="Price and stock must be whole numbers."
            ), 400

        inventory = load_products(database)
        add_message = add_product(inventory, product_id, name, price, stock)
        if add_message == "Product added":
            save_products(database, {product_id: inventory[product_id]})
            flash(add_message)
            return redirect(url_for("products"))
        return render_template("add_product.html", message=add_message), 400
    return render_template("add_product.html")


@app.route("/sales/add", methods=["GET", "POST"])
def sell_product_page():
    if request.method == "POST":
        product_id = request.form.get("product_id", "").strip().upper()
        try:
            sale_quantity = int(request.form.get("quantity", ""))
        except ValueError:
            return render_template(
                "sell_product.html", message="Quantity must be a whole number."
            ), 400

        inventory = load_products(database)
        if product_id not in inventory:
            return render_template("sell_product.html", message="Product not found"), 400
        selected_product = inventory[product_id]
        # Existing sales remain in Atlas; only the new record needs saving.
        new_sales = []
        sale_message = sell_product(selected_product, sale_quantity, new_sales)
        if sale_message == "sale successful":
            save_products(database, {product_id: selected_product})
            save_sales(database, new_sales)
            flash("Sale successful")
            return redirect(url_for("sales_page"))
        return render_template("sell_product.html", message=sale_message), 400
    return render_template("sell_product.html")


@app.route("/deliveries/add", methods=["GET", "POST"])
def receive_delivery_page():
    if request.method == "POST":
        product_id = request.form.get("product_id", "").strip().upper()
        try:
            delivery_quantity = int(request.form.get("quantity", ""))
        except ValueError:
            return render_template(
                "receive_delivery.html", message="Delivery quantity must be a whole number."
            ), 400

        inventory = load_products(database)
        if product_id not in inventory:
            return render_template("receive_delivery.html", message="Product not found"), 400
        selected_product = inventory[product_id]
        delivery_message = receive_delivery(selected_product, delivery_quantity)
        if delivery_message == "delivery received":
            save_products(database, {product_id: selected_product})
            flash("Delivery received")
            return redirect(url_for("products"))
        return render_template("receive_delivery.html", message=delivery_message), 400
    return render_template("receive_delivery.html")


@app.route("/sales")
def sales_page():
    return render_template("sales.html", sales=load_sales(database))


@app.errorhandler(PyMongoError)
def handle_database_error(error):
    app.logger.error("Database operation failed: %s", type(error).__name__)
    message = "Database unavailable. Please try again later."
    if request.path.startswith("/api/"):
        return jsonify({"error": message}), 503
    return message, 503


@app.route("/api/products")
def products_api():
    return jsonify(load_products(database))


@app.route("/api/products/<product_id>")
def product_api(product_id):
    inventory = load_products(database)
    product_id = product_id.strip().upper()
    if product_id not in inventory:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(inventory[product_id])


@app.route("/catalogue")
def catalogue_page():
    try:
        catalogue_products = get_catalogue_products()
    except RequestException:
        return "Catalogue unavailable. Please try again later.", 503
    return render_template("catalogue.html", catalogue_products=catalogue_products)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        password_matches = check_password_hash(app.config["OWNER_PASSWORD_HASH"], password)
        if username == app.config["OWNER_USERNAME"] and password_matches:
            session.clear()
            session["owner_logged_in"] = True
            return redirect(url_for("home"))
        return render_template("login.html", message="Invalid username or password"), 401
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

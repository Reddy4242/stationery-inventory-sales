import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify,  session
from database import connect_database, load_products, save_products, load_sales, save_sales
from inventory import add_product, receive_delivery 
from sales import sell_product
from reports import get_sales_summary, get_low_stock_products  
from pymongo.errors import PyMongoError 
from catalogue import get_catalogue_products
from requests.exceptions import RequestException
from werkzeug.security import check_password_hash


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["OWNER_USERNAME"] = os.environ["OWNER_USERNAME"]
app.config["OWNER_PASSWORD_HASH"] = os.environ["OWNER_PASSWORD_HASH"]

@app.before_request 
def require_owner_login():
    if request.endpoint in ("login", "static"):
        return None

    if session.get("owner_logged_in") is not True:
        if request.path.startswith("/api/"):
            error_message = {"error": "Login required"}
            return jsonify(error_message), 401
        return redirect(url_for("login"))
database = connect_database()
@app.route('/') 
def home():
    sales = load_sales(database)
    sales_summary = get_sales_summary(sales)
    inventory = load_products(database)
    low_stock_products = get_low_stock_products(inventory, 5)
    return render_template("home.html", sales_summary = sales_summary, low_stock_products = low_stock_products)


    
@app.route('/products')
def products():
    get_inventory = load_products(database)
    return render_template("products.html", inventory = get_inventory)


@app.route('/products/add', methods=["GET", "POST"])
def add_product_to_page():
    
    if request.method == "POST":
        product_id = request.form["product_id"]
        name = request.form["name"]
        price = request.form["price"]
        stock = request.form["stock"]

        try:
           price = int(price)
           stock = int(stock)

        except ValueError:
            return render_template("add_product.html", message="Price and stock must be whole numbers."), 400

        inventory = load_products(database)
        add_message = add_product(inventory, product_id, name, price, stock)
    
        if add_message == "Product added":
            save_products(database, inventory)
            flash(add_message)
            return redirect(url_for("products"))
        return render_template("add_product.html", message=add_message)
        
 
    return render_template("add_product.html")


@app.route("/sales/add", methods=["GET","POST"])
def sell_product_page():
    if request.method == "POST":
        product_id =  request.form["product_id"]
        sale_quantity = request.form["quantity"]

        try:
    
            sale_quantity = int(sale_quantity)

        except ValueError:

            add_message = "Quantity must be a whole number."
            return render_template("sell_product.html", message=add_message), 400


        inventory = load_products(database)
        if product_id not in inventory:
            return render_template("sell_product.html", message = "Product not found"), 400
    
    
        selected_product = inventory[product_id]
        sales = load_sales(database)
        sale_message = sell_product(selected_product,sale_quantity, sales)

        if sale_message == "sale successful":
            save_products(database,inventory)
            save_sales(database, sales)
            flash(sale_message)
            return redirect(url_for("sales_page"))
        return render_template("sell_product.html", message = sale_message)
    return render_template("sell_product.html")



@app.route("/deliveries/add", methods =["GET", "POST"])
def receive_delivery_page():

    if request.method == "POST":
        product_id = request.form["product_id"]
        delivery_quantity = request.form["quantity"]

        try:
            delivery_quantity = int(delivery_quantity)

        except ValueError:
            return render_template("receive_delivery.html", message = "Delivery quantity must be a whole number"), 400

        inventory = load_products(database)

        if product_id not in inventory:
            return render_template("receive_delivery.html", message="Product not found"), 400    
    
        selected_product = inventory[product_id]
        delivery_message = receive_delivery(selected_product, delivery_quantity)

        if delivery_message == "delivery received":
            save_products(database, inventory)
            flash(delivery_message)
            return redirect(url_for("products"))

        return render_template("receive_delivery.html", message=delivery_message)
    
    return render_template("receive_delivery.html")


@app.route("/sales")
def sales_page():
    sales = load_sales(database)
    return render_template("sales.html", sales = sales)
    

@app.errorhandler(PyMongoError)
def handle_database_error(error):
    return "Databases unavailable. Please try again later.", 503



@app.route("/api/products")
def products_api():
    inventory = load_products(database)
    return jsonify(inventory)


@app.route("/api/products/<product_id>")
def product_api(product_id):
    inventory = load_products(database)

    if product_id not in inventory:
        error_message = {"error": "Product not found"} 
        return jsonify(error_message), 404

    selected_product = inventory[product_id]
    return jsonify(selected_product)



@app.route("/catalogue")
def catalogue_page():

    try:

        catalogue_products = get_catalogue_products()

    except RequestException:

        return "Catalogue unavailable. Please try again later.", 503
    return render_template("catalogue.html", catalogue_products=catalogue_products)


@app.route("/login", methods = ["GET", "POST"])
def login():
    if request.method=="POST":
        username = request.form["username"]
        password = request.form["password"]

        password_matches = check_password_hash(app.config["OWNER_PASSWORD_HASH"], password)
        if username==app.config["OWNER_USERNAME"] and password_matches:
            session.clear()
            session["owner_logged_in"]= True 
            return redirect(url_for("home"))
        return render_template("login.html", message="Invalid username or password"), 401
    return render_template("login.html")



@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

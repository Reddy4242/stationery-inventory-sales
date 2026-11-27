
import re
import csv 

def import_products_csv(inventory, filename):
    with open(filename, "r", encoding = "utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for product in reader:
            product_id = product["product_id"]
            product_name = product["name"]
            product_price = product["price"]
            product_stock = product["stock"]

            try:
                product_price = int(product_price)
                product_stock = int(product_stock)

            except ValueError:
                print(product_id,"price and stock must be whole number")    
                continue

            add_message= add_product(inventory, product_id, product_name, product_price, product_stock)
            print(product_id, add_message)


def receive_delivery(selected_product, delivery_quantity):
    
    if delivery_quantity <=  0:
        return "Quantity must be greater than Zero."

    else:
        total = selected_product["stock"] + delivery_quantity
        selected_product["stock"]= total 
        return "delivery received"


def add_product(inventory, product_id, name, price, stock):


    product_id = product_id.strip()
    name = name.strip()
    
    if product_id=="":
       return "Product Id cannot be empty"

    
    match_id = re.fullmatch(r"P[0-9]{3}", product_id)

    if match_id is None:
        return "product ID must be P followed by three digits, for example P001."
    
    if name== "":
        return "Product name cannot be empty"
    
    if product_id in inventory:
        return "Product Id already exists"


    elif price <= 0:
        return "price must be greater than zero"

    elif stock < 0 :
        return "Stock cannot be negative"

    
    new_product = {"product_id": product_id, "name": name, "price": price, "stock": stock}
    inventory[product_id] =new_product
    return "Product added"
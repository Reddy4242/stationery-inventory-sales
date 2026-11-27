from pymongo import MongoClient  


import os

def connect_database():
    uri = os.environ["MONGODB_URI"]
    client_variable = MongoClient(uri, serverSelectionTimeoutMS=5000)
    ping_result = client_variable.admin.command("ping")
    

    database_name = os.environ.get("MONGODB_DATABASE", "stationery_shop")
    database = client_variable[database_name]
    return database

def save_products(database, inventory):
   products_collection =  database["products"]
   
   for product in inventory.values():
       product_filter = {"product_id": product["product_id"]}
       result = products_collection.replace_one(product_filter, product, upsert=True)



def load_products(database):
    products_collection = database["products"]
    product_documents = products_collection.find({}, {"_id":0})       
    
    loaded_inventory = {}
    
    for product in product_documents:
        product_id = product["product_id"]
        loaded_inventory[product_id] = product

    return loaded_inventory 



def save_sales(database, sales):
    sales_collection = database["sales"]
    for sale in sales:
        sale_filter = {"sale_id": sale["sale_id"]}
        result = sales_collection.replace_one(sale_filter, sale, upsert = True) 


def load_sales(database):
    sales_collection = database["sales"]
    sale_documents = sales_collection.find({}, {"_id":0})
    loaded_sale_list = list(sale_documents)
    return loaded_sale_list
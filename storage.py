
import json

def save_data(inventory, sales):
    shop_data = {"inventory": inventory, "sales": sales}        

    with open("shop_data.json", "w", encoding = "utf-8")as file:
        json.dump(shop_data, file, indent=4)


def load_data():
    with open("shop_data.json", "r", encoding = "utf-8") as file:
        loaded_data = json.load(file)
        return loaded_data 
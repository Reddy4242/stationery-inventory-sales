from inventory import receive_delivery, add_product, import_products_csv
from sales import sell_product
from storage import save_data
from shop import Shop
from reports import get_sold_product_ids, get_low_stock_products, sort_product_by_stock, export_inventory_csv, get_sales_summary, get_sales_dataframe, group_sales, daily_sales_total, export_sales_to_csv
from database import connect_database, save_products, load_products, save_sales, load_sales
from pymongo.errors import PyMongoError


def main():
    """Run the optional terminal interface; save on normal exit."""
    try:
        database = connect_database()
        inventory = load_products(database)
        sales = load_sales(database)

    except PyMongoError:

        print("Unable to connect to or read from MongoDB.")
        raise SystemExit


    shop_object = Shop(inventory, sales)


    while True:
        print("1. View products")
        print("2. Sell a product")
        print("3. Receive a delivery")
        print("4. Quit")
        print("5. Add product")
        print("6. View sold product IDs")
        print("7. View low-stock products")
        print("8. View products sorted by stock")
        print("9. Export inventory to CSV")
        print("10. Import products from CSV")
        print("11. View sales summary")
        print("12. View sales table")
        print("13. View sales by product")
        print("14. View daily revenue")
        print("15. Export sales to CSV")

        choice = input("Choose an option: ").strip()

        if choice == "4":
            break

        elif choice == "1":

            for item in shop_object.inventory.values():
                product_id = item["product_id"]

                product_name = item["name"]
                product_price = item["price"]
                product_stock = item["stock"]

                print("Product ID:", product_id)
                print("Name:", product_name)
                print("Price:", product_price)
                print("Stock:", product_stock)

            continue

        elif choice == "2":

            product_id = input("Enter the product ID: ").strip().upper()

            if product_id.lower() == "q":
                break

            elif product_id not in shop_object.inventory:
                print("product not found")
                continue

            else:
                selected_product = shop_object.inventory[product_id]

            quantity_text = input("Enter sale quantity, or q to quit: ")

            if quantity_text.lower() == "q":
                break

            try:
                sale_quantity = int(quantity_text)

                sale_message = sell_product(selected_product, sale_quantity, shop_object.sales)
                print(sale_message)


            except ValueError:
                print("Please enter a whole number")


            current_stock = selected_product["stock"]
            print("Current stock:", current_stock)


        elif choice == "3":
            product_id = input("Enter your product ID: ").strip().upper()

            if product_id not in shop_object.inventory:
                print("Product not found")
                continue
            else:
                selected_product = shop_object.inventory[product_id]
                delivery_quantity = input("Enter the delivery quantity: ")

                try:
                    delivery_quantity = int(delivery_quantity)

                    delivery_message = receive_delivery(selected_product, delivery_quantity)
                    print(delivery_message)

                except ValueError:
                    print("Please enter a whole number")


                current_stock = selected_product["stock"]
                print("Current stock: ", current_stock)

        elif choice == "5":
            product_id = input("Enter new product ID: ").strip().upper()
            name = input("Enter product name: ")

            price_text = input("Enter product price in whole currency units: ")
            stock_text = input("Enter starting stock: ")

            try:
                price = int(price_text)
                stock = int(stock_text)

                add_message = add_product(shop_object.inventory, product_id, name, price, stock)
                print(add_message)

            except ValueError:
                print("Price and stock must be whole numbers.")


        elif choice == "6":
            sales_report = get_sold_product_ids(shop_object.sales)
            print(sales_report)


        elif choice == "7":
            call_inventory = get_low_stock_products(shop_object.inventory, 5)
            print(call_inventory)


        elif choice == "8":
            sorting_products = sort_product_by_stock(shop_object.inventory)

            for product in sorting_products:
                product_name = product["name"]
                product_stock = product["stock"]
                print(product_name)
                print(product_stock)


        elif choice == "9":
            export_message = export_inventory_csv(shop_object.inventory)
            print(export_message)


        elif choice == "10":
            filename = input("Enter the filename: ")

            try:
                import_products_csv(shop_object.inventory, filename)

            except FileNotFoundError:
                print("csv file not found")


        elif choice == "11":
            sales_summary = get_sales_summary(shop_object.sales)
            print(sales_summary)

        elif choice == "12":
            data_frame = get_sales_dataframe(shop_object.sales)
            print(data_frame)

        elif choice == "13":
            product_sales_summary = group_sales(shop_object.sales)
            print(product_sales_summary)

        elif choice == "14":
            daily_sale_revenue = daily_sales_total(shop_object.sales)
            print(daily_sale_revenue)

        elif choice == "15":
            export_message = export_sales_to_csv(shop_object.sales)
            print(export_message)

        else:
            print("Invalid option. Please choose 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15")

    save_data(shop_object.inventory, shop_object.sales)

    try:
        save_products(database, shop_object.inventory)
        save_sales(database, shop_object.sales)

    except PyMongoError:
        print("MongoDB save failed. Your data was saved locally in shop_data.json")
        raise SystemExit

    for item in shop_object.inventory.values():
        closing_name = item["name"]
        closing_stock = item["stock"]
        print("closing name: ", closing_name)
        print("closing stock: ",closing_stock)

    print(shop_object.sales)

if __name__ == "__main__":
    main()

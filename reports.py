

import csv
import numpy as np
import pandas as pd



def export_sales_to_csv(sales):
    sales_dataframe = get_sales_dataframe(sales)

    if sales_dataframe.empty:
        return "No sales recorded yet"

    sales_dataframe.to_csv("sales_report.csv", index=False)
    return "Sales exported to sales_report.csv"

def daily_sales_total(sales):
    sales_dataframe = get_sales_dataframe(sales)

    if sales_dataframe.empty:
        return "No sales recorded yet"

    sales_dataframe["sold_at"] = pd.to_datetime(sales_dataframe["sold_at"])

    sales_dataframe["sale_date"] = sales_dataframe["sold_at"].dt.date
    group_date_column = sales_dataframe.groupby("sale_date")
    selected_column = group_date_column["total"]
    daily_revenue = selected_column.sum()
    return daily_revenue
    
def group_sales(sales):
    returned_dataframe = get_sales_dataframe(sales)
    if returned_dataframe.empty:
        return "No sales recorded yet"

    grouped_sales = returned_dataframe.groupby("product_id")
    selected_columns = grouped_sales[["quantity", "total"]]
    sum_of_selected_ele =  selected_columns.sum()
    return sum_of_selected_ele

def get_sales_dataframe(sales):
    df = pd.DataFrame(sales)
    return df

    
def get_sales_summary(sales):
    if not sales:
        return "No sales recorded yet"
    sale_totals = [sale["total"] for sale in sales]
    sale_total_array = np.array(sale_totals)
    total_revenue = np.sum(sale_total_array)
    average_sale_value = np.mean(sale_total_array)
    total_revenue = int(total_revenue)
    average_sale_value = float(average_sale_value)
    sale_summary = {"total_revenue": total_revenue, "average_sale_value": average_sale_value}
    return sale_summary



headers = ("product_id", "name", "price", "stock")

def export_inventory_csv(inventory):
    with open("inventory_export.csv", "w", encoding = "utf-8", newline="") as file:
        csv_writer = csv.DictWriter(file, fieldnames = headers)
        csv_writer.writeheader()
        for product in inventory.values():
            csv_writer.writerow(product)
    return "Inventory exported to inventory_export.csv"

def get_sold_product_ids(sales):
    sold_product_ids = set()

    for sale in sales:
        product_id = sale["product_id"]
        sold_product_ids.add(product_id)
    return sold_product_ids    


def get_low_stock_products(inventory, threshold):

    less_stock_list = [product for product in inventory.values() if product["stock"] <= threshold]   
    return less_stock_list


def get_product_stock(product):
    product_stock = product["stock"]
    return product_stock



def sort_product_by_stock(inventory):
    sorted_items = sorted(inventory.values(), key = get_product_stock)
    return sorted_items



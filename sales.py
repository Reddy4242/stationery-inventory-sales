
from datetime import datetime
from uuid import uuid4 



def sell_product(product, sale_quantity, sales):
    if sale_quantity <= 0:
        return "Quantity must be greater than zero"

    elif sale_quantity <= product["stock"]:
        stock_left = product["stock"] - sale_quantity 
        product["stock"] = stock_left
        sale_total = product["price"] * sale_quantity
        current_datetime=datetime.now()
        datetime_str = current_datetime.isoformat()
        permanent_id = str(uuid4())
        record = {"product_id": product["product_id"], "quantity": sale_quantity, "unit_price": product["price"], "total": sale_total, "sold_at": datetime_str, "sale_id": permanent_id}
        sales.append(record)
        return "sale successful"

    else:
        return "Insufficient stock"
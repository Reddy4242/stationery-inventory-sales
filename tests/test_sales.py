
import unittest 
from sales import sell_product 


class TestSellProduct(unittest.TestCase):
    def test_successful_sale(self):
        product = {"product_id": "P001", "name": "Notebook", "price": 50, "stock": 10}
        sales=[]
        sale_message = sell_product(product,3,sales)
        self.assertEqual(product["stock"], 7)
        self.assertEqual(len(sales), 1)
        self.assertEqual(sale_message, "sale successful")
        self.assertEqual(sales[0] ["total"], 150)

    def test_insufficient_stock(self):
        product = {"product_id": "P010", "name": "Chairs", "price":25, "stock": 10}
        sales=[]  
        sale_message = sell_product(product,11,sales)
        self.assertEqual(sale_message, "Insufficient stock")
        self.assertEqual(product["stock"], 10)
        self.assertEqual(len(sales),0) 

    def test_zero_quantity(self):
        product = {"product_id": "P011", "name": "Chart", "price":50, "stock": 10}
        sales=[]
        sale_message = sell_product(product,0,sales)
        self.assertEqual(sale_message, "Quantity must be greater than zero")
        self.assertEqual(product["stock"], 10)
        self.assertEqual(len(sales),0) 

    def test_negative_quantity(self):
        product = {"product_id": "P011", "name": "Chart", "price":50, "stock": 10}
        sales=[]
        sale_message = sell_product(product,-1,sales)
        self.assertEqual(sale_message, "Quantity must be greater than zero")
        self.assertEqual(product["stock"], 10)
        self.assertEqual(len(sales),0)        






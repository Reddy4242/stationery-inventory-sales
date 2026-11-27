import unittest 
from inventory import add_product, receive_delivery

class TestInventory(unittest.TestCase):
    
    def test_add_product(self):
        inventory = {}
        add_message = add_product(inventory, "P001", "Notebook", 50, 0)
        self.assertEqual(add_message, "Product added")
        self.assertIn("P001", inventory)
        self.assertEqual(inventory["P001"]["stock"], 0)


    def test_duplicate_product_id(self):
        original_product = {"product_id": "P001", "name":"Notebook", "price":50, "stock": 10}
        inventory = {"P001": original_product}
        add_message = add_product(inventory, "P001", "Pen", 10, 20)
        self.assertEqual(add_message, "Product Id already exists")
        self.assertEqual(len(inventory), 1)
        self.assertEqual(inventory["P001"], original_product) 

    def test_receive_delivery(self):
        product = {"stock": 10}

        delivery_message = receive_delivery(product, 5)
        self.assertEqual(delivery_message, "delivery received")
        self.assertEqual(product["stock"],15)   


    def test_zero_delivery_quantity(self):
        product = {"stock": 10}
        delivery_message = receive_delivery(product,0)
        self.assertEqual(delivery_message, "Quantity must be greater than Zero.")
        self.assertEqual(product["stock"], 10) 

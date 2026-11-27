"""Route checks use an isolated Flask client and mocked database operations."""

import copy
import os
import unittest
from unittest.mock import patch

from pymongo.errors import PyMongoError
from requests.exceptions import RequestException
from werkzeug.security import generate_password_hash


class TestWebRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.password_hash = generate_password_hash("route-test-password")

    def setUp(self):
        environment = {
            "SECRET_KEY": "route-test-key",
            "OWNER_USERNAME": "routeowner",
            "OWNER_PASSWORD_HASH": self.password_hash,
        }
        with patch.dict(os.environ, environment), patch("database.connect_database"):
            import app as app_module
        self.module = app_module
        config_patch = patch.dict(app_module.app.config, {
            **environment, "TESTING": True,
        })
        config_patch.start()
        self.addCleanup(config_patch.stop)
        self.client = app_module.app.test_client()
        with self.client.session_transaction() as login_session:
            login_session["owner_logged_in"] = True
        self.inventory = {
            "P001": {"product_id": "P001", "name": "Notebook", "price": 50, "stock": 10},
            "P002": {"product_id": "P002", "name": "Pen", "price": 10, "stock": 20},
        }
        self.sales = [{
            "product_id": "P001", "quantity": 1, "unit_price": 50,
            "total": 50, "sold_at": "2026-11-27T10:00:00", "sale_id": "sample-sale",
        }]
        for name, value in [("load_products", self.inventory), ("load_sales", self.sales)]:
            mock_patch = patch.object(app_module, name, return_value=copy.deepcopy(value))
            mock_patch.start()
            self.addCleanup(mock_patch.stop)
        self.save_products = self._mock("save_products")
        self.save_sales = self._mock("save_sales")

    def _mock(self, name):
        mock_patch = patch.object(self.module, name)
        result = mock_patch.start()
        self.addCleanup(mock_patch.stop)
        return result

    def test_main_pages_render(self):
        for route in ["/", "/products", "/sales", "/products/add", "/sales/add", "/deliveries/add"]:
            with self.subTest(route=route):
                self.assertEqual(self.client.get(route).status_code, 200)

    def test_home_formats_average(self):
        self.assertIn(b"Average sale value: 50.00", self.client.get("/").data)

    def test_empty_products_and_sales_explain_state(self):
        with patch.object(self.module, "load_products", return_value={}), patch.object(
            self.module, "load_sales", return_value=[]
        ):
            self.assertIn(b"No products added yet.", self.client.get("/products").data)
            self.assertIn(b"No sales recorded yet.", self.client.get("/sales").data)

    def test_add_product_normalizes_id_and_saves_only_new_product(self):
        response = self.client.post("/products/add", data={
            "product_id": " p003 ", "name": "Ruler", "price": "5", "stock": "0",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/products")
        self.assertEqual(list(self.save_products.call_args.args[1]), ["P003"])

    def test_invalid_product_fields_do_not_save(self):
        for change in [
            {"product_id": "P12"}, {"name": "   "}, {"price": "0"},
            {"stock": "-1"}, {"price": "abc"}, {"product_id": "P001"},
        ]:
            with self.subTest(change=change):
                data = {"product_id": "P003", "name": "Ruler", "price": "5", "stock": "0"}
                data.update(change)
                self.assertEqual(self.client.post("/products/add", data=data).status_code, 400)
        self.save_products.assert_not_called()

    def test_missing_fields_are_handled(self):
        for route in ["/products/add", "/sales/add", "/deliveries/add"]:
            with self.subTest(route=route):
                response = self.client.post(route, data={})
                self.assertEqual(response.status_code, 400)
                self.assertIn(b"whole number", response.data)
        self.save_products.assert_not_called()

    def test_sale_saves_updated_product_and_one_new_record(self):
        response = self.client.post("/sales/add", data={"product_id": " p001 ", "quantity": "3"})
        self.assertEqual(response.status_code, 302)
        saved_inventory = self.save_products.call_args.args[1]
        self.assertEqual(list(saved_inventory), ["P001"])
        self.assertEqual(saved_inventory["P001"]["stock"], 7)
        saved_sales = self.save_sales.call_args.args[1]
        self.assertEqual(len(saved_sales), 1)
        self.assertEqual(saved_sales[0]["total"], 150)
        self.assertIsInstance(saved_sales[0]["sale_id"], str)

    def test_rejected_sales_do_not_save(self):
        for product_id, quantity in [("P999", "1"), ("P001", "11"), ("P001", "0"), ("P001", "-1"), ("P001", "abc")]:
            with self.subTest(product_id=product_id, quantity=quantity):
                self.assertEqual(self.client.post("/sales/add", data={
                    "product_id": product_id, "quantity": quantity,
                }).status_code, 400)
        self.save_products.assert_not_called()
        self.save_sales.assert_not_called()

    def test_delivery_updates_only_selected_product(self):
        response = self.client.post("/deliveries/add", data={"product_id": " p002 ", "quantity": "5"})
        self.assertEqual(response.status_code, 302)
        saved = self.save_products.call_args.args[1]
        self.assertEqual(list(saved), ["P002"])
        self.assertEqual(saved["P002"]["stock"], 25)

    def test_rejected_deliveries_do_not_save(self):
        for product_id, quantity in [("P999", "1"), ("P001", "0"), ("P001", "-1"), ("P001", "abc")]:
            with self.subTest(product_id=product_id, quantity=quantity):
                self.assertEqual(self.client.post("/deliveries/add", data={
                    "product_id": product_id, "quantity": quantity,
                }).status_code, 400)
        self.save_products.assert_not_called()

    def test_api_product_and_unknown_product(self):
        self.assertEqual(self.client.get("/api/products/p001").get_json()["name"], "Notebook")
        response = self.client.get("/api/products/P999")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(), {"error": "Product not found"})

    def test_database_failure_is_json_for_api(self):
        with patch.object(self.module, "load_products", side_effect=PyMongoError("test outage")):
            response = self.client.get("/api/products")
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.get_json(), {"error": "Database unavailable. Please try again later."})

    def test_database_failure_is_handled_for_page(self):
        with patch.object(self.module, "load_products", side_effect=PyMongoError("test outage")):
            response = self.client.get("/products")
            self.assertEqual(response.status_code, 503)
            self.assertIn(b"Database unavailable", response.data)

    def test_catalogue_failure_is_handled(self):
        with patch.object(self.module, "get_catalogue_products", side_effect=RequestException()):
            self.assertEqual(self.client.get("/catalogue").status_code, 503)

    def test_missing_login_fields_are_rejected(self):
        self.assertEqual(self.client.post("/login", data={}).status_code, 401)

    def test_unknown_route_is_404_after_login(self):
        self.assertEqual(self.client.get("/not-a-route").status_code, 404)

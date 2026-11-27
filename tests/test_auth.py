import os
import unittest
from unittest.mock import patch
from werkzeug.security import generate_password_hash


class TestAuthentication(unittest.TestCase):
    def setUp(self):
        test_environment = {"SECRET_KEY": "test-secret-key", "OWNER_USERNAME": "testowner", "OWNER_PASSWORD_HASH": generate_password_hash("TestPassword123!")}
        environment_patch = patch.dict(os.environ, test_environment)
        environment_patch.start()
        self.addCleanup(environment_patch.stop)
        database_patch = patch("database.connect_database")
        database_patch.start()
        self.addCleanup(database_patch.stop)

        from app import app
        config_patch = patch.dict(app.config, {**test_environment, "TESTING": True})
        config_patch.start()
        self.addCleanup(config_patch.stop)
        self.client = app.test_client()

    def test_invalid_login(self):
        response = self.client.post("/login", data = {"username": "testowner", "password": "WrongPassword"})
        self.assertEqual(response.status_code,401)

    def test_valid_login(self):
        response = self.client.post(
            "/login",
            data={"username": "testowner", "password": "TestPassword123!"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/")

        with self.client.session_transaction() as login_session:
            self.assertTrue(login_session.get("owner_logged_in"))


    def test_logged_out_access(self):
        page_response = self.client.get("/products")
        self.assertEqual(page_response.status_code, 302)
        self.assertEqual(page_response.headers["Location"], "/login")
        api_response = self.client.get("/api/products")
        self.assertEqual(api_response.status_code, 401)
        self.assertEqual(api_response.get_json(), {"error": "Login required"})


    def test_logout(self):
        login_response = self.client.post("/login",
                    data={"username": "testowner", "password": "TestPassword123!"}
                    )
        self.assertEqual(login_response.status_code, 302)
        response = self.client.post("/logout")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/login")

        api_response = self.client.get("/api/products")
        self.assertEqual(api_response.status_code, 401)

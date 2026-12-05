import unittest
from app import app


class AppTestCase(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_index_status_code(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_hello_endpoint(self):
        response = self.client.get("/hello?name=TEST")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Hola, TEST!", response.data)


if __name__ == "__main__":
    unittest.main()

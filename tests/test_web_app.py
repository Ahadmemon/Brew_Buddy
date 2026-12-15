import unittest
from datetime import date
from unittest.mock import patch

from app import active_offers, app


class WebAppTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_homepage_and_api_are_served(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"Daily Brew", page.data)
        self.assertIn(b"bootstrap", page.data.lower())
        products = self.client.get("/api/products").get_json()
        self.assertEqual(len(products), 2)
        self.assertTrue(all("faqs" in product for product in products))
        self.assertEqual(self.client.get("/health").get_json(), {"status": "ok"})

    def test_offer_is_only_active_inside_configured_dates(self):
        self.assertEqual(len(active_offers(date(2026, 12, 14))), 1)
        self.assertEqual(active_offers(date(2025, 12, 31)), [])
        self.assertEqual(active_offers(date(2028, 1, 1)), [])

    def test_chat_endpoint_connects_to_assistant(self):
        with patch("app.answer", return_value={"answer": "Hello from Brew Buddy"}) as responder, patch("app.append_chat_record") as logger:
            response = self.client.post("/api/chat", json={"message": "hello"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["answer"], "Hello from Brew Buddy")
        responder.assert_called_once_with("hello")
        logger.assert_called_once()

    def test_chat_endpoint_handles_invalid_input_and_provider_errors(self):
        self.assertEqual(self.client.post("/api/chat", json={"message": " "}).status_code, 400)
        self.assertEqual(self.client.post("/api/chat", json={"message": "x" * 1001}).status_code, 400)
        with patch("app.answer", side_effect=RuntimeError("Gemini is temporarily unavailable")), patch("app.append_chat_record") as logger:
            response = self.client.post("/api/chat", json={"message": "coffee"})
        self.assertEqual(response.status_code, 503)
        self.assertIn("Gemini is temporarily unavailable", response.get_json()["error"])
        logger.assert_called_once()

    def test_support_dashboard_and_search_endpoint(self):
        self.assertEqual(self.client.get("/support").status_code, 200)
        response = self.client.get("/api/support/orders?query=DB10231")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([order["order_id"] for order in response.get_json()["orders"]], ["DB10233", "DB10231"])
        self.assertEqual(self.client.get("/api/support/orders").status_code, 400)

    def test_support_ticket_api_validates_then_records(self):
        with patch("app.create_ticket", return_value={"ticket_id": "T-test", "order_id": "DB10231", "message": "Where is it?"}) as create, patch("app.append_chat_record") as logger:
            response = self.client.post("/api/support/tickets", json={"order_id": "DB10231", "message": "Where is it?"})
        self.assertEqual(response.status_code, 201)
        create.assert_called_once_with("DB10231", "Where is it?")
        logger.assert_called_once()
        self.assertEqual(self.client.post("/api/support/tickets", json={"order_id": "", "message": "Help"}).status_code, 404)
        self.assertEqual(self.client.post("/api/support/tickets", json={"order_id": 1, "message": "Help"}).status_code, 400)

    def test_support_ticket_reopen_route(self):
        with patch("app.reopen_ticket", return_value=True) as reopen:
            response = self.client.post("/api/support/tickets/T501/reopen")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "open")
        reopen.assert_called_once_with("T501")


if __name__ == "__main__":
    unittest.main()

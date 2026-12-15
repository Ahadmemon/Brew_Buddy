import csv
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import support


class SupportTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.orders_file = self.root / "orders.csv"
        self.tickets_file = self.root / "tickets.csv"
        self.orders_file.write_text(
            "order_id,customer_phone,customer_name,created_at,status,courier,awb,pincode,items,total\n"
            "DB10001,9876500011,Asha R,2026-11-20T10:12:00,shipped,Delhivery,DL883201,560034,Cold Brew 6-pack x1,540\n"
            "DB10002,9876500011,Asha R,2026-11-25T09:05:00,packed,,,560034,Instant Coffee x3,747\n"
            "DB10003,9876500033,Meera S,2026-11-18T18:22:00,returned,Delhivery,DL883355,110017,Cold Brew 6-pack x1,540\n",
            encoding="utf-8",
        )
        self.tickets_file.write_text(
            "ticket_id,customer_phone,order_id,created_at,channel,message,status\n"
            "T501,9876500011,DB10001,2026-11-26T11:00:00,whatsapp,where is my order??,open\n"
            "T502,9876500011,DB10002,2026-11-26T12:00:00,email,still waiting,open\n",
            encoding="utf-8",
        )
        self.patcher = patch.multiple(
            support, ORDERS_FILE=self.orders_file, TICKETS_FILE=self.tickets_file,
        )
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.tempdir.cleanup()

    def test_search_returns_all_customer_orders_newest_first(self):
        orders = support.search_orders("DB10001")
        self.assertEqual([order["order_id"] for order in orders], ["DB10002", "DB10001"])
        self.assertEqual([order["order_id"] for order in support.search_orders("DL883201")], ["DB10002", "DB10001"])
        self.assertEqual(len(support.search_orders("9876500011")), 2)
        self.assertEqual(support.search_orders("not-an-order"), [])

    def test_search_matches_partial_phone_name_order_and_tracking_number(self):
        self.assertEqual(len(support.search_orders("500011")), 2)
        self.assertEqual(len(support.search_orders("asha")), 2)
        self.assertEqual(len(support.search_orders("db10001")), 2)
        self.assertEqual(len(support.search_orders("88320")), 2)

    def test_search_name_is_case_and_spacing_insensitive(self):
        self.assertEqual([order["order_id"] for order in support.search_orders(" ASHA ")], ["DB10002", "DB10001"])

    def test_chat_handoff_creates_ticket_and_invalid_order_does_not(self):
        with self.assertRaises(support.SupportError):
            support.create_ticket("DB99999", "package is missing")
        ticket = support.create_ticket("db10001", "  package   is missing ")
        self.assertEqual(ticket["order_id"], "DB10001")
        self.assertEqual(ticket["message"], "package is missing")
        self.assertEqual(ticket["status"], "open")
        with self.tickets_file.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(rows[-1]["customer_phone"], "9876500011")
        self.assertEqual(rows[-1]["order_id"], "DB10001")

    def test_dashboard_data_includes_suggested_reply_and_duplicate_ticket_flag(self):
        tickets = support.list_open_tickets()
        self.assertEqual(len(tickets), 2)
        self.assertTrue(all(ticket["multiple_open_tickets"] for ticket in tickets))
        self.assertIn("packed", tickets[0]["suggested_reply"])
        self.assertEqual(tickets[0]["latest_order"]["order_id"], "DB10002")

    def test_resolve_ticket_removes_it_from_open_queue(self):
        self.assertTrue(support.resolve_ticket("T501"))
        self.assertFalse(support.resolve_ticket("T501"))
        self.assertEqual([ticket["ticket_id"] for ticket in support.list_open_tickets()], ["T502"])
        self.assertEqual([ticket["ticket_id"] for ticket in support.list_resolved_tickets()], ["T501"])

    def test_resolved_ticket_can_be_reopened(self):
        self.assertTrue(support.resolve_ticket("T501"))
        self.assertTrue(support.reopen_ticket("T501"))
        self.assertFalse(support.reopen_ticket("T501"))
        self.assertIn("T501", [ticket["ticket_id"] for ticket in support.list_open_tickets()])
        self.assertNotIn("T501", [ticket["ticket_id"] for ticket in support.list_resolved_tickets()])

    def test_only_old_undelivered_shipments_are_flagged(self):
        flagged = support.get_order_flags(datetime(2026, 12, 15, 12, 0))
        self.assertIn("DB10001", [order["order_id"] for order in flagged])
        self.assertNotIn("DB10002", [order["order_id"] for order in flagged])


if __name__ == "__main__":
    unittest.main()

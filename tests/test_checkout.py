"""Exercise the terminal app and inspect its committed state in the demo database."""

import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path

from src.app import get_connection


APP = Path(__file__).resolve().parents[1] / "src" / "app.py"


def run_cli(*answers):
    completed = subprocess.run(
        [sys.executable, str(APP)],
        input="\n".join(map(str, (*answers, 5))) + "\n",
        capture_output=True,
        text=True,
        check=True,
        timeout=20,
    )
    return completed.stdout


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        db = get_connection()
        self.addCleanup(db.close)
        db.autocommit = True
        self.cursor = db.cursor()
        self.addCleanup(self.cursor.close)
        self.cursor.execute(
            "INSERT INTO customer (first_name, last_name) VALUES ('Checkout', 'Fixture')"
        )
        self.customer = self.cursor.lastrowid
        self.addCleanup(self.cursor.execute, "DELETE FROM customer WHERE customer_id = %s", (self.customer,))
        self.items = []
        self.addCleanup(self.remove_items)
        # Delete this customer's orders first. Their lines cascade in the schema.
        self.addCleanup(self.cursor.execute, "DELETE FROM customer_order WHERE customer_id = %s", (self.customer,))

    def create_item(self, name, price, available=True):
        self.cursor.execute(
            "INSERT INTO menu_item (item_name, category, price, available) VALUES (%s, 'Test', %s, %s)",
            (name, price, available),
        )
        item = self.cursor.lastrowid
        self.items.append(item)
        return item

    def remove_items(self):
        for item in self.items:
            self.cursor.execute("DELETE FROM menu_item WHERE item_id = %s", (item,))

    def assert_no_receipt(self):
        self.cursor.execute("SELECT COUNT(*) FROM customer_order WHERE customer_id = %s", (self.customer,))
        self.assertEqual(self.cursor.fetchone(), (0,))

    def test_repeat_item_and_read_receipt_after_price_change(self):
        pie = self.create_item("Fixture pie", "4.25")
        coffee = self.create_item("Fixture coffee", "2.49")
        output = run_cli(3, self.customer, pie, 1, pie, 1, coffee, 1, "")
        self.assertIn("was placed. Total: $10.99", output)
        self.cursor.execute(
            """SELECT oi.item_id, oi.quantity, oi.price_at_order, co.total_amount
               FROM customer_order co JOIN order_item oi ON co.order_id = oi.order_id
               WHERE co.customer_id = %s ORDER BY oi.item_id""",
            (self.customer,),
        )
        self.assertEqual(self.cursor.fetchall(), [
            (pie, 2, Decimal("4.25"), Decimal("10.99")),
            (coffee, 1, Decimal("2.49"), Decimal("10.99")),
        ])
        self.cursor.execute("UPDATE menu_item SET price = 8.00 WHERE item_id = %s", (pie,))
        history = run_cli(4, self.customer)
        self.assertIn("Fixture pie | Qty: 2 | Item price: $4.25 | Order total: $10.99", history)

    def test_unavailable_basket_creates_no_order(self):
        sold_out = self.create_item("Sold out", "1.00", available=False)
        output = run_cli(3, self.customer, sold_out, 1, "")
        self.assertIn("That item is not available.", output)
        self.assertIn("No items were selected.", output)
        self.assert_no_receipt()

    def test_database_failure_on_second_line_rolls_back_checkout(self):
        first = self.create_item("Fixture pie", "4.25")
        free = self.create_item("Free water", "0.00")
        # A free item keeps the header total valid while its quantity exceeds MySQL INT.
        output = run_cli(3, self.customer, first, 1, free, 2**31, "")
        self.assertIn("Database error:", output)
        self.assertNotIn("was placed.", output)
        self.assert_no_receipt()
        self.cursor.execute("SELECT COUNT(*) FROM order_item WHERE item_id IN (%s, %s)", (first, free))
        self.assertEqual(self.cursor.fetchone(), (0,))


if __name__ == "__main__":
    unittest.main()

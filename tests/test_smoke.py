import unittest
from routeflow.app import Application


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.app = Application()

    # --- Исходные тесты ---
    def test_standard(self):
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)

    def test_express(self):
        self.assertEqual(self.app.quotes.quote("north", 2, "express"), 400)

    def test_receipt(self):
        order = self.app.bookings.confirm("south", 3, "standard")
        self.assertEqual(self.app.receipts.receipt(order["number"])["amount"], 240)

    def test_dispatch(self):
        order = self.app.bookings.confirm("north", 1, "express")
        self.assertEqual(self.app.dispatch.lane(self.app.store.get(order["number"])), "priority")

    # --- Новые тесты (воспроизведение инцидентов и граничные случаи) ---
    def test_rf01_same_weight_different_service_in_one_session(self):
        standard = self.app.quotes.quote("north", 2, "standard")
        express = self.app.quotes.quote("north", 2, "express")
        self.assertEqual(standard, 200)
        self.assertEqual(express, 400)

    def test_rf02_tariff_update_invalidates_quote_cache(self):
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 200)
        self.app.tariffs.update("north", 150)
        self.assertEqual(self.app.quotes.quote("north", 2, "standard"), 300)

    def test_rf03_confirmed_order_amount_immutable_after_tariff_change(self):
        order = self.app.bookings.confirm("north", 2, "standard")
        self.assertEqual(order["amount"], 200)
        self.app.tariffs.update("north", 150)
        receipt = self.app.receipts.receipt(order["number"])
        self.assertEqual(receipt["amount"], 200)

    def test_dispatch_regular_lane_for_standard_service(self):
        order = self.app.bookings.confirm("south", 2, "standard")
        self.assertEqual(self.app.dispatch.lane(self.app.store.get(order["number"])), "regular")

    def test_invalid_weight_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.app.bookings.confirm("north", 0, "standard")
        with self.assertRaises(ValueError):
            self.app.bookings.confirm("north", -5, "express")

    def test_invalid_service_raises_value_error(self):
        with self.assertRaises(ValueError):
            self.app.bookings.confirm("north", 2, "overnight")


if __name__ == "__main__":
    unittest.main()

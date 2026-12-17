import os
import tempfile
import unittest

from rental_cli.storage import Store, ValidationError


class StoreValidationTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "records.json")
        self.store = Store(self.path)

    def test_add_message_persists(self):
        entry = self.store.add_entry("message", {
            "landlord": "Ms. Landlord",
            "text": "Ceiling is leaking in the bathroom.",
            "direction": "in",
            "date": "2026-10-05",
        })
        self.assertEqual(entry["id"], 1)
        self.assertEqual(entry["type"], "message")
        self.assertEqual(entry["landlord"], "Ms. Landlord")
        loaded = Store(self.path)
        self.assertEqual(len(loaded.entries), 1)
        self.assertEqual(loaded.entries[0]["text"], "Ceiling is leaking in the bathroom.")

    def test_add_repair_defaults(self):
        entry = self.store.add_entry("repair", {"description": "Fix latch on back door"})
        self.assertEqual(entry["status"], "open")
        self.assertEqual(entry["date_requested"], __import__("datetime").date.today().isoformat())

    def test_add_payment(self):
        entry = self.store.add_entry("payment", {"amount": "1200.00", "date": "2026-10-01", "note": "October rent"})
        self.assertEqual(entry["amount"], 1200.0)

    def test_add_deposit(self):
        entry = self.store.add_entry("deposit", {"amount": "800.00", "note": "Security deposit paid"})
        self.assertEqual(entry["amount"], 800.0)

    def test_invalid_date_rejected(self):
        with self.assertRaises(ValidationError):
            self.store.add_entry("payment", {"amount": "10.00", "date": "not-a-date"})

    def test_non_positive_amount_rejected(self):
        with self.assertRaises(ValidationError):
            self.store.add_entry("payment", {"amount": "0"})
        with self.assertRaises(ValidationError):
            self.store.add_entry("payment", {"amount": "-5"})

    def test_invalid_amount_rejected(self):
        with self.assertRaises(ValidationError):
            self.store.add_entry("payment", {"amount": "abc"})

    def test_empty_landlord_rejected(self):
        with self.assertRaises(ValidationError):
            self.store.add_entry("message", {"landlord": "   ", "text": "hello"})

    def test_empty_text_rejected(self):
        with self.assertRaises(ValidationError):
            self.store.add_entry("message", {"landlord": "L", "text": ""})

    def test_empty_description_rejected(self):
        with self.assertRaises(ValidationError):
            self.store.add_entry("repair", {"description": ""})

    def test_invalid_direction_rejected(self):
        with self.assertRaises(ValidationError):
            self.store.add_entry("message", {"landlord": "L", "text": "t", "direction": "sideways"})

    def test_invalid_status_rejected(self):
        with self.assertRaises(ValidationError):
            self.store.add_entry("repair", {"description": "d", "status": "broken"})

    def test_repair_resolved_before_requested_rejected(self):
        with self.assertRaises(ValidationError):
            self.store.add_entry("repair", {
                "description": "Fix latch",
                "date_requested": "2026-10-10",
                "date_resolved": "2026-10-01",
            })

    def test_repair_resolved_after_requested_ok(self):
        entry = self.store.add_entry("repair", {
            "description": "Fix latch",
            "date_requested": "2026-10-01",
            "date_resolved": "2026-10-10",
        })
        self.assertEqual(entry["date_resolved"], "2026-10-10")

    def test_unknown_type_rejected(self):
        with self.assertRaises(ValidationError):
            self.store.add_entry("complaint", {"text": "t"})

    def test_next_id_continues_after_reload(self):
        self.store.add_entry("message", {"landlord": "L", "text": "t"})
        store2 = Store(self.path)
        entry = store2.add_entry("message", {"landlord": "L", "text": "t2"})
        self.assertEqual(entry["id"], 2)

    def test_corrupt_json_loads_empty(self):
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write("{not valid json")
        store2 = Store(self.path)
        self.assertEqual(store2.entries, [])

    def test_list_by_type(self):
        self.store.add_entry("message", {"landlord": "L", "text": "t"})
        self.store.add_entry("payment", {"amount": "10.00"})
        messages = self.store.list_entries("message")
        self.assertEqual(len(messages), 1)

    def test_export_csv_creates_file(self):
        self.store.add_entry("message", {"landlord": "L", "text": "t"})
        out = os.path.join(self.dir, "out.csv")
        self.store.export_csv(out)
        with open(out, "r", encoding="utf-8") as handle:
            content = handle.read()
        self.assertIn("id,type", content)
        self.assertIn("L", content)
        self.assertIn("t", content)


if __name__ == "__main__":
    unittest.main()

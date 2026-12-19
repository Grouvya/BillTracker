import hashlib
import json
import tempfile
import unittest

from Billtracker_qt import DataManager


class DataCompatibilityTests(unittest.TestCase):
    def test_security_metadata_survives_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = DataManager(directory)
            manager.security["language"] = "English"
            manager.save_security()
            salt = manager.encryption_salt
            reloaded = DataManager(directory)
            self.assertEqual(reloaded.encryption_salt, salt)
            self.assertEqual(reloaded.security["language"], "English")

    def test_legacy_encrypted_payload_uses_original_json_for_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = DataManager(directory)
            original = json.dumps({"budget": 123.0, "unpaid_bills": []}).encode("utf-8")
            with open(manager.data_file, "wb") as stream:
                stream.write(manager._get_fernet().encrypt(original))
            with open(manager.data_file + ".sha256", "w", encoding="utf-8") as stream:
                stream.write(hashlib.sha256(original).hexdigest())
            loaded = DataManager(directory).load_data()
            self.assertEqual(loaded["budget"], 123.0)
            self.assertNotIn("__tampered__", loaded)

    def test_pin_protected_data_round_trip_and_wrong_pin(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = DataManager(directory)
            manager.save_data({"budget": 42.0, "unpaid_bills": []}, pin="1234")
            reloaded = DataManager(directory)
            self.assertEqual(reloaded.load_data("1234")["budget"], 42.0)
            self.assertEqual(reloaded.load_data("9999"), {})


if __name__ == "__main__":
    unittest.main()

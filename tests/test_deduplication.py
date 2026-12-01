import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from mapreduce.mapper import normalize_phone, build_blocking_keys
from mapreduce.reducer import compute_exact_signature, similarity_score, SIMILARITY_THRESHOLD


class TestMapReduceDeduplication(unittest.TestCase):
    def test_phone_normalization(self):
        self.assertEqual(normalize_phone("+91-9876543210"), "9876543210")
        self.assertEqual(normalize_phone("098765 43210"), "9876543210")

    def test_multi_key_blocking_catches_name_typo(self):
        # First-name typo changes B2, but B1 (city + phone suffix) still matches
        keys_orig = build_blocking_keys("Aarav Sharma", "Dehradun", "9876543210")
        keys_typo = build_blocking_keys("Araav Sharma", "Dehradun", "+91-9876543210")
        self.assertTrue(set(keys_orig).intersection(set(keys_typo)))

    def test_multi_key_blocking_catches_phone_change(self):
        # Different phone changes B1, but B2 (city + name prefix + last initial) still matches
        keys_orig = build_blocking_keys("Priya Verma", "Mumbai", "9111111111")
        keys_diff_phone = build_blocking_keys("Priya Verma", "Mumbai", "9222222222")
        self.assertTrue(set(keys_orig).intersection(set(keys_diff_phone)))

    def test_exact_signature_case_insensitive(self):
        r1 = {"full_name": "Rohan Joshi", "email": "rohan@gmail.com", "phone": "9812345678", "city": "Delhi"}
        r2 = {"full_name": "ROHAN JOSHI", "email": "ROHAN@GMAIL.COM", "phone": "9812345678", "city": "delhi"}
        self.assertEqual(compute_exact_signature(r1), compute_exact_signature(r2))

    def test_fuzzy_similarity_above_threshold(self):
        r1 = {"full_name": "Vikram Rawat", "email": "vikram@gmail.com", "phone": "9876501234", "city": "Dehradun"}
        r2 = {"full_name": "VIKRAM RWAAT", "email": "vikram_gmail.com", "phone": "9876501234", "city": "Dehradun"}
        self.assertGreaterEqual(similarity_score(r1, r2), SIMILARITY_THRESHOLD)

    def test_distinct_records_below_threshold(self):
        r1 = {"full_name": "Aarav Sharma", "email": "aarav@gmail.com", "phone": "9876543210", "city": "Dehradun"}
        r2 = {"full_name": "Ananya Patel", "email": "ananya@yahoo.com", "phone": "9123456789", "city": "Mumbai"}
        self.assertLess(similarity_score(r1, r2), SIMILARITY_THRESHOLD)


if __name__ == "__main__":
    unittest.main()
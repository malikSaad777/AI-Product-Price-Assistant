
import unittest
from main import get_product_price


class ProductLookupTests(unittest.TestCase):
    def test_finds_exact_product(self):
        result = get_product_price("Samsung Galaxy S24")
        self.assertTrue(result["found"])
        self.assertEqual(result["price"], 219999)
        self.assertEqual(result["currency"], "PKR")

    def test_finds_case_insensitively(self):
        result = get_product_price("samsung galaxy s24")
        self.assertTrue(result["found"])

    def test_returns_not_found_for_unknown_product(self):
        result = get_product_price("Unknown Gadget 9000")
        self.assertFalse(result["found"])


if __name__ == "__main__":
    unittest.main()

import unittest
from decimal import Decimal

from pricing import quote


class TestQuote(unittest.TestCase):
    def assertDecimal(self, value):
        self.assertIsInstance(value, Decimal)

    def test_zero(self):
        self.assertEqual(quote(0, 0, 0), Decimal("0"))
        self.assertDecimal(quote(0, 0, 0))

    def test_normal_input_only(self):
        self.assertEqual(quote(1, 0, 0), Decimal("0.00003"))
        self.assertEqual(quote(10, 0, 0), Decimal("0.00030"))

    def test_output_only(self):
        self.assertEqual(quote(0, 1, 0), Decimal("0.00012"))
        self.assertEqual(quote(0, 10, 0), Decimal("0.00120"))

    def test_cached_only(self):
        self.assertEqual(quote(1, 0, 1), Decimal("0.0000006"))
        self.assertEqual(quote(5, 0, 5), Decimal("0.0000030"))

    def test_mixed(self):
        # (1000-200)*0.00003 + 200*0.0000006 + 500*0.00012
        self.assertEqual(quote(1000, 500, 200), Decimal("0.08412"))

    def test_partial_cached(self):
        self.assertEqual(quote(2, 0, 1), Decimal("0.0000306"))

    def test_default_cached(self):
        self.assertEqual(quote(3, 4), quote(3, 4, 0))
        self.assertEqual(quote(3, 4), Decimal("0.00009") + Decimal("0.00048"))

    def test_all_cached(self):
        self.assertEqual(quote(7, 2, 7), Decimal("0.0000042") + Decimal("0.00024"))

    def test_large_values_exact(self):
        res = quote(1_000_000, 500_000, 250_000)
        expected = (
            750_000 * Decimal("0.00003")
            + 250_000 * Decimal("0.0000006")
            + 500_000 * Decimal("0.00012")
        )
        self.assertEqual(res, expected)

    def test_keyword_arguments(self):
        self.assertEqual(
            quote(input_tokens=4, output_tokens=5, cached_tokens=2),
            quote(4, 5, 2),
        )

    def test_cached_equal_input_allowed(self):
        self.assertEqual(quote(5, 0, 5), Decimal("0.0000030"))

    def test_cached_zero_with_input(self):
        self.assertEqual(quote(5, 0, 0), Decimal("0.00015"))

    # Invalid: bool not allowed
    def test_bool_input_raises(self):
        with self.assertRaises(ValueError):
            quote(True, 0, 0)
        with self.assertRaises(ValueError):
            quote(1, True, 0)
        with self.assertRaises(ValueError):
            quote(1, 0, True)

    def test_bool_all_positions(self):
        with self.assertRaises(ValueError):
            quote(False, 0, 0)
        with self.assertRaises(ValueError):
            quote(0, False, 0)
        with self.assertRaises(ValueError):
            quote(0, 0, False)

    # Invalid: floats not allowed
    def test_float_raises(self):
        with self.assertRaises(ValueError):
            quote(1.0, 0, 0)
        with self.assertRaises(ValueError):
            quote(0, 1.0, 0)
        with self.assertRaises(ValueError):
            quote(0, 0, 1.0)

    # Invalid: other types
    def test_other_types_raise(self):
        for bad in ("1", None, [], {}, Decimal("1")):
            with self.assertRaises(ValueError):
                quote(bad, 0, 0)
            with self.assertRaises(ValueError):
                quote(0, bad, 0)
            with self.assertRaises(ValueError):
                quote(0, 0, bad)

    # Invalid: negatives
    def test_negative_input_raises(self):
        with self.assertRaises(ValueError):
            quote(-1, 0, 0)

    def test_negative_output_raises(self):
        with self.assertRaises(ValueError):
            quote(0, -1, 0)

    def test_negative_cached_raises(self):
        with self.assertRaises(ValueError):
            quote(0, 0, -1)

    # Invalid: cached > input
    def test_cached_exceeds_input_raises(self):
        with self.assertRaises(ValueError):
            quote(2, 0, 3)
        with self.assertRaises(ValueError):
            quote(0, 0, 1)

    def test_cached_exceeds_input_with_output(self):
        with self.assertRaises(ValueError):
            quote(5, 10, 6)


if __name__ == "__main__":
    unittest.main()

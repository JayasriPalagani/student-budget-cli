"""Unit tests for the student budget CLI."""
import unittest
from decimal import Decimal

from budget import Expense, build_report, parse_entry, parse_limit


class ParseEntryTests(unittest.TestCase):
    def test_valid_entry_and_category_normalization(self):
        self.assertEqual(parse_entry("  Food  120 ").amount, Decimal("120.00"))
        self.assertEqual(parse_entry("  Food  120 ").category, "food")

    def test_category_can_contain_spaces(self):
        self.assertEqual(parse_entry("bus travel 80").category, "bus travel")

    def test_rejects_malformed_and_nonnumeric(self):
        for value in ("", "food", "120", "food abc", "food 1.2.3"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_entry(value)

    def test_rejects_nonfinite(self):
        for value in ("food NaN", "food Infinity", "food -Infinity"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_entry(value)

    def test_rejects_zero_negative_and_subcent_rounding_to_zero(self):
        for value in ("food 0", "food -2", "food 0.004"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_entry(value)

    def test_rounds_half_up_to_cents(self):
        self.assertEqual(parse_entry("snack 1.235").amount, Decimal("1.24"))
        self.assertEqual(parse_entry("snack 1.234").amount, Decimal("1.23"))


class ReportTests(unittest.TestCase):
    def test_empty_session(self):
        report = build_report([], Decimal("180.00"))
        self.assertEqual(report.total, Decimal("0.00"))
        self.assertEqual(report.count, 0)
        self.assertEqual(report.category_totals, {})
        self.assertEqual(report.over_budget, Decimal("0.00"))

    def test_exact_limit_has_no_over_budget(self):
        expenses = [parse_entry("food 120"), parse_entry("travel 60")]
        report = build_report(expenses, Decimal("180.00"))
        self.assertEqual(report.total, Decimal("180.00"))
        self.assertEqual(report.over_budget, Decimal("0.00"))

    def test_exceeded_limit_sample(self):
        expenses = [parse_entry("food 120"), parse_entry("travel 80")]
        report = build_report(expenses, Decimal("180.00"))
        self.assertEqual(report.total, Decimal("200.00"))
        self.assertEqual(report.over_budget, Decimal("20.00"))
        self.assertEqual(report.category_totals["food"], Decimal("120.00"))
        self.assertEqual(report.category_totals["travel"], Decimal("80.00"))

    def test_fractional_entries_are_rounded_before_totalling(self):
        expenses = [parse_entry("food 1.005"), parse_entry("travel 2.345")]
        report = build_report(expenses, Decimal("10.00"))
        self.assertEqual(report.total, Decimal("3.36"))
        self.assertEqual(report.count, 2)

    def test_average_is_only_defined_for_nonempty_session(self):
        report = build_report([parse_entry("food 10"), parse_entry("travel 20")],
                              Decimal("100"))
        average = (report.total / report.count).quantize(Decimal("0.01"))
        self.assertEqual(average, Decimal("15.00"))

    def test_limit_validation(self):
        self.assertEqual(parse_limit("180"), Decimal("180.00"))
        for value in ("0", "-1", "NaN", "Infinity", "abc"):
            with self.subTest(value=value), self.assertRaises(Exception):
                parse_limit(value)


if __name__ == "__main__":
    unittest.main(verbosity=2)

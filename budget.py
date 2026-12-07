"""Student budget tracker CLI using Decimal for predictable currency arithmetic."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Iterable

CENT = Decimal("0.01")


@dataclass(frozen=True)
class Expense:
    category: str
    amount: Decimal


@dataclass(frozen=True)
class Report:
    category_totals: dict[str, Decimal]
    total: Decimal
    count: int
    limit: Decimal
    over_budget: Decimal


def parse_entry(raw: str) -> Expense:
    """Parse one entry in '<category> <amount>' format.

    Raises ValueError for malformed, non-finite, non-positive, or sub-cent
    amounts. The final token is treated as the amount; preceding text is the
    category, so categories may contain spaces.
    """
    parts = raw.strip().rsplit(maxsplit=1)
    if len(parts) != 2:
        raise ValueError("Enter a category and amount, for example: food 120")
    category, amount_text = parts
    category = category.strip().lower()
    if not category:
        raise ValueError("Category cannot be empty")
    try:
        amount = Decimal(amount_text)
    except InvalidOperation as exc:
        raise ValueError("Amount must be a number") from exc
    if not amount.is_finite():
        raise ValueError("Amount must be finite")
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")
    amount = amount.quantize(CENT, rounding=ROUND_HALF_UP)
    if amount <= 0:
        raise ValueError("Amount must round to at least 0.01")
    return Expense(category, amount)


def classify_expense(expense: Expense, totals: dict[str, Decimal]) -> None:
    """Add a validated expense to its category total."""
    totals[expense.category] = totals.get(expense.category, Decimal("0.00")) + expense.amount


def build_report(expenses: Iterable[Expense], limit: Decimal) -> Report:
    """Create a report from validated expenses without performing I/O."""
    category_totals: dict[str, Decimal] = {}
    total = Decimal("0.00")
    count = 0
    for expense in expenses:
        classify_expense(expense, category_totals)
        total += expense.amount
        count += 1
    category_totals = {
        category: amount.quantize(CENT, rounding=ROUND_HALF_UP)
        for category, amount in sorted(category_totals.items())
    }
    total = total.quantize(CENT, rounding=ROUND_HALF_UP)
    over_budget = max(Decimal("0.00"), total - limit).quantize(CENT)
    return Report(category_totals, total, count, limit, over_budget)


def parse_limit(value: str) -> Decimal:
    """Parse a positive finite spending limit."""
    try:
        limit = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("limit must be a number") from exc
    if not limit.is_finite() or limit <= 0:
        raise argparse.ArgumentTypeError("limit must be finite and greater than zero")
    return limit.quantize(CENT, rounding=ROUND_HALF_UP)


def print_report(report: Report) -> None:
    print("\n--- Spending report ---")
    print("Category totals:")
    if report.category_totals:
        for category, amount in report.category_totals.items():
            print(f"  {category}: {amount:.2f}")
    else:
        print("  (no expenses recorded)")
    print(f"Total: {report.total:.2f}")
    print(f"Valid entries: {report.count}")
    if report.count:
        average = (report.total / report.count).quantize(CENT, rounding=ROUND_HALF_UP)
        print(f"Average expense: {average:.2f}")
    if report.over_budget > 0:
        print(f"WARNING: Over budget by {report.over_budget:.2f}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Track student expenses by category.")
    parser.add_argument(
        "--limit", default="5000", type=parse_limit,
        help="spending limit (default: 5000)"
    )
    args = parser.parse_args()

    expenses: list[Expense] = []
    print(f"Student Budget Tracker (limit: {args.limit:.2f})")
    print("Enter each expense as '<category> <amount>' (example: food 120).")
    print("Type 'done' to finish.")
    while True:
        try:
            raw = input("Expense: ").strip()
        except EOFError:
            print("\nInput ended; preparing report.")
            break
        if raw.lower() == "done":
            break
        try:
            expense = parse_entry(raw)
        except ValueError as exc:
            print(f"Invalid entry: {exc}. Please try again.")
            continue
        expenses.append(expense)
        print(f"Recorded {expense.category}: {expense.amount:.2f}")

    print_report(build_report(expenses, args.limit))


if __name__ == "__main__":
    main()

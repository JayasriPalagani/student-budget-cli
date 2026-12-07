# Student Budget CLI

A small Python command-line program that records expenses by category until the user types `done`. It totals valid entries, counts them, compares spending with a configurable limit, and reports the average only when at least one valid entry exists.

## 1. Input/output contract

- Start the program with an optional positive, finite spending limit: `python budget.py --limit 180`.
- Enter each expense as `<category> <amount>`, for example `food 120` or `bus travel 80`.
- Category text may contain spaces. Categories are normalized to lowercase.
- Type `done` (in any letter case) to finish and print the report.
- The default limit is `5000.00` if `--limit` is omitted.
- Valid entries are positive finite decimal numbers. Malformed, nonnumeric, nonfinite, zero, negative, and amounts that round to less than one paisa are rejected.
- Invalid input prints an error and returns to the prompt. Previously recorded expenses remain unchanged.
- A budget warning is printed only if the total is strictly greater than the limit. An exact-limit total does not produce a warning.

## 2. Setup

Python 3.10 or later is recommended. No third-party packages are required.

```bash
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Run the program:

```bash
python budget.py --limit 180
```

Run the tests:

```bash
python -m unittest -v
```

## 3. Example sessions

### Example 1 — over budget

```text
$ python budget.py --limit 180
Student Budget Tracker (limit: 180.00)
Enter each expense as '<category> <amount>' (example: food 120).
Type 'done' to finish.
Expense: food 120
Recorded food: 120.00
Expense: travel 80
Recorded travel: 80.00
Expense: done

--- Spending report ---
Category totals:
  food: 120.00
  travel: 80.00
Total: 200.00
Valid entries: 2
Average expense: 100.00
WARNING: Over budget by 20.00
```

### Example 2 — empty session

```text
$ python budget.py --limit 180
Expense: done

--- Spending report ---
Category totals:
  (no expenses recorded)
Total: 0.00
Valid entries: 0
```

No average is shown for an empty session, and no budget warning is shown.

### Example 3 — invalid entry, then exact limit

```text
$ python budget.py --limit 180
Expense: food many
Invalid entry: Amount must be a number. Please try again.
Expense: food -10
Invalid entry: Amount must be greater than zero. Please try again.
Expense: food 120
Recorded food: 120.00
Expense: travel 60
Recorded travel: 60.00
Expense: done

--- Spending report ---
Category totals:
  food: 120.00
  travel: 60.00
Total: 180.00
Valid entries: 2
Average expense: 90.00
```

## 4. Rounding policy

The program uses Python's `Decimal` rather than binary floating-point arithmetic. Each accepted expense is rounded to two decimal places **when it is parsed**, using `ROUND_HALF_UP` (the usual school-level financial rounding rule). Rounded entries are then added to category and overall totals. For example, `1.235` becomes `1.24`, while `1.234` becomes `1.23`. Values such as `0.004` are rejected because they round to `0.00`, which is not a positive amount at the currency precision used here. The spending limit is also rounded to two decimal places using the same rule.

## 5. Function responsibilities

- `parse_entry`: validates and parses raw user text into an `Expense`.
- `classify_expense`: adds one validated expense to its category total.
- `build_report`: calculates category totals, overall total, count, and over-budget amount without user interaction.
- `print_report`: formats the report and conditionally displays the average and warning.
- `main`: handles command-line arguments and the input loop. Invalid entries are caught without clearing valid entries.

## 6. Test evidence

Run `python -m unittest -v` from this folder. The test suite covers:
- Empty session and zero-entry average policy
- Exact-limit and exceeded-limit totals
- The requested `food 120`, `travel 80`, `limit 180` example
- Malformed text, nonnumeric values, NaN, infinities, zero and negative values
- Fractional rounding boundaries and sub-cent values
- Category normalization, multiword categories, and limit validation

**Actual result in the package build:** all 12 unit tests passed.

## 7. Known limitations

- This is an in-memory, single-session tracker; it does not save expenses after the program exits.
- Input uses one line per expense and treats the final whitespace-separated token as the amount.
- Currency is displayed with two decimal places but no currency symbol is assumed.
- The program does not support editing or deleting an already recorded expense.

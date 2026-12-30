"""Turns a CSV of earlier expenses into one SQL file. Run it on your PC; see docs/import.md."""

import argparse
import datetime
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from reading import UnreadableFile, read_rows
from rules import Expense, check_rows
from sql_writer import build_sql

# India has one time zone and no summer time. Windows has no list of zones for Python to read.
INDIA = datetime.timezone(datetime.timedelta(hours=5, minutes=30))


def main(arguments: list[str] | None = None) -> int:
    """Reads the CSV, reports on it and writes the SQL file if every row is good.

    Args:
        arguments: The command line's arguments, or None for those of this process.

    Returns:
        0 if the file was written, 1 if it was not.

    Raises:
        SystemExit: If the arguments are wrong.
    """
    options = _options(arguments)
    now = datetime.datetime.now(INDIA)
    today = now.date()
    last_date = options.last_date or today
    if last_date > today:
        print("The last date to replace is in the future. No SQL file was written.")
        return 1
    if options.output.resolve() == options.csv.resolve():
        print("The output must not be the CSV itself. No SQL file was written.")
        return 1

    try:
        rows = read_rows(options.csv)
    except (UnreadableFile, OSError) as problem:
        print(f"{problem}\nNo SQL file was written.")
        return 1
    checked, refused = check_rows(rows, today, last_date)

    if refused:
        for row in refused:
            print(f"Line {row.line}: {'; '.join(row.reasons)}")
        print(f"{len(refused)} rows are refused. No SQL file was written.")
        return 1
    if not checked:
        print("The CSV has no rows. No SQL file was written.")
        return 1

    expenses = [expense for _, expense in checked]
    sql = build_sql(expenses, options.email, last_date, now)
    # As bytes, so that Windows does not change the line breaks inside a description.
    options.output.write_bytes(sql.encode("utf-8"))

    differing = [str(line) for line, e in checked if e.bill_amount != e.paid_amount]
    if differing:
        print(f"Notice: the bill and the amount paid differ on lines {', '.join(differing)}.")
    _print_totals(expenses)
    first_date = min(expense.date for expense in expenses)
    print(f"Wrote {options.output}. It replaces the expenses from {first_date} to {last_date}.")
    return 0


def _options(arguments: list[str] | None) -> argparse.Namespace:
    """Reads the command line.

    Args:
        arguments: The arguments, or None for those of this process.

    Returns:
        The options csv, email, output and last_date.

    Raises:
        SystemExit: If an argument is missing or wrong.
    """
    parser = argparse.ArgumentParser(description="Turns a CSV of expenses into one SQL file.")
    parser.add_argument("--csv", required=True, type=Path, help="the CSV file")
    parser.add_argument("--email", required=True, help="the email address you log in with")
    parser.add_argument("--output", required=True, type=Path, help="the SQL file to write")
    parser.add_argument(
        "--last-date",
        type=datetime.date.fromisoformat,
        help="the last day whose expenses are replaced, as yyyy-mm-dd (default: today in India)",
    )
    return parser.parse_args(arguments)


def _print_totals(expenses: list[Expense]) -> None:
    """Prints the number of rows and the totals of each month, to compare with the sheet.

    Args:
        expenses: The expenses.

    Raises: Nothing.
    """
    months: dict[str, list[Decimal]] = defaultdict(lambda: [Decimal(0)] * 3)
    for e in expenses:
        month = f"{e.date:%Y-%m}"
        amounts = (e.my_expense, e.paid_amount, e.bill_amount)
        months[month] = [total + amount for total, amount in zip(months[month], amounts)]
    print(f"{len(expenses)} rows. Private: do not paste these totals anywhere.")
    print(f"{'Month':<8}{'My expense':>16}{'Paid':>16}{'Bill':>16}")
    for month in sorted(months):
        print(f"{month:<8}" + "".join(f"{total:>16,.2f}" for total in months[month]))


if __name__ == "__main__":
    sys.exit(main())

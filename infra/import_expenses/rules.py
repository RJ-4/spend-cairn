"""Checks each row and works out what is stored. The limits are those of the backend and database."""

import datetime
import re
from decimal import Decimal
from typing import NamedTuple

from reading import HEADER, SourceRow

EARLIEST_DATE = datetime.date(1900, 1, 1)
LONGEST_DESCRIPTION = 200
LARGEST_AMOUNT = Decimal("100000000")

# The category codes of the newest migration that sets them, V4__other_household_category.sql.
CATEGORIES = frozenset({
    "GROCERIES", "DINING", "BILLS_RECHARGES", "FUEL_TRANSPORT", "SHOPPING", "ENTERTAINMENT",
    "HEALTH", "INSURANCE", "EDUCATION", "TRAVEL", "OTHER_HOUSEHOLD", "TAX_PAYMENTS", "OTHER",
})

_DATE_FORM = re.compile(r"([0-9]{2})-([0-9]{2})-([0-9]{4})")
# Digits with commas anywhere between them, so that Indian and other grouping both work.
_AMOUNT_FORM = re.compile(r"[0-9]+(,[0-9]+)*(\.[0-9]+)?")


class Expense(NamedTuple):
    """The values of one expense that differ from row to row.

    Attributes:
        date: The day of the expense.
        description: What it was, without spaces around it.
        category: The category's code.
        bill_amount: The bill, in rupees.
        paid_amount: What the user paid: their own expense and what is expected back.
        expected_back_amount: What others pay back, or 0.
    """

    date: datetime.date
    description: str
    category: str
    bill_amount: Decimal
    paid_amount: Decimal
    expected_back_amount: Decimal

    @property
    def my_expense(self) -> Decimal:
        """Gives what the database will calculate as the user's own expense.

        It holds because money that is expected back is stored as received.

        Returns:
            The amount paid less the amount expected back.

        Raises: Nothing.
        """
        return self.paid_amount - self.expected_back_amount


class Refused(NamedTuple):
    """A row that cannot be imported.

    Attributes:
        line: The line of the file on which the row starts.
        reasons: Why, without any content of the row.
    """

    line: int
    reasons: list[str]


def check_rows(
    rows: list[SourceRow], today: datetime.date, last_date: datetime.date
) -> tuple[list[tuple[int, Expense]], list[Refused]]:
    """Checks every row.

    Args:
        rows: The rows of the CSV.
        today: Today in India.
        last_date: The last day whose expenses are replaced.

    Returns:
        The expenses of the good rows, each with its line, and the refused rows.

    Raises: Nothing.
    """
    expenses, refused = [], []
    for row in rows:
        reasons: list[str] = []
        expense = _expense(row.cells, today, last_date, reasons)
        if expense is None:
            refused.append(Refused(row.line, reasons))
        else:
            expenses.append((row.line, expense))
    return expenses, refused


def _expense(
    cells: list[str], today: datetime.date, last_date: datetime.date, reasons: list[str]
) -> Expense | None:
    """Checks one row.

    Args:
        cells: The cells of the row.
        today: Today in India.
        last_date: The last day whose expenses are replaced.
        reasons: Takes why the row is refused.

    Returns:
        The expense, or None if the row is refused.

    Raises: Nothing.
    """
    if len(cells) != len(HEADER):
        reasons.append(f"has {len(cells)} cells, not {len(HEADER)}")
        return None
    date_text, description, category, my_text, bill_text, back_text = (c.strip() for c in cells)

    date = _date(date_text, today, last_date, reasons)
    _check_description(description, reasons)
    _check_category(category, reasons)

    if not my_text:
        reasons.append("My expense is empty")
    my_expense = _amount("My expense", my_text, reasons) if my_text else None
    back = _amount("Expected back", back_text, reasons) if back_text else Decimal(0)
    paid = None if my_expense is None or back is None else my_expense + back
    bill = _amount("Total bill amount", bill_text, reasons) if bill_text else paid
    if bill is not None and bill == 0:
        reasons.append("the bill is 0")
    if any(a is not None and a > LARGEST_AMOUNT for a in (bill, paid)):
        reasons.append("an amount is above 10,00,00,000")

    if reasons:
        return None
    return Expense(date, description, category, bill, paid, back)


def _date(
    text: str, today: datetime.date, last_date: datetime.date, reasons: list[str]
) -> datetime.date | None:
    """Reads a date written as dd-mm-yyyy.

    Args:
        text: The cell.
        today: Today in India.
        last_date: The last day whose expenses are replaced.
        reasons: Takes why the date is refused.

    Returns:
        The date, or None if it is refused.

    Raises: Nothing.
    """
    form = _DATE_FORM.fullmatch(text)
    try:
        day, month, year = (int(part) for part in form.groups()) if form else (0, 0, 0)
        date = datetime.date(year, month, day)
    except ValueError:
        reasons.append("the date is not a date as dd-mm-yyyy")
        return None
    if date > today:
        reasons.append("the date is in the future")
    elif date < EARLIEST_DATE:
        reasons.append("the date is before 1900")
    elif date > last_date:
        reasons.append("the date is after the last date to replace")
    else:
        return date
    return None


def _check_description(text: str, reasons: list[str]) -> None:
    """Checks that a description can be stored.

    Args:
        text: The description, without spaces around it.
        reasons: Takes why it is refused.

    Raises: Nothing.
    """
    if not text:
        reasons.append("the description is blank")
    elif len(text) > LONGEST_DESCRIPTION:
        reasons.append(f"the description has more than {LONGEST_DESCRIPTION} characters")
    elif "\0" in text:
        reasons.append("the description has a character that cannot be stored")


def _check_category(code: str, reasons: list[str]) -> None:
    """Checks that a category's code is one the database takes.

    Args:
        code: The cell.
        reasons: Takes why it is refused.

    Raises: Nothing.
    """
    if code == "RENT_HOME":
        reasons.append("the category RENT_HOME is gone: use OTHER_HOUSEHOLD")
    elif code not in CATEGORIES:
        reasons.append("the category is unknown")


def _amount(column: str, text: str, reasons: list[str]) -> Decimal | None:
    """Reads an amount of rupees.

    Args:
        column: The column's name, for the reason.
        text: The cell, which is not empty.
        reasons: Takes why the amount is refused.

    Returns:
        The exact amount, or None if it is refused.

    Raises: Nothing.
    """
    if text.startswith("-"):
        reasons.append(f"{column} is negative")
        return None
    form = _AMOUNT_FORM.fullmatch(text)
    if not form:
        reasons.append(f"{column} is not an amount")
        return None
    if form.group(2) and len(form.group(2)) > 3:
        reasons.append(f"{column} has more than 2 decimals")
        return None
    return Decimal(text.replace(",", ""))

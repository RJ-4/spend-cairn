"""Writes the SQL file: one transaction that replaces a user's expenses in a range of dates.

The file is plain SQL without psql commands, so that pgAdmin and psql both run it. Values are
only ever written as quoted literals, and the blocks of code are the same in every file.
"""

import datetime
import uuid
from decimal import Decimal

from rules import Expense

# Finds the one user with the email and names them for row-level security.
_FIND_USER = """\
DO $$
DECLARE
  found_users uuid[];
BEGIN
  SELECT array_agg(DISTINCT user_id) INTO found_users FROM user_identity
    WHERE lower(email) = lower(current_setting('import.email'));
  IF coalesce(cardinality(found_users), 0) <> 1 THEN
    RAISE EXCEPTION 'Expected 1 user with this email, found %. Nothing was changed.',
      coalesce(cardinality(found_users), 0);
  END IF;
  PERFORM set_config('app.user_id', found_users[1]::text, true);
END
$$;
"""

# Compares what is now in the range with what the CSV holds.
_CHECK_RESULT = """\
DO $$
DECLARE
  matches boolean;
BEGIN
  SELECT count(*) = current_setting('import.count')::bigint
     AND coalesce(sum(my_expense_amount), 0) = current_setting('import.my_expense')::numeric
     AND coalesce(sum(paid_amount), 0) = current_setting('import.paid')::numeric
     AND coalesce(sum(bill_amount), 0) = current_setting('import.bill')::numeric
    INTO matches
    FROM expense
    WHERE user_id = current_setting('app.user_id')::uuid
      AND expense_date BETWEEN current_setting('import.first_date')::date
                           AND current_setting('import.last_date')::date;
  IF NOT matches THEN
    RAISE EXCEPTION 'The stored expenses do not match the CSV. Nothing was changed.';
  END IF;
END
$$;
"""


def _literal(text: str) -> str:
    """Writes a text as an SQL string. PostgreSQL reads a backslash in it as itself.

    Args:
        text: Any text without the character 0.

    Returns:
        The text between quotes, with each quote in it doubled.

    Raises: Nothing.
    """
    return "'" + text.replace("'", "''") + "'"


def _setting(name: str, value: object) -> str:
    """Keeps a value for the rest of the transaction, where the blocks of code can read it.

    Args:
        name: The setting's name, a fixed word of this module.
        value: The value, written as text.

    Returns:
        The statement.

    Raises: Nothing.
    """
    return f"SELECT set_config('import.{name}', {_literal(str(value))}, true);\n"


def _row(expense: Expense, created_at: datetime.datetime) -> str:
    """Writes the values of one expense for the INSERT.

    Args:
        expense: The expense.
        created_at: When it counts as added, with its time zone.

    Returns:
        The values between brackets.

    Raises: Nothing.
    """
    status = "'RECEIVED'" if expense.expected_back_amount > 0 else "NULL"
    stamp = _literal(created_at.isoformat())
    return (
        f"({_literal(str(uuid.uuid4()))}, current_setting('app.user_id')::uuid, "
        f"{_literal(expense.date.isoformat())}, {_literal(expense.description)}, 'CREDIT_CARD', "
        f"{expense.bill_amount:f}, {expense.paid_amount:f}, {expense.expected_back_amount:f}, "
        f"{status}, {_literal(expense.category)}, 'USER', 0, {stamp}, {stamp})"
    )


def build_sql(
    expenses: list[Expense],
    email: str,
    last_date: datetime.date,
    now: datetime.datetime,
) -> str:
    """Builds the whole file.

    Args:
        expenses: The expenses in the order of the CSV, at least one.
        email: The email address with which the user logs in.
        last_date: The last day whose expenses are replaced.
        now: The time now, with its time zone. No expense counts as added later.

    Returns:
        The SQL.

    Raises:
        ValueError: If there is no expense, because there is then no first date.
    """
    first_date = min(expense.date for expense in expenses)
    # A microsecond apart, so that the list keeps the order of the CSV within a day.
    rows = ",\n".join(
        _row(expense, now - datetime.timedelta(microseconds=len(expenses) - index))
        for index, expense in enumerate(expenses)
    )
    totals = {
        "count": len(expenses),
        "my_expense": sum((e.my_expense for e in expenses), Decimal(0)),
        "paid": sum((e.paid_amount for e in expenses), Decimal(0)),
        "bill": sum((e.bill_amount for e in expenses), Decimal(0)),
    }
    return "".join([
        "-- Replaces one user's expenses from "
        f"{first_date} to {last_date}. Run the whole file.\n",
        "-- It holds personal data: keep it out of Git and delete it after the import.\n",
        "SET client_encoding = 'UTF8';\n",
        "BEGIN;\n",
        "-- The backend's account, so that row-level security protects other users.\n",
        "SET LOCAL ROLE sc_app;\n",
        _setting("email", email),
        _setting("first_date", first_date),
        _setting("last_date", last_date),
        *(_setting(name, value) for name, value in totals.items()),
        _FIND_USER,
        "DELETE FROM expense\n",
        "  WHERE user_id = current_setting('app.user_id')::uuid\n",
        f"    AND expense_date BETWEEN {_literal(first_date.isoformat())} "
        f"AND {_literal(last_date.isoformat())};\n",
        "INSERT INTO expense (id, user_id, expense_date, description, payment_mode, bill_amount,\n",
        "    paid_amount, expected_back_amount, repayment_status, category, category_source,\n",
        "    version, created_at, updated_at) VALUES\n",
        rows,
        ";\n",
        _CHECK_RESULT,
        "COMMIT;\n",
    ])

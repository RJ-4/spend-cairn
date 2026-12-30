"""Reads the CSV file of earlier expenses into rows of text. It checks only its shape."""

import csv
from pathlib import Path
from typing import NamedTuple

HEADER = ["Date", "Expense", "Category", "My expense", "Total bill amount", "Expected back"]


class SourceRow(NamedTuple):
    """One row of the CSV, as text.

    Attributes:
        line: The line of the file on which the row starts.
        cells: The cells, as many as the file has in this row.
    """

    line: int
    cells: list[str]


class UnreadableFile(Exception):
    """The file cannot be read as the CSV that is expected. The text holds no content of it."""


def read_rows(path: Path) -> list[SourceRow]:
    """Reads every row after the header. Rows with only empty cells are left out.

    Args:
        path: The CSV file, in UTF-8 with or without a BOM.

    Returns:
        The rows, in the order of the file.

    Raises:
        UnreadableFile: If the file is not UTF-8 or not proper CSV, or has another header.
        OSError: If the file cannot be opened.
    """
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        try:
            if next(reader, None) != HEADER:
                raise UnreadableFile("The first line must be: " + ",".join(HEADER))
            start = reader.line_num + 1
            for cells in reader:
                if any(cell.strip() for cell in cells):
                    rows.append(SourceRow(start, cells))
                start = reader.line_num + 1
        except UnicodeDecodeError:
            # Its own message quotes the bytes of the file.
            raise UnreadableFile("The file is not UTF-8. Save it as CSV UTF-8.") from None
        except csv.Error:
            raise UnreadableFile(f"Line {reader.line_num} is not proper CSV.") from None
    return rows

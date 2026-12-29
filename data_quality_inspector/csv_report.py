import csv
from collections.abc import Iterable, Iterator
from pathlib import Path

from .missing import missing_report


def report_csv_column(path: Path, column: str) -> dict[str, int]:
    """Report total and missing counts for one exact CSV column name."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None:
            raise ValueError(f"empty CSV file: {path}")
        if column not in header:
            raise ValueError(f"column not found in header: {column!r}")
        index = header.index(column)
        return missing_report(_column_values(reader, index))


def _column_values(rows: Iterable[list[str]], index: int) -> Iterator[str | None]:
    """Yield the cell at index from each row, or None when the row is short."""
    for row in rows:
        if len(row) > index:
            yield row[index]
        else:
            yield None
import csv
from collections.abc import Iterable, Iterator
from pathlib import Path

from .missing import is_missing, missing_report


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


def report_csv_columns(path: Path) -> dict[str, object]:
    """Report row count and per-column missing counts, streaming the file once."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None:
            raise ValueError(f"empty CSV file: {path}")
        if not header:
            raise ValueError(f"empty header in CSV file: {path}")
        _check_header(header, path)
        missing: dict[str, int] = dict.fromkeys(header, 0)
        rows = 0
        for row in reader:
            rows += 1
            for index, name in enumerate(header):
                value = row[index] if index < len(row) else None
                if is_missing(value):
                    missing[name] += 1
    return {"rows": rows, "missing": missing}


def count_duplicate_rows(path: Path) -> int:
    """Count rows that repeat an earlier complete parsed row, streaming the file once."""
    duplicates = 0
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None:
            raise ValueError(f"empty CSV file: {path}")
        if not header:
            raise ValueError(f"empty header in CSV file: {path}")
        _check_header(header, path)
        seen: set[tuple[str, ...]] = set()
        for row in reader:
            key = tuple(row)
            if key in seen:
                duplicates += 1
            else:
                seen.add(key)
    return duplicates


def count_duplicate_values(path: Path, column: str) -> int:
    """Count duplicate occurrences of one exact CSV column's values, streaming once."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None:
            raise ValueError(f"empty CSV file: {path}")
        if not header:
            raise ValueError(f"empty header in CSV file: {path}")
        _check_header(header, path)
        if column not in header:
            raise ValueError(f"column not found in header: {column!r}")
        index = header.index(column)
        seen: set[str] = set()
        duplicates = 0
        for value in _column_values(reader, index):
            if is_missing(value):
                continue
            if value in seen:
                duplicates += 1
            else:
                seen.add(value)
    return duplicates


def inspect_csv(path: Path, unique_column: str | None = None) -> dict[str, object]:
    """Report rows, missing, duplicate rows, and optional uniqueness, streaming once."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, None)
        if header is None:
            raise ValueError(f"empty CSV file: {path}")
        if not header:
            raise ValueError(f"empty header in CSV file: {path}")
        _check_header(header, path)
        if unique_column is not None and unique_column not in header:
            raise ValueError(f"column not found in header: {unique_column!r}")
        unique_index = header.index(unique_column) if unique_column is not None else None
        missing: dict[str, int] = dict.fromkeys(header, 0)
        seen_rows: set[tuple[str, ...]] = set()
        seen_values: set[str] = set()
        rows = 0
        duplicate_rows = 0
        duplicate_values = 0
        for row in reader:
            rows += 1
            for index, name in enumerate(header):
                value = row[index] if index < len(row) else None
                if is_missing(value):
                    missing[name] += 1
            key = tuple(row)
            if key in seen_rows:
                duplicate_rows += 1
            else:
                seen_rows.add(key)
            if unique_index is not None:
                value = row[unique_index] if unique_index < len(row) else None
                if not is_missing(value):
                    if value in seen_values:
                        duplicate_values += 1
                    else:
                        seen_values.add(value)
    report: dict[str, object] = {
        "rows": rows,
        "missing": missing,
        "duplicate_rows": duplicate_rows,
    }
    if unique_column is not None:
        report["uniqueness"] = {
            "column": unique_column,
            "duplicate_values": duplicate_values,
        }
    return report


def _check_header(header: list[str], path: Path) -> None:
    """Raise ValueError for blank or duplicate column names."""
    seen: set[str] = set()
    for name in header:
        if name.strip() == "":
            raise ValueError(f"blank column name in CSV file: {path}")
        if name in seen:
            raise ValueError(f"duplicate column name {name!r} in CSV file: {path}")
        seen.add(name)


def _column_values(rows: Iterable[list[str]], index: int) -> Iterator[str | None]:
    """Yield the cell at index from each row, or None when the row is short."""
    for row in rows:
        if len(row) > index:
            yield row[index]
        else:
            yield None
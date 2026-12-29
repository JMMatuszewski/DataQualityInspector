from collections.abc import Iterable

def is_missing(value: str | None) -> bool:
    """Return True when value is None, empty, or contains only whitespace."""
    if value is None:
        return True
    return value.strip() == ""


def count_missing(values: Iterable[str | None]) -> int:
    """Count missing values in a single pass over any iterable."""
    count = 0
    for value in values:
        if is_missing(value):
            count += 1
    return count


def missing_report(values: Iterable[str | None]) -> dict[str, int]:
    """Return a single-pass report with total and missing counts."""
    total = 0
    missing = 0
    for value in values:
        total += 1
        if is_missing(value):
            missing += 1
    return {"total": total, "missing": missing}
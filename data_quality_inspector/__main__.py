"""Command-line interface for the data quality inspector."""

import argparse
import csv
import json
import sys
from pathlib import Path

from .csv_report import inspect_csv
from .json_report import write_json_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m data_quality_inspector",
        description="Report row counts, missing values, and duplicate rows in a CSV file.",
    )
    parser.add_argument("path", type=Path, help="path to the CSV file to inspect")
    parser.add_argument("--unique", metavar="COLUMN", help="check uniqueness of a column")
    parser.add_argument("--output", type=Path, metavar="PATH", help="write the JSON report to a file")
    args = parser.parse_args(argv)

    try:
        report = inspect_csv(args.path, unique_column=args.unique)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if args.output is not None:
        try:
            write_json_report(report, args.output)
        except FileExistsError:
            print(f"Error: {args.output} already exists; not overwritten.", file=sys.stderr)
            return 1
        except (OSError, ValueError) as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
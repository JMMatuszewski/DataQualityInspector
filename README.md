# Data Quality Inspector

A small, dependency-free command-line tool that inspects a CSV file and reports:

- the number of data rows,
- missing values per column,
- exact duplicate rows,
- and, optionally, duplicate values in one selected column (a uniqueness check).

The CSV file is streamed once; the report is printed to standard output as JSON or written to a new JSON file.

## Requirements

- [uv](https://docs.astral.sh/uv/) for running the tool and tests.
- Python: the project declares a minimum of Python 3.12 (`requires-python = ">=3.12"` in `pyproject.toml`). It has been tested on CPython 3.14.6 on Windows; other supported versions were not individually tested.

## Quick start

From the repository root, with a CSV file named `data.csv`:

Example `data.csv`:

```csv
id,name
1,Ada
1,Ada
1,Jan
2,
```

The input must have a header, use comma-separated fields, and use UTF-8 encoding, with or without a BOM.

Print a JSON report to stdout:

```sh
uv run python -m data_quality_inspector data.csv
```

Check uniqueness of the `id` column and save the report to `report.json`:

```sh
uv run python -m data_quality_inspector data.csv --unique id --output report.json
```

For the example CSV above, `--unique id` produces this report:

```json
{
  "rows": 4,
  "missing": {
    "id": 0,
    "name": 1
  },
  "duplicate_rows": 1,
  "uniqueness": {
    "column": "id",
    "duplicate_values": 2
  }
}
```

(4 data rows; the last row has an empty `name`; the second `1,Ada` row is an exact duplicate; the value `1` in column `id` occurs three times, so it has 2 duplicate occurrences.)

## What the report covers

- **Missing values:** a cell counts as missing when it is empty or contains only whitespace. If a row is shorter than the header, the missing trailing cells are also counted as missing values for those columns.
- **Duplicate rows:** two rows are duplicates when every parsed cell matches exactly (after CSV parsing and quoting). Only repeats of an earlier row are counted.
- **Repeated non-missing values:** with `--unique COLUMN`, the tool counts how many times a non-missing value in that column repeats an earlier value. Missing values in the column are ignored for this check.
- **Refusal to overwrite:** `--output` never overwrites an existing file; if the destination already exists, the tool prints an error and exits without writing.

## Exit codes

| Code | Meaning |
| ---- | ------- |
| 0 | Report produced successfully. |
| 1 | Error: unreadable or invalid CSV (missing file, empty file, blank or duplicate column name, unknown `--unique` column), or the output file could not be written. |
| 2 | Invalid command-line usage (for example, a missing required argument). |

## Memory usage

The CSV file is read once and streamed row by row, but the tool keeps a set of every distinct row seen so far, and, only with `--unique`, a set of every distinct non-missing value of the selected column. Memory therefore grows with the number and size of the distinct rows and, with `--unique`, the number and size of the distinct non-missing values in the selected column.

## Benchmark note

Sample measurements from a single run on Windows (CPython 3.14.6), with a generated CSV of three short columns, 500000 rows, and 13000015 bytes, inspected with `--unique id`:

| Distinct rows | Peak process working set | Time |
| ------------- | ------------------------ | ---- |
| 1000 | 19.34 MiB | 0.480 s |
| 500000 | 173.11 MiB | 0.736 s |

These are sample measurements, not guarantees. The benchmark script is external and is not part of this repository.

## Running the tests

```sh
uv run --locked --python 3.14 python -m pytest -q
```

## Development note

This project was built with AI assistance: the implementation was written locally by Qwen4 through OpenCode, under the direction and verification of the project owner. ChatGPT assisted with planning, test cases, and code review. No AI model is needed to run the application.
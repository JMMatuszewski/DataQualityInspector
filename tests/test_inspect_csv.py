from pathlib import Path

import pytest

from data_quality_inspector import csv_report


def test_combined_report_reads_file_once(tmp_path, monkeypatch):
    path = tmp_path / "data.csv"
    path.write_text(
        "id,name\n1,Ada\n1,Ada\n1,Jan\n2\n,   \n",
        encoding="utf-8",
    )

    original_open = Path.open
    opens = 0

    def counted_open(self, *args, **kwargs):
        nonlocal opens
        if self == path:
            opens += 1
        return original_open(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", counted_open)

    assert csv_report.inspect_csv(path, unique_column="id") == {
        "rows": 5,
        "missing": {"id": 1, "name": 2},
        "duplicate_rows": 1,
        "uniqueness": {"column": "id", "duplicate_values": 2},
    }
    assert opens == 1


def test_report_without_uniqueness(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("id,name\n1,Ada\n1,Jan\n", encoding="utf-8")
    assert csv_report.inspect_csv(path) == {
        "rows": 2,
        "missing": {"id": 0, "name": 0},
        "duplicate_rows": 0,
    }


def test_header_only(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("id,name\n", encoding="utf-8")
    assert csv_report.inspect_csv(path, unique_column="name") == {
        "rows": 0,
        "missing": {"id": 0, "name": 0},
        "duplicate_rows": 0,
        "uniqueness": {"column": "name", "duplicate_values": 0},
    }


@pytest.mark.parametrize(
    ("content", "column"),
    [("", None), ("id,id\n1,2\n", None), ("id,name\n1,Ada\n", "ID")],
)
def test_invalid_input(tmp_path, content, column):
    path = tmp_path / "data.csv"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        csv_report.inspect_csv(path, unique_column=column)
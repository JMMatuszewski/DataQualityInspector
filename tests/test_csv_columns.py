import pytest

from data_quality_inspector import csv_report


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        (
            "id,name\n1,Ada\n2,   \n3\n",
            {"rows": 3, "missing": {"id": 0, "name": 2}},
        ),
        (
            "id,name\n",
            {"rows": 0, "missing": {"id": 0, "name": 0}},
        ),
        (
            '\ufeffid,note\n0,"first\nsecond"\nNULL,""\n',
            {"rows": 2, "missing": {"id": 0, "note": 1}},
        ),
    ],
)
def test_report_csv_columns(tmp_path, content, expected):
    path = tmp_path / "data.csv"
    path.write_text(content, encoding="utf-8")
    assert csv_report.report_csv_columns(path) == expected


@pytest.mark.parametrize("content", ["", "id,id\n1,2\n", "id,\n1,2\n"])
def test_invalid_header(tmp_path, content):
    path = tmp_path / "data.csv"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        csv_report.report_csv_columns(path)
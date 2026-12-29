import pytest

from data_quality_inspector import csv_report


@pytest.mark.parametrize(
    ("content", "column", "expected"),
    [
        ("id,name\n", "id", 0),
        ("id,name\nA,Ada\nA,Jan\nB,Ewa\nA,Ola\n", "id", 2),
        ("name,id\nAda,1\nAda,2\nJan,3\n", "id", 0),
        ("id\nA\na\n A \nA\n", "id", 1),
        ("name,id\nAda,\nJan,   \nEwa\nOla,\n", "id", 0),
        ("id\n0\nNULL\nFalse\n0\nNULL\nFalse\n", "id", 3),
        ('\ufeffid,note\n1,"a\nb"\n2,"a\nb"\n', "note", 1),
    ],
)
def test_count_duplicate_values(tmp_path, content, column, expected):
    path = tmp_path / "data.csv"
    path.write_text(content, encoding="utf-8")
    assert csv_report.count_duplicate_values(path, column) == expected


@pytest.mark.parametrize(
    ("content", "column"),
    [
        ("", "id"),
        ("id,id\n1,2\n", "id"),
        ("id, \n1,2\n", "id"),
        ("id,name\n1,Ada\n", "ID"),
    ],
)
def test_invalid_column_or_header(tmp_path, content, column):
    path = tmp_path / "data.csv"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        csv_report.count_duplicate_values(path, column)
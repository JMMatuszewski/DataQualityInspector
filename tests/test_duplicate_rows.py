import pytest

from data_quality_inspector import csv_report


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        ("id,name\n", 0),
        ("id,name\n1,Ada\n1,Ada\n1,Ada\n2,Jan\n", 2),
        ("id,name\n1,Ada\n2,Jan\n1,Ada\n2,Jan\n", 2),
        ("id,name\n1,Ada\n1,ada\n1, Ada\n1,Ada \n", 0),
        ("id,name\n1\n1,\n1\n", 1),
        ('id,name\n1,Ada\n1,"Ada"\n', 1),
        ('\ufeffid,note\n1,"a\nb"\n1,"a\nb"\n', 1),
    ],
)
def test_count_duplicate_rows(tmp_path, content, expected):
    path = tmp_path / "data.csv"
    path.write_text(content, encoding="utf-8")
    assert csv_report.count_duplicate_rows(path) == expected


@pytest.mark.parametrize("content", ["", "id,id\n1,2\n", "id, \n1,2\n"])
def test_duplicate_rows_invalid_header(tmp_path, content):
    path = tmp_path / "data.csv"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        csv_report.count_duplicate_rows(path)
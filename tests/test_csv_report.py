import pytest

from data_quality_inspector.csv_report import report_csv_column


def test_csv_column(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text(
        'id,note\n1,"a,b"\n2,   \n3\n4,NULL\n',
        encoding="utf-8-sig",
    )
    assert report_csv_column(path, "note") == {"total": 4, "missing": 2}


def test_header_only(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("id,note\n", encoding="utf-8")
    assert report_csv_column(path, "note") == {"total": 0, "missing": 0}


@pytest.mark.parametrize("content", ["", "id,name\n1,Ala\n"])
def test_missing_column(tmp_path, content):
    path = tmp_path / "data.csv"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        report_csv_column(path, "note")


def test_file_not_found(tmp_path):
    with pytest.raises(FileNotFoundError):
        report_csv_column(tmp_path / "absent.csv", "note")
import json

import pytest

from data_quality_inspector import json_report


@pytest.mark.parametrize("with_uniqueness", [False, True])
def test_write_json_report(tmp_path, with_uniqueness):
    report = {
        "rows": 3,
        "missing": {"imię": 1, "id": 0},
        "duplicate_rows": 0,
    }
    if with_uniqueness:
        report["uniqueness"] = {"column": "id", "duplicate_values": 1}

    output = tmp_path / "report.json"
    json_report.write_json_report(report, output)

    text = output.read_text(encoding="utf-8")
    assert json.loads(text) == report
    assert "imię" in text
    assert '\n  "rows": 3' in text
    assert text.endswith("\n")


def test_existing_file_is_not_overwritten(tmp_path):
    output = tmp_path / "report.json"
    original = b'{"rows": 99}\n'
    output.write_bytes(original)

    with pytest.raises(FileExistsError):
        json_report.write_json_report({"rows": 3}, output)

    assert output.read_bytes() == original


def test_invalid_report_leaves_no_file(tmp_path):
    output = tmp_path / "report.json"

    with pytest.raises(TypeError):
        json_report.write_json_report({"invalid": object()}, output)

    assert not output.exists()